from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import settings
from db import get_auth_repo, get_data_repo
from routers import auth_router, cart_router, products_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    auth_repo = get_auth_repo()
    data_repo = get_data_repo()
    auth_repo.init_schema()
    data_repo.init_and_seed(settings.PUBLIC_BASE_URL, seed=True)
    print(
        f"Shobby FastAPI initialized: auth={auth_repo.backend_name}, store={data_repo.backend_name}"
    )
    try:
        yield
    finally:
        auth_repo.close()
        data_repo.close()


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

    settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    app.mount("/images", StaticFiles(directory=str(settings.UPLOAD_FOLDER)), name="images")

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
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
