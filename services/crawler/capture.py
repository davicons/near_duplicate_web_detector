import logging
import time
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from django.conf import settings


logger = logging.getLogger(__name__)


class CaptureError(RuntimeError):
    """Error controlado durante la captura de una página."""


@dataclass(frozen=True)
class CaptureResult:
    source_url: str
    final_url: str
    title: str
    http_status: int | None
    html: str
    screenshot_relative_path: str
    load_time_ms: int


class CaptureService:
    def __init__(self, timeout_ms: int | None = None) -> None:
        self.timeout_ms = timeout_ms or settings.CAPTURE_TIMEOUT_MS

    def capture(self, url: str) -> CaptureResult:
        try:
            from playwright.sync_api import (
                Error as PlaywrightError,
                TimeoutError as PlaywrightTimeoutError,
                sync_playwright,
            )
        except ImportError as exc:
            raise CaptureError(
                "Playwright no está instalado. "
                "Instala las dependencias y Chromium."
            ) from exc

        screenshot_dir = Path(settings.MEDIA_ROOT) / "screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)

        screenshot_name = f"{uuid4().hex}.png"
        screenshot_path = screenshot_dir / screenshot_name

        started = time.perf_counter()

        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)

                try:
                    context = browser.new_context(
                        viewport={
                            "width": 1440,
                            "height": 900,
                        },
                        ignore_https_errors=False,
                    )

                    try:
                        page = context.new_page()

                        page.set_default_timeout(self.timeout_ms)
                        page.set_default_navigation_timeout(
                            self.timeout_ms
                        )

                        response = page.goto(
                            url,
                            wait_until="domcontentloaded",
                            timeout=self.timeout_ms,
                        )

                        # Permite que se renderice contenido dinámico inicial.
                        page.wait_for_timeout(1000)

                        title = page.title()
                        html = page.content()
                        final_url = page.url

                        page.screenshot(
                            path=str(screenshot_path),
                            full_page=True,
                        )

                        load_time_ms = int(
                            (time.perf_counter() - started) * 1000
                        )

                        return CaptureResult(
                            source_url=url,
                            final_url=final_url,
                            title=title,
                            http_status=(
                                response.status
                                if response is not None
                                else None
                            ),
                            html=html,
                            screenshot_relative_path=(
                                f"screenshots/{screenshot_name}"
                            ),
                            load_time_ms=load_time_ms,
                        )

                    finally:
                        # Se cierra mientras Playwright sigue activo.
                        context.close()

                finally:
                    # Se cierra antes de salir de sync_playwright().
                    browser.close()

        except PlaywrightTimeoutError as exc:
            logger.exception(
                "Timeout capturando %s después de %s ms",
                url,
                self.timeout_ms,
            )

            raise CaptureError(
                f"La página excedió el tiempo máximo "
                f"de {self.timeout_ms} ms."
            ) from exc

        except PlaywrightError as exc:
            logger.exception(
                "Playwright no pudo capturar la página %s",
                url,
            )

            raise CaptureError(
                f"No se pudo capturar la página: {exc}"
            ) from exc

        except Exception as exc:
            logger.exception(
                "Error inesperado capturando la página %s",
                url,
            )

            raise CaptureError(
                "Se produjo un error inesperado durante la captura."
            ) from exc