from contextlib import asynccontextmanager
from pathlib import Path
import threading
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from config import settings
from db import get_auth_repo, get_data_repo
from routers import auth_router, cart_router, products_router

_init_lock = threading.Lock()
_initialized = False


def _ensure_initialized(raise_on_error: bool = True) -> bool:
    global _initialized
    if _initialized:
        return True
    with _init_lock:
        if _initialized:
            return True
        try:
            settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        auth_repo = get_auth_repo()
        data_repo = get_data_repo()
        try:
            auth_repo.init_schema()
            data_repo.init_and_seed(settings.PUBLIC_BASE_URL, seed=True)
        except Exception as exc:
            print(f"Shobby FastAPI database initialization deferred: {exc}")
            if raise_on_error:
                raise
            return False
        _initialized = True
        print(
            f"Shobby FastAPI initialized: auth={auth_repo.backend_name}, store={data_repo.backend_name}"
        )
        return True


def _resolve_image_file(filename: str) -> Path | None:
    for base_dir in (settings.UPLOAD_FOLDER, settings.SEED_IMAGES_DIR):
        try:
            root = base_dir.resolve()
            candidate = (root / filename).resolve()
        except OSError:
            continue
        if candidate.is_relative_to(root) and candidate.is_file():
            return candidate
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ensure_initialized(raise_on_error=not settings.IS_VERCEL)
    try:
        yield
    finally:
        get_auth_repo().close()
        get_data_repo().close()


def create_app(use_lifespan: bool = True) -> FastAPI:
    app = FastAPI(
        title="Shobby E-Commerce FastAPI Backend",
        description="E-commerce REST API using PostgreSQL for authentication and store data.",
        version="1.0.0",
        lifespan=lifespan if use_lifespan else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    try:
        settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass

    @app.middleware("http")
    async def lazy_init_middleware(request: Request, call_next):
        if use_lifespan and not _initialized and request.url.path not in {"/", "/health"} and not request.url.path.startswith("/images/"):
            _ensure_initialized()
        return await call_next(request)

    @app.get("/images/{filename:path}")
    def serve_image(filename: str):
        file_path = _resolve_image_file(filename)
        if not file_path:
            raise HTTPException(status_code=404, detail="Image not found")
        return FileResponse(file_path)

    @app.get("/")
    def root():
        auth_repo = get_auth_repo()
        data_repo = get_data_repo()
        return {
            "message": "Welcome to Shobby E-Commerce FastAPI Backend",
            "status": "ok",
            "auth_database": auth_repo.backend_name,
            "data_database": data_repo.backend_name,
        }

    @app.get("/health")
    def health():
        auth_repo = get_auth_repo()
        data_repo = get_data_repo()
        return {
            "status": "ok",
            "auth_database": auth_repo.health_check(),
            "data_database": data_repo.health_check(),
        }

    app.include_router(products_router)
    app.include_router(auth_router)
    app.include_router(cart_router)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
