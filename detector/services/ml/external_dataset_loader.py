import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

from detector.services.ml.external_dataset_inspector import get_table_schema, inspect_external_db, list_tables
from detector.services.ml.label_normalizer import normalize_label


HTML_A_CANDIDATES = ("html_a", "html1", "page_a", "page1", "dom_a", "dom1", "state_a", "state1")
HTML_B_CANDIDATES = ("html_b", "html2", "page_b", "page2", "dom_b", "dom2", "state_b", "state2")
LABEL_CANDIDATES = ("label", "classification", "oracle", "class", "human_classification")
ID_CANDIDATES = ("id", "pair_id", "external_id")


class ExternalNearDuplicateDatasetLoader:
    def __init__(
        self,
        db_path: str,
        table_name: str | None = None,
        html_a_column: str | None = None,
        html_b_column: str | None = None,
        label_column: str | None = None,
        id_column: str | None = None,
        allow_state_references: bool = False,
    ):
        self.db_path = db_path
        self.table_name = table_name
        self.html_a_column = html_a_column
        self.html_b_column = html_b_column
        self.label_column = label_column
        self.id_column = id_column
        self.allow_state_references = allow_state_references

    def inspect(self) -> dict:
        return inspect_external_db(self.db_path)

    def resolve_schema(self) -> dict:
        table_name = self._resolve_table_name()
        columns = [column["name"] for column in get_table_schema(self.db_path, table_name)]
        lower_to_original = {column.lower(): column for column in columns}

        html_a_column = self._resolve_column("html_a_column", self.html_a_column, HTML_A_CANDIDATES, lower_to_original)
        html_b_column = self._resolve_column("html_b_column", self.html_b_column, HTML_B_CANDIDATES, lower_to_original)
        label_column = self._resolve_column("label_column", self.label_column, LABEL_CANDIDATES, lower_to_original)
        id_column = self._resolve_optional_column(self.id_column, ID_CANDIDATES, lower_to_original)

        return {
            "table_name": table_name,
            "html_a_column": html_a_column,
            "html_b_column": html_b_column,
            "label_column": label_column,
            "id_column": id_column,
            "columns": columns,
        }

    def iter_pairs(self, limit: int | None = None, offset: int = 0) -> Iterator[dict]:
        schema = self.resolve_schema()
        query = f'SELECT * FROM "{schema["table_name"]}"'
        params: list[int] = []
        if schema["label_column"].lower() == "human_classification":
            query += f' WHERE "{schema["label_column"]}" IN (0, 1, 2)'
        if limit is not None:
            query += " LIMIT ? OFFSET ?"
            params.extend([limit, offset])
        elif offset:
            query += " LIMIT -1 OFFSET ?"
            params.append(offset)

        with closing(sqlite3.connect(f"{Path(self.db_path).resolve().as_uri()}?mode=ro", uri=True)) as connection:
            connection.row_factory = sqlite3.Row
            state_url_lookup = self._load_state_url_lookup(connection)
            for index, row in enumerate(connection.execute(query, params), start=offset):
                raw_label = row[schema["label_column"]]
                external_id = self._external_id(row, schema, index)
                value_a = row[schema["html_a_column"]] or ""
                value_b = row[schema["html_b_column"]] or ""
                has_html = _looks_like_html(value_a) and _looks_like_html(value_b)
                if not has_html and not self.allow_state_references:
                    raise ValueError(
                        "Resolved HTML columns do not contain HTML content. "
                        "The inspected dataset appears to store state identifiers, not DOM/HTML. "
                        "Provide columns/files containing actual HTML before building tree_kernel_vector:v2 features."
                    )
                yield {
                    "external_id": external_id,
                    "html_a": value_a if has_html else "",
                    "html_b": value_b if has_html else "",
                    "label": normalize_label(raw_label),
                    "raw_label": str(raw_label if raw_label is not None else ""),
                    "metadata": self._metadata(row, schema, index, has_html, state_url_lookup),
                }

    def _resolve_table_name(self) -> str:
        tables = list_tables(self.db_path)
        if self.table_name:
            if self.table_name not in tables:
                raise ValueError(f"Table {self.table_name!r} was not found. Available tables: {tables}")
            return self.table_name
        if "nearduplicates" in tables:
            return "nearduplicates"
        if len(tables) == 1:
            return tables[0]
        raise ValueError("Unable to infer table_name safely. Provide --table explicitly.")

    def _resolve_column(
        self,
        option_name: str,
        configured_column: str | None,
        candidates: tuple[str, ...],
        lower_to_original: dict[str, str],
    ) -> str:
        if configured_column:
            if configured_column.lower() in lower_to_original:
                return lower_to_original[configured_column.lower()]
            raise ValueError(f"Configured {option_name}={configured_column!r} was not found in dataset columns.")
        matches = [lower_to_original[candidate] for candidate in candidates if candidate in lower_to_original]
        if len(matches) == 1:
            return matches[0]
        raise ValueError(f"Unable to infer {option_name} safely. Provide it explicitly.")

    def _resolve_optional_column(
        self,
        configured_column: str | None,
        candidates: tuple[str, ...],
        lower_to_original: dict[str, str],
    ) -> str | None:
        if configured_column:
            if configured_column.lower() in lower_to_original:
                return lower_to_original[configured_column.lower()]
            raise ValueError(f"Configured id_column={configured_column!r} was not found in dataset columns.")
        matches = [lower_to_original[candidate] for candidate in candidates if candidate in lower_to_original]
        return matches[0] if len(matches) == 1 else None

    def _external_id(self, row: sqlite3.Row, schema: dict, index: int) -> str:
        if schema["id_column"]:
            return str(row[schema["id_column"]])
        if all(column in schema["columns"] for column in ("appname", "crawl", schema["html_a_column"], schema["html_b_column"])):
            return "|".join(
                str(row[column])
                for column in ("appname", "crawl", schema["html_a_column"], schema["html_b_column"])
            )
        return str(index)

    def _metadata(
        self,
        row: sqlite3.Row,
        schema: dict,
        index: int,
        has_html: bool,
        state_url_lookup: dict[tuple[str, str, str], str],
    ) -> dict:
        metadata = {
            "source_table": schema["table_name"],
            "source_row_index": index,
            "html_pending_upload": not has_html,
        }
        for column in row.keys():
            value = row[column]
            if column in {schema["html_a_column"], schema["html_b_column"], schema["label_column"]}:
                continue
            metadata[column] = value
        if not has_html:
            state_a_reference = row[schema["html_a_column"]]
            state_b_reference = row[schema["html_b_column"]]
            metadata["state_a_reference"] = state_a_reference
            metadata["state_b_reference"] = state_b_reference
            state_a_url = self._resolve_state_url(row, state_a_reference, state_url_lookup)
            state_b_url = self._resolve_state_url(row, state_b_reference, state_url_lookup)
            if state_a_url:
                metadata["state_a_url"] = state_a_url
            if state_b_url:
                metadata["state_b_url"] = state_b_url
        return metadata

    def _load_state_url_lookup(self, connection: sqlite3.Connection) -> dict[tuple[str, str, str], str]:
        table_names = {
            row["name"]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        if "states" not in table_names:
            return {}
        columns = {
            row["name"].lower()
            for row in connection.execute('PRAGMA table_info("states")')
        }
        required_columns = {"appname", "crawl", "state", "url"}
        if not required_columns.issubset(columns):
            return {}

        lookup: dict[tuple[str, str, str], str] = {}
        for row in connection.execute('SELECT appname, crawl, state, url FROM "states" WHERE url IS NOT NULL'):
            url = str(row["url"] or "").strip()
            if url:
                lookup[(str(row["appname"]), str(row["crawl"]), str(row["state"]))] = url
        return lookup

    def _resolve_state_url(
        self,
        row: sqlite3.Row,
        state_reference: object,
        state_url_lookup: dict[tuple[str, str, str], str],
    ) -> str:
        if not state_url_lookup:
            return ""
        row_keys = {key.lower(): key for key in row.keys()}
        if not {"appname", "crawl"}.issubset(row_keys):
            return ""
        key = (
            str(row[row_keys["appname"]]),
            str(row[row_keys["crawl"]]),
            str(state_reference),
        )
        return state_url_lookup.get(key, "")


def _looks_like_html(value: object) -> bool:
    text = str(value or "").strip().lower()
    return "<" in text and ">" in text
