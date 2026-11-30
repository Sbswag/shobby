from config import settings
from db.base import AuthRepository, StoreDataRepository
from db.postgres_repo import PostgresAuthRepository, PostgresStoreRepository

_auth_repo_instance: AuthRepository | None = None
_data_repo_instance: StoreDataRepository | None = None


def set_repositories(
    auth_repo: AuthRepository | None = None,
    data_repo: StoreDataRepository | None = None,
) -> None:
    global _auth_repo_instance, _data_repo_instance
    _auth_repo_instance = auth_repo
    _data_repo_instance = data_repo


def get_auth_repo() -> AuthRepository:
    """Return PostgreSQL repository for authentication & user accounts."""
    global _auth_repo_instance
    if _auth_repo_instance is None:
        _auth_repo_instance = PostgresAuthRepository(settings.POSTGRES_DSN)
    return _auth_repo_instance


def get_data_repo() -> StoreDataRepository:
    """Return store repository (PostgreSQL by default, or MongoDB when DATA_BACKEND=mongodb)."""
    global _data_repo_instance
    if _data_repo_instance is None:
        if settings.DATA_BACKEND in {"mongodb", "mongo"}:
            from db.mongo_repo import MongoStoreRepository

            _data_repo_instance = MongoStoreRepository(settings.MONGO_URI, settings.MONGO_DB)
        else:
            _data_repo_instance = PostgresStoreRepository(settings.POSTGRES_DSN)
    return _data_repo_instance
