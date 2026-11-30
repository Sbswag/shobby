import io
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Optional
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings
from db import get_auth_repo, get_data_repo, set_repositories
from db.base import SEED_PRODUCTS, AuthRepository, StoreDataRepository
from db.mongo_repo import MongoStoreRepository
from db.postgres_repo import PostgresAuthRepository, PostgresStoreRepository
from main import create_app


class InMemoryAuthRepository(AuthRepository):
    """In-memory test double for PostgreSQL authentication repository."""

    backend_name = "postgres"

    def __init__(self):
        self.users: dict[str, dict[str, Any]] = {}
        self.next_user_id = 1

    def init_schema(self) -> None:
        pass

    def health_check(self) -> dict[str, Any]:
        return {"backend": self.backend_name, "connected": True}

    def get_user_by_email(self, email: str) -> Optional[dict[str, Any]]:
        for u in self.users.values():
            if u["email"] == email:
                return deepcopy(u)
        return None

    def get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        u = self.users.get(str(user_id))
        return deepcopy(u) if u else None

    def create_user(self, name: str, email: str, password_hash: str) -> dict[str, Any]:
        uid = str(self.next_user_id)
        self.next_user_id += 1
        user = {
            "id": uid,
            "name": name,
            "email": email,
            "password": password_hash,
            "date": "2026-01-01T00:00:00+00:00",
        }
        self.users[uid] = user
        return deepcopy(user)


class InMemoryStoreRepository(StoreDataRepository):
    """In-memory test double for PostgreSQL store objects repository."""

    backend_name = "postgres"

    def __init__(self):
        self.products: dict[int, dict[str, Any]] = {}
        self.carts: dict[str, dict[str, int]] = {}
        self.orders: list[dict[str, Any]] = []
        self.newsletter: set[str] = set()
        self.next_product_id = 1

    def init_and_seed(self, base_url: str, seed: bool = True) -> None:
        if seed and not self.products:
            base = base_url.rstrip("/")
            for pid, name, cat, img, new_p, old_p in SEED_PRODUCTS:
                self.products[pid] = {
                    "id": pid,
                    "name": name,
                    "image": f"{base}/images/{img}",
                    "category": cat,
                    "new_price": float(new_p),
                    "old_price": float(old_p),
                    "date": "2026-01-01T00:00:00+00:00",
                    "available": True,
                }
            self.next_product_id = len(SEED_PRODUCTS) + 1

    def health_check(self) -> dict[str, Any]:
        return {"backend": self.backend_name, "connected": True}

    def list_products(self) -> list[dict[str, Any]]:
        return [deepcopy(self.products[k]) for k in sorted(self.products)]

    def get_new_collections(self, limit: int = 8) -> list[dict[str, Any]]:
        return [deepcopy(self.products[k]) for k in sorted(self.products, reverse=True)[:limit]]

    def get_popular_in_women(self, limit: int = 4) -> list[dict[str, Any]]:
        women = [
            deepcopy(self.products[k])
            for k in sorted(self.products)
            if self.products[k]["category"].lower() == "women"
        ]
        return women[:limit]

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, dict[str, Any]]:
        return {pid: deepcopy(self.products[pid]) for pid in product_ids if pid in self.products}

    def add_product(
        self, name: str, image: str, category: str, new_price: float, old_price: float
    ) -> dict[str, Any]:
        pid = self.next_product_id
        self.next_product_id += 1
        doc = {
            "id": pid,
            "name": name,
            "image": image,
            "category": category,
            "new_price": new_price,
            "old_price": old_price,
            "date": "2026-01-01T00:00:00+00:00",
            "available": True,
        }
        self.products[pid] = doc
        return deepcopy(doc)

    def update_product(self, product_id: int, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        if product_id not in self.products:
            return None
        self.products[product_id].update({k: v for k, v in updates.items() if v is not None})
        return deepcopy(self.products[product_id])

    def remove_product(self, product_id: int) -> bool:
        return self.products.pop(product_id, None) is not None

    def get_user_cart(self, user_id: str) -> dict[str, int]:
        return dict(self.carts.get(str(user_id), {}))

    def update_user_cart(self, user_id: str, cart_data: dict[str, int]) -> None:
        self.carts[str(user_id)] = dict(cart_data)

    def create_order(
        self,
        user_id: Optional[str],
        items: list[dict[str, Any]],
        subtotal: float,
        discount: float,
        total: float,
        promo_code: Optional[str],
    ) -> int:
        oid = len(self.orders) + 1
        self.orders.append(
            {
                "id": oid,
                "user_id": user_id,
                "items": items,
                "subtotal": subtotal,
                "discount": discount,
                "total": total,
                "promo_code": promo_code,
            }
        )
        return oid

    def subscribe_newsletter(self, email: str) -> bool:
        if email in self.newsletter:
            return False
        self.newsletter.add(email)
        return True


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "UPLOAD_FOLDER", tmp_path / "uploads")
    auth_repo = InMemoryAuthRepository()
    data_repo = InMemoryStoreRepository()
    auth_repo.init_schema()
    data_repo.init_and_seed("http://testserver", seed=True)
    set_repositories(auth_repo, data_repo)
    app = create_app(use_lifespan=False)
    with TestClient(app) as c:
        yield c
    set_repositories(None, None)


