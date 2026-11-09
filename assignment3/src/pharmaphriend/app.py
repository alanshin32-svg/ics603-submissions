"""Local application assembly and startup."""

from pathlib import Path

import uvicorn
from fasthtml import common as ft

from . import frontend
from .routes import api


def create_app() -> ft.FastHTML:
    app, route = ft.fast_app(
        hdrs=frontend.headers(),
        default_hdrs=False,
        pico=False,
        surreal=False,
        htmx=False,
        static_path=str(Path(__file__).parent / "static"),
        key_fname=str(Path(__file__).resolve().parents[2] / ".sesskey"),
    )
    app.mount("/api", api)
    route("/")(frontend.page)
    return app


def main() -> None:
    uvicorn.run(create_app(), host="127.0.0.1", port=8000, reload=False)
