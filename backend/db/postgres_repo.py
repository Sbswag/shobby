import json
from datetime import datetime, timezone
from typing import Any, Optional
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from db.base import SEED_PRODUCTS, AuthRepository, StoreDataRepository


def _ensure_database_exists(dsn: str) -> None:
    """Create the target PostgreSQL database if it does not exist yet."""
    try:
        with psycopg.connect(dsn):
            return
    except psycopg.OperationalError as exc:
        if "does not exist" not in str(exc).lower():
            raise
        info = conninfo_to_dict(dsn)
        target_db = info.get("dbname")
        if not target_db or target_db == "postgres":
            raise
        admin_dsn = make_conninfo(**{**info, "dbname": "postgres"})
        with psycopg.connect(admin_dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
                if cur.fetchone() is None:
                    cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target_db)))


class PostgresAuthRepository(AuthRepository):
    """PostgreSQL repository dedicated to authentication and user accounts."""

    backend_name = "postgres"

    def __init__(self, dsn: str):
        self.dsn = dsn

    def _connect(self):
        return psycopg.connect(self.dsn, row_factory=dict_row)

    @staticmethod
    def _serialize_user(row: dict[str, Any]) -> dict[str, Any]:
        date_val = row["date"]
        return {
            "id": str(row["id"]),
            "name": row["name"],
            "email": row["email"],
            "password": row["password"],
            "date": date_val.isoformat() if hasattr(date_val, "isoformat") else str(date_val),
        }

    def init_schema(self) -> None:
        _ensure_database_exists(self.dsn)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL UNIQUE,
                        password TEXT NOT NULL,
                        date TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )
            conn.commit()

    def health_check(self) -> dict[str, Any]:
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1 AS ok")
                    cur.fetchone()
            return {"backend": self.backend_name, "connected": True}
        except Exception as exc:
            return {"backend": self.backend_name, "connected": False, "error": str(exc)}

    def get_user_by_email(self, email: str) -> Optional[dict[str, Any]]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(%s)", (email,))
                row = cur.fetchone()
                return self._serialize_user(row) if row else None

    def get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        try:
            uid = int(user_id)
        except (TypeError, ValueError):
            return None
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE id = %s", (uid,))
                row = cur.fetchone()
                return self._serialize_user(row) if row else None

    def create_user(self, name: str, email: str, password_hash: str) -> dict[str, Any]:
        now_dt = datetime.now(timezone.utc)
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO users (name, email, password, date)
                        VALUES (%s, %s, %s, %s)
                        RETURNING *
                        """,
                        (name, email, password_hash, now_dt),
                    )
                    row = cur.fetchone()
                conn.commit()
            return self._serialize_user(row)
        except psycopg.errors.UniqueViolation as exc:
            raise ValueError("Existing user found with same email address") from exc


class PostgresStoreRepository(StoreDataRepository):
    """PostgreSQL repository for products, carts, orders, and newsletter objects."""

    backend_name = "postgres"

    def __init__(self, dsn: str):
        self.dsn = dsn

    def _connect(self):
        return psycopg.connect(self.dsn, row_factory=dict_row)

    @staticmethod
    def _serialize_product(row: dict[str, Any]) -> dict[str, Any]:
        date_val = row.get("date")
        return {
            "id": int(row["id"]),
            "name": row["name"],
            "image": row["image"],
            "category": row["category"],
            "new_price": float(row["new_price"]),
            "old_price": float(row["old_price"]),
            "date": date_val.isoformat() if hasattr(date_val, "isoformat") else str(date_val),
            "available": bool(row.get("available", True)),
        }

    def init_and_seed(self, base_url: str, seed: bool = True) -> None:
        _ensure_database_exists(self.dsn)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS products (
                        id SERIAL PRIMARY KEY,
                        name TEXT NOT NULL,
                        image TEXT NOT NULL,
                        category TEXT NOT NULL,
                        new_price DOUBLE PRECISION NOT NULL,
                        old_price DOUBLE PRECISION NOT NULL,
                        date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                        available BOOLEAN NOT NULL DEFAULT TRUE
                    );
                    """
                )
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS carts (
                        user_id TEXT PRIMARY KEY,
                        cart_data JSONB NOT NULL DEFAULT '{}'::jsonb,
                        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS orders (
                        id SERIAL PRIMARY KEY,
                        user_id TEXT NULL,
                        items JSONB NOT NULL,
                        subtotal DOUBLE PRECISION NOT NULL,
                        discount DOUBLE PRECISION NOT NULL,
                        total DOUBLE PRECISION NOT NULL,
                        promo_code TEXT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS newsletter_subscribers (
                        id SERIAL PRIMARY KEY,
                        email TEXT NOT NULL UNIQUE,
                        subscribed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                    """
                )

                if seed:
                    cur.execute("SELECT COUNT(*) AS cnt FROM products")
                    count_row = cur.fetchone()
                    existing_count = int(count_row["cnt"]) if count_row else 0
                    if existing_count == 0:
                        base = base_url.rstrip("/")
                        now_dt = datetime.now(timezone.utc)
                        rows = [
                            (
                                pid,
                                name,
                                f"{base}/images/{img}",
                                cat,
                                float(new_p),
                                float(old_p),
                                now_dt,
                                True,
                            )
                            for pid, name, cat, img, new_p, old_p in SEED_PRODUCTS
                        ]
                        cur.executemany(
                            """
                            INSERT INTO products (id, name, image, category, new_price, old_price, date, available)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            ON CONFLICT (id) DO NOTHING
                            """,
                            rows,
                        )

                # Keep SERIAL sequence aligned with MAX(id) so subsequent inserts never collide.
                cur.execute(
                    """
                    SELECT setval(
                        pg_get_serial_sequence('products', 'id'),
                        GREATEST(COALESCE((SELECT MAX(id) FROM products), 0), 1),
                        EXISTS (SELECT 1 FROM products)
                    )
                    """
                )
            conn.commit()

    def health_check(self) -> dict[str, Any]:
        try:
            with self._connect() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1 AS ok")
                    cur.fetchone()
            return {"backend": self.backend_name, "connected": True}
        except Exception as exc:
            return {"backend": self.backend_name, "connected": False, "error": str(exc)}

    def list_products(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products ORDER BY id ASC")
                rows = cur.fetchall()
        return [self._serialize_product(row) for row in rows]

    def get_new_collections(self, limit: int = 8) -> list[dict[str, Any]]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products ORDER BY id DESC LIMIT %s", (int(limit),))
                rows = cur.fetchall()
        return [self._serialize_product(row) for row in rows]

    def get_popular_in_women(self, limit: int = 4) -> list[dict[str, Any]]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM products WHERE LOWER(category) = 'women' ORDER BY id ASC LIMIT %s",
                    (int(limit),),
                )
                rows = cur.fetchall()
        return [self._serialize_product(row) for row in rows]

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, dict[str, Any]]:
        clean_ids = [int(pid) for pid in product_ids]
        if not clean_ids:
            return {}
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products WHERE id = ANY(%s)", (clean_ids,))
                rows = cur.fetchall()
        return {int(row["id"]): self._serialize_product(row) for row in rows}

    def add_product(
        self, name: str, image: str, category: str, new_price: float, old_price: float
    ) -> dict[str, Any]:
        now_dt = datetime.now(timezone.utc)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO products (name, image, category, new_price, old_price, date, available)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING *
                    """,
                    (name, image, category, float(new_price), float(old_price), now_dt, True),
                )
                row = cur.fetchone()
            conn.commit()
        return self._serialize_product(row)

    def update_product(self, product_id: int, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        allowed = {"name", "image", "category", "new_price", "old_price", "available"}
        filtered = {k: v for k, v in updates.items() if k in allowed and v is not None}

        with self._connect() as conn:
            with conn.cursor() as cur:
                if not filtered:
                    cur.execute("SELECT * FROM products WHERE id = %s", (int(product_id),))
                    row = cur.fetchone()
                    return self._serialize_product(row) if row else None

                assignments = sql.SQL(", ").join(
                    sql.SQL("{} = %s").format(sql.Identifier(col)) for col in filtered
                )
                query = sql.SQL("UPDATE products SET {} WHERE id = %s RETURNING *").format(assignments)
                params = list(filtered.values()) + [int(product_id)]
                cur.execute(query, params)
                row = cur.fetchone()
            conn.commit()
        return self._serialize_product(row) if row else None

    def remove_product(self, product_id: int) -> bool:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM products WHERE id = %s", (int(product_id),))
                deleted = cur.rowcount > 0
            conn.commit()
        return deleted

    def get_user_cart(self, user_id: str) -> dict[str, int]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT cart_data FROM carts WHERE user_id = %s", (str(user_id),))
                row = cur.fetchone()
        if not row:
            return {}
        raw_cart = row.get("cart_data")
        if isinstance(raw_cart, str):
            raw_cart = json.loads(raw_cart)
        if not isinstance(raw_cart, dict):
            return {}
        return {str(k): int(v) for k, v in raw_cart.items()}

    def update_user_cart(self, user_id: str, cart_data: dict[str, int]) -> None:
        normalized = {str(k): int(v) for k, v in cart_data.items()}
        now_dt = datetime.now(timezone.utc)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO carts (user_id, cart_data, updated_at)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (user_id) DO UPDATE
                    SET cart_data = EXCLUDED.cart_data,
                        updated_at = EXCLUDED.updated_at
                    """,
                    (str(user_id), Jsonb(normalized), now_dt),
                )
            conn.commit()

    def create_order(
        self,
        user_id: Optional[str],
        items: list[dict[str, Any]],
        subtotal: float,
        discount: float,
        total: float,
        promo_code: Optional[str],
    ) -> int:
        now_dt = datetime.now(timezone.utc)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orders (user_id, items, subtotal, discount, total, promo_code, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        str(user_id) if user_id is not None else None,
                        Jsonb(items),
                        float(subtotal),
                        float(discount),
                        float(total),
                        promo_code,
                        now_dt,
                    ),
                )
                row = cur.fetchone()
            conn.commit()
        return int(row["id"])

    def subscribe_newsletter(self, email: str) -> bool:
        now_dt = datetime.now(timezone.utc)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO newsletter_subscribers (email, subscribed_at)
                    VALUES (%s, %s)
                    ON CONFLICT (email) DO NOTHING
                    RETURNING id
                    """,
                    (email, now_dt),
                )
                row = cur.fetchone()
            conn.commit()
        return row is not None
