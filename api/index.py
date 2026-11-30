import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app as fastapi_app  # noqa: E402


class StripApiPrefixMiddleware:
    """Strip leading /api prefix when routed from Vercel rewrites."""

    def __init__(self, asgi_app):
        self.asgi_app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope["type"] in {"http", "websocket"}:
            path = scope.get("path", "")
            if path == "/api" or path.startswith("/api/"):
                new_path = path[4:] or "/"
                scope = dict(scope, path=new_path, raw_path=new_path.encode("utf-8"))
        await self.asgi_app(scope, receive, send)


app = StripApiPrefixMiddleware(fastapi_app)