def test_health_and_seeded_catalog(client):
    res = client.get("/")
    assert res.status_code == 200
    root_json = res.json()
    assert root_json["status"] == "ok"
    assert root_json["auth_database"] == "postgres"
    assert root_json["data_database"] == "postgres"

    health = client.get("/health").json()
    assert health["auth_database"]["connected"] is True
    assert health["data_database"]["connected"] is True

    products = client.get("/allproducts").json()
    assert len(products) == 36
    assert len(client.get("/newcollections").json()) == 8
    popular = client.get("/popularinwomen").json()
    assert len(popular) == 4
    assert all(p["category"] == "women" for p in popular)


def test_upload_add_update_remove_product(client):
    upload_res = client.post(
        "/upload",
        files={"product": ("shirt.png", io.BytesIO(b"\x89PNG\r\n\x1a\nfake"), "image/png")},
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["success"] == 1
    image_url = upload_data["image_url"]
    filename = image_url.rsplit("/", 1)[-1]

    img_res = client.get(f"/images/{filename}")
    assert img_res.status_code == 200

    add_res = client.post(
        "/addproduct",
        json={
            "name": "Oxford Cotton Shirt",
            "image": image_url,
            "category": "men",
            "new_price": 49.99,
            "old_price": 89.99,
        },
    )
    assert add_res.status_code == 200
    new_id = add_res.json()["id"]

    upd_res = client.put(f"/updateproduct/{new_id}", json={"new_price": 39.99})
    assert upd_res.status_code == 200
    assert upd_res.json()["product"]["new_price"] == 39.99

    rm_res = client.post("/removeproduct", json={"id": new_id, "name": "Oxford Cotton Shirt"})
    assert rm_res.status_code == 200
    assert rm_res.json()["success"] is True
    assert new_id not in [p["id"] for p in client.get("/allproducts").json()]


def test_postgres_auth_and_store_cart_checkout(client):
    signup_res = client.post(
        "/signup",
        json={"username": "Surjeet", "email": "surjeet@example.com", "password": "pass123"},
    )
    assert signup_res.status_code == 200
    assert signup_res.json()["success"] is True

    dup = client.post(
        "/signup",
        json={"username": "Surjeet", "email": "surjeet@example.com", "password": "pass123"},
    )
    assert dup.status_code == 400

    bad = client.post("/login", json={"email": "surjeet@example.com", "password": "wrong"})
    assert bad.json()["success"] is False

    good = client.post("/login", json={"email": "surjeet@example.com", "password": "pass123"})
    token = good.json()["token"]
    headers = {"auth-token": token}

    assert client.post("/addtocart", json={"itemId": 1}, headers=headers).text == "Added"
    assert client.post("/addtocart", json={"itemId": 1}, headers=headers).text == "Added"
    assert client.post("/removefromcart", json={"itemId": 1}, headers=headers).text == "Removed"
    assert client.post("/getcart", json={}, headers=headers).json()["1"] == 1

    promo = client.post("/validate-promo", json={"code": "WELCOME20"})
    assert promo.status_code == 200
    assert promo.json()["discount_percent"] == 20

    checkout = client.post(
        "/checkout",
        json={"items": [{"id": 1, "quantity": 1}], "promo_code": "SHOBBY10"},
        headers=headers,
    )
    assert checkout.status_code == 200
    assert checkout.json()["total"] == 45.0
    assert client.post("/getcart", json={}, headers=headers).json() == {}

    news = client.post("/newsletter", json={"email": "shopper@example.com"})
    assert news.status_code == 200
    assert news.json()["success"] is True


def test_default_postgresql_only_repositories(monkeypatch):
    monkeypatch.setattr(settings, "DATA_BACKEND", "postgres")
    set_repositories(None, None)
    auth_repo = get_auth_repo()
    data_repo = get_data_repo()
    assert isinstance(auth_repo, PostgresAuthRepository)
    assert isinstance(data_repo, PostgresStoreRepository)
    auth_repo.close()
    data_repo.close()

    monkeypatch.setattr(settings, "DATA_BACKEND", "mongodb")
    set_repositories(None, None)
    mongo_repo = get_data_repo()
    assert isinstance(mongo_repo, MongoStoreRepository)
    mongo_repo.close()
    set_repositories(None, None)


def test_postgres_store_repository_operations(monkeypatch):
    from datetime import datetime, timezone
    from psycopg.types.json import Jsonb

    executed: list[tuple[str, Any]] = []
    state = {
        "products": {},
        "next_id": 1,
        "carts": {},
        "orders": [],
        "newsletter": set(),
        "seq_synced": False,
    }

    class FakeCursor:
        def __init__(self):
            self._rows: list[dict[str, Any]] = []
            self.rowcount = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query, params=None):
            q_str = query.as_string(None) if hasattr(query, "as_string") else str(query)
            executed.append((q_str.strip(), params))
            q_norm = " ".join(q_str.split())
            self._rows = []
            self.rowcount = 0

            if q_norm.startswith("CREATE TABLE"):
                return
            if "SELECT COUNT(*) AS cnt FROM products" in q_norm:
                self._rows = [{"cnt": len(state["products"])}]
            elif "pg_get_serial_sequence('products', 'id')" in q_norm:
                state["seq_synced"] = True
                if state["products"]:
                    state["next_id"] = max(state["products"].keys()) + 1
                else:
                    state["next_id"] = 1
            elif q_norm == "SELECT 1 AS ok":
                self._rows = [{"ok": 1}]
            elif q_norm == "SELECT * FROM products ORDER BY id ASC":
                self._rows = [deepcopy(state["products"][k]) for k in sorted(state["products"])]
            elif q_norm == "SELECT * FROM products ORDER BY id DESC LIMIT %s":
                limit = params[0]
                self._rows = [
                    deepcopy(state["products"][k]) for k in sorted(state["products"], reverse=True)[:limit]
                ]
            elif q_norm == "SELECT * FROM products WHERE LOWER(category) = 'women' ORDER BY id ASC LIMIT %s":
                limit = params[0]
                women = [
                    deepcopy(state["products"][k])
                    for k in sorted(state["products"])
                    if state["products"][k]["category"].lower() == "women"
                ]
                self._rows = women[:limit]
            elif q_norm == "SELECT * FROM products WHERE id = ANY(%s)":
                ids = set(params[0])
                self._rows = [deepcopy(p) for pid, p in state["products"].items() if pid in ids]
            elif q_norm.startswith("INSERT INTO products (name,"):
                pid = state["next_id"]
                state["next_id"] += 1
                row = {
                    "id": pid,
                    "name": params[0],
                    "image": params[1],
                    "category": params[2],
                    "new_price": params[3],
                    "old_price": params[4],
                    "date": params[5],
                    "available": params[6],
                }
                state["products"][pid] = row
                self._rows = [deepcopy(row)]
            elif q_norm.startswith("UPDATE products SET"):
                pid = params[-1]
                if pid in state["products"]:
                    set_part = q_norm.split("SET ", 1)[1].split(" WHERE ", 1)[0]
                    cols = [c.split("=")[0].strip().strip('"') for c in set_part.split(",")]
                    for col, val in zip(cols, params[:-1]):
                        state["products"][pid][col] = val
                    self._rows = [deepcopy(state["products"][pid])]
            elif q_norm == "SELECT * FROM products WHERE id = %s":
                pid = params[0]
                if pid in state["products"]:
                    self._rows = [deepcopy(state["products"][pid])]
            elif q_norm == "DELETE FROM products WHERE id = %s":
                pid = params[0]
                if pid in state["products"]:
                    del state["products"][pid]
                    self.rowcount = 1
            elif q_norm == "SELECT cart_data FROM carts WHERE user_id = %s":
                uid = params[0]
                if uid in state["carts"]:
                    self._rows = [{"cart_data": deepcopy(state["carts"][uid])}]
            elif q_norm.startswith("INSERT INTO carts"):
                uid = params[0]
                payload = params[1]
                assert isinstance(payload, Jsonb)
                state["carts"][uid] = deepcopy(payload.obj)
            elif q_norm.startswith("INSERT INTO orders"):
                assert isinstance(params[1], Jsonb)
                oid = len(state["orders"]) + 1
                state["orders"].append({"id": oid, "user_id": params[0], "items": params[1].obj})
                self._rows = [{"id": oid}]
            elif q_norm.startswith("INSERT INTO newsletter_subscribers"):
                email = params[0]
                if email not in state["newsletter"]:
                    state["newsletter"].add(email)
                    self._rows = [{"id": len(state["newsletter"])}]

        def executemany(self, query, seq_of_params):
            for params in seq_of_params:
                pid = params[0]
                if pid not in state["products"]:
                    state["products"][pid] = {
                        "id": pid,
                        "name": params[1],
                        "image": params[2],
                        "category": params[3],
                        "new_price": params[4],
                        "old_price": params[5],
                        "date": params[6],
                        "available": params[7],
                    }

        def fetchone(self):
            return self._rows[0] if self._rows else None

        def fetchall(self):
            return list(self._rows)

    class FakeConn:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return FakeCursor()

        def commit(self):
            pass

    import db.postgres_repo as pg_repo_mod

    monkeypatch.setattr(pg_repo_mod, "_ensure_database_exists", lambda dsn: None)
    repo = PostgresStoreRepository("postgresql://postgres:postgres@localhost:5432/ecommerce")
    monkeypatch.setattr(repo, "_connect", lambda: FakeConn())

    repo.init_and_seed("http://localhost:4000", seed=True)
    assert state["seq_synced"] is True
    assert len(state["products"]) == 36
    assert state["next_id"] == 37

    added = repo.add_product("Linen Shirt", "http://localhost:4000/images/a.png", "men", 45.0, 60.0)
    assert added["id"] == 37
    assert repo.update_product(37, {"new_price": 39.5})["new_price"] == 39.5
    assert repo.update_product(37, {})["id"] == 37
    assert repo.get_products_by_ids([1, 37])[37]["name"] == "Linen Shirt"
    assert len(repo.get_new_collections(8)) == 8
    assert len(repo.get_popular_in_women(4)) == 4
    assert repo.remove_product(37) is True
    assert repo.remove_product(37) is False

    assert repo.get_user_cart("1") == {}
    repo.update_user_cart("1", {"1": 2})
    assert repo.get_user_cart("1") == {"1": 2}

    oid = repo.create_order("1", [{"id": 1, "quantity": 2}], 100.0, 10.0, 90.0, "SHOBBY10")
    assert oid == 1
    assert repo.subscribe_newsletter("a@example.com") is True
    assert repo.subscribe_newsletter("a@example.com") is False
    assert repo.health_check()["connected"] is True

    def failing_connect():
        raise RuntimeError("pg down")

    monkeypatch.setattr(repo, "_connect", failing_connect)
    failed = repo.health_check()
    assert failed["connected"] is False
    assert "pg down" in failed["error"]
