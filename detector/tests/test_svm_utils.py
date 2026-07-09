from detector.models import DatasetSource, WebPagePair


def create_balanced_source(name: str) -> DatasetSource:
    source = DatasetSource.objects.create(name=name)
    examples = [
        ("clone", "<html><body><main><h1>A</h1></main></body></html>", "<html><body><main><h1>B</h1></main></body></html>"),
        ("clone", "<html><body><section><button></button></section></body></html>", "<html><body><section><button></button></section></body></html>"),
        ("near_duplicate", "<html><body><main><h1></h1><p></p></main></body></html>", "<html><body><main><h1></h1><ul><li></li></ul></main></body></html>"),
        ("near_duplicate", "<html><body><article><h2></h2><p></p></article></body></html>", "<html><body><article><h2></h2><div></div></article></body></html>"),
        ("distinct", "<html><body><nav><ul><li></li></ul></nav></body></html>", "<html><body><table><tr><td></td></tr></table></body></html>"),
        ("distinct", "<html><body><form><input><button></button></form></body></html>", "<html><body><footer><small></small></footer></body></html>"),
    ]
    for index, (label, html_a, html_b) in enumerate(examples, start=1):
        WebPagePair.objects.create(
            source=source,
            external_id=str(index),
            html_a=html_a,
            html_b=html_b,
            label=label,
            raw_label=label,
            html_a_hash=str(index).zfill(64),
            html_b_hash=str(index + 100).zfill(64),
        )
    source.total_pairs = len(examples)
    source.save(update_fields=["total_pairs"])
    return source
