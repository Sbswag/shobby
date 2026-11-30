from datetime import datetime, timezone
from typing import Any, Optional
from pymongo import ASCENDING, DESCENDING, MongoClient, ReturnDocument
from db.base import SEED_PRODUCTS, StoreDataRepository


class MongoStoreRepository(StoreDataRepository):
    """MongoDB (pymongo) repository for products, carts, orders, and newsletter objects."""

    backend_name = "mongodb"

    def __init__(self, mongo_uri: str, db_name: str, client: Optional[MongoClient] = None):
        self.client = client or MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[db_name]
        self.products = self.db["products"]
        self.carts = self.db["carts"]
        self.orders = self.db["orders"]
        self.newsletter = self.db["newsletter_subscribers"]
        self.counters = self.db["counters"]

    def _next_sequence(self, counter_name: str) -> int:
        doc = self.counters.find_one_and_update(
            {"_id": counter_name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(doc["seq"])

    @staticmethod
    def _serialize_product(doc: dict[str, Any]) -> dict[str, Any]:
        date_val = doc.get("date")
        return {
            "id": int(doc["id"]),
            "name": doc["name"],
            "image": doc["image"],
            "category": doc["category"],
            "new_price": float(doc["new_price"]),
            "old_price": float(doc["old_price"]),
            "date": date_val.isoformat() if hasattr(date_val, "isoformat") else str(date_val),
            "available": bool(doc.get("available", True)),
        }

    def init_and_seed(self, base_url: str, seed: bool = True) -> None:
        self.products.create_index([("id", ASCENDING)], unique=True)
        self.carts.create_index([("user_id", ASCENDING)], unique=True)
        self.newsletter.create_index([("email", ASCENDING)], unique=True)

        if seed and self.products.count_documents({}) == 0:
            base = base_url.rstrip("/")
            now_dt = datetime.now(timezone.utc)
            docs = [
                {
                    "id": pid,
                    "name": name,
                    "image": f"{base}/images/{img}",
                    "category": cat,
                    "new_price": float(new_p),
                    "old_price": float(old_p),
                    "date": now_dt,
                    "available": True,
                }
                for pid, name, cat, img, new_p, old_p in SEED_PRODUCTS
            ]
            self.products.insert_many(docs)
            self.counters.update_one(
                {"_id": "product_id"},
                {"$set": {"seq": len(SEED_PRODUCTS)}},
                upsert=True,
            )

    def health_check(self) -> dict[str, Any]:
        try:
            self.client.admin.command("ping")
            return {"backend": self.backend_name, "connected": True}
        except Exception as exc:
            return {"backend": self.backend_name, "connected": False, "error": str(exc)}

    def list_products(self) -> list[dict[str, Any]]:
        cursor = self.products.find({}).sort("id", ASCENDING)
        return [self._serialize_product(doc) for doc in cursor]

    def get_new_collections(self, limit: int = 8) -> list[dict[str, Any]]:
        cursor = self.products.find({}).sort("id", DESCENDING).limit(limit)
        return [self._serialize_product(doc) for doc in cursor]

    def get_popular_in_women(self, limit: int = 4) -> list[dict[str, Any]]:
        cursor = (
            self.products.find({"category": {"$regex": "^women$", "$options": "i"}})
            .sort("id", ASCENDING)
            .limit(limit)
        )
        return [self._serialize_product(doc) for doc in cursor]

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, dict[str, Any]]:
        if not product_ids:
            return {}
        cursor = self.products.find({"id": {"$in": product_ids}})
        return {int(doc["id"]): self._serialize_product(doc) for doc in cursor}

    def add_product(
        self, name: str, image: str, category: str, new_price: float, old_price: float
    ) -> dict[str, Any]:
        product_id = self._next_sequence("product_id")
        doc = {
            "id": product_id,
            "name": name,
            "image": image,
            "category": category,
            "new_price": float(new_price),
            "old_price": float(old_price),
            "date": datetime.now(timezone.utc),
            "available": True,
        }
        self.products.insert_one(doc)
        return self._serialize_product(doc)

    def update_product(self, product_id: int, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        allowed = {"name", "image", "category", "new_price", "old_price", "available"}
        filtered = {k: v for k, v in updates.items() if k in allowed and v is not None}
        if not filtered:
            doc = self.products.find_one({"id": product_id})
            return self._serialize_product(doc) if doc else None

        doc = self.products.find_one_and_update(
            {"id": product_id},
            {"$set": filtered},
            return_document=ReturnDocument.AFTER,
        )
        return self._serialize_product(doc) if doc else None

    def remove_product(self, product_id: int) -> bool:
        res = self.products.delete_one({"id": product_id})
        return res.deleted_count > 0

    def get_user_cart(self, user_id: str) -> dict[str, int]:
        doc = self.carts.find_one({"user_id": str(user_id)})
        if not doc or not isinstance(doc.get("cartData"), dict):
            return {}
        return {str(k): int(v) for k, v in doc["cartData"].items()}

    def update_user_cart(self, user_id: str, cart_data: dict[str, int]) -> None:
        self.carts.update_one(
            {"user_id": str(user_id)},
            {
                "$set": {
                    "user_id": str(user_id),
                    "cartData": {str(k): int(v) for k, v in cart_data.items()},
                    "updated_at": datetime.now(timezone.utc),
                }
            },
            upsert=True,
        )

    def create_order(
        self,
        user_id: Optional[str],
        items: list[dict[str, Any]],
        subtotal: float,
        discount: float,
        total: float,
        promo_code: Optional[str],
    ) -> int:
        order_id = self._next_sequence("order_id")
        self.orders.insert_one(
            {
                "id": order_id,
                "user_id": str(user_id) if user_id is not None else None,
                "items": items,
                "subtotal": float(subtotal),
                "discount": float(discount),
                "total": float(total),
                "promo_code": promo_code,
                "created_at": datetime.now(timezone.utc),
            }
        )
        return order_id

    def subscribe_newsletter(self, email: str) -> bool:
        res = self.newsletter.update_one(
            {"email": email},
            {"$setOnInsert": {"email": email, "subscribed_at": datetime.now(timezone.utc)}},
            upsert=True,
        )
        return res.upserted_id is not None

    def close(self) -> None:
        self.client.close()
