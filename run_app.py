"""Start Streamlit and add the hosted route-manifest endpoint."""

from pathlib import Path

import tornado.web
from streamlit.web import bootstrap
from streamlit.web.server.server import Server


class ManifestHandler(tornado.web.RequestHandler):
    def get(self) -> None:
        manifest = Path(__file__).parent / "public" / "manus-routes.json"
        self.set_header("Content-Type", "application/json")
        self.write(manifest.read_text())


_original_create_app = Server._create_app


def _create_app_with_manifest(self):
    application = _original_create_app(self)
    application.add_handlers(r".*$", [(r"/manus-routes\.json", ManifestHandler)])
    return application


Server._create_app = _create_app_with_manifest
bootstrap.run(str(Path(__file__).parent / "app.py"), False, [], {})
