from abc import ABC, abstractmethod
from typing import Any, Optional

SEED_PRODUCTS = [
    # Women (1 - 12)
    (1, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_1.png", 50.0, 80.5),
    (2, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_2.png", 85.0, 120.5),
    (3, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_3.png", 60.0, 100.5),
    (4, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_4.png", 100.0, 150.0),
    (5, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_5.png", 85.0, 120.5),
    (6, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_6.png", 85.0, 120.5),
    (7, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_7.png", 85.0, 120.5),
    (8, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_8.png", 100.0, 150.0),
    (9, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_9.png", 85.0, 120.5),
    (10, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_10.png", 85.0, 120.5),
    (11, "Striped Flutter Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_11.png", 85.0, 120.5),
    (12, "Sleeve Overlap Collar Peplum Hem Blouse", "women", "product_12.png", 50.0, 80.5),
    # Men (13 - 24)
    (13, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_13.png", 85.0, 120.5),
    (14, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_14.png", 60.0, 100.5),
    (15, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_15.png", 50.0, 80.5),
    (16, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_16.png", 85.0, 120.5),
    (17, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_17.png", 60.0, 100.5),
    (18, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_18.png", 85.0, 120.5),
    (19, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_19.png", 85.0, 120.5),
    (20, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_20.png", 85.0, 120.5),
    (21, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_21.png", 85.0, 120.5),
    (22, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_22.png", 85.0, 120.5),
    (23, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_23.png", 85.0, 120.5),
    (24, "Men Green Solid Zippered Full-Zip Slim Fit Bomber Jacket", "men", "product_24.png", 85.0, 120.5),
    # Kids (25 - 36)
    (25, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_25.png", 85.0, 120.5),
    (26, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_26.png", 85.0, 120.5),
    (27, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_27.png", 85.0, 120.5),
    (28, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_28.png", 100.0, 150.0),
    (29, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_29.png", 85.0, 120.5),
    (30, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_30.png", 85.0, 120.5),
    (31, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_31.png", 85.0, 120.5),
    (32, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_32.png", 85.0, 120.5),
    (33, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_33.png", 85.0, 120.5),
    (34, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_34.png", 85.0, 120.5),
    (35, "Boys Green Colourblocked Hooded Sweatshirt", "kid", "product_35.png", 85.0, 120.5),
    (36, "Boys Orange Colourblocked Hooded Sweatshirt", "kid", "product_36.png", 85.0, 120.5),
]


class AuthRepository(ABC):
    """Authentication & user persistence interface (PostgreSQL)."""

    backend_name: str = "postgres"

    @abstractmethod
    def init_schema(self) -> None:
        ...

    @abstractmethod
    def health_check(self) -> dict[str, Any]:
        ...

    @abstractmethod
    def get_user_by_email(self, email: str) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def create_user(self, name: str, email: str, password_hash: str) -> dict[str, Any]:
        ...

    def close(self) -> None:
        pass


class StoreDataRepository(ABC):
    """Store object persistence interface (products, carts, orders, newsletter)."""

    backend_name: str = "postgres"

    @abstractmethod
    def init_and_seed(self, base_url: str, seed: bool = True) -> None:
        ...

    @abstractmethod
    def health_check(self) -> dict[str, Any]:
        ...

    @abstractmethod
    def list_products(self) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def get_new_collections(self, limit: int = 8) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def get_popular_in_women(self, limit: int = 4) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, dict[str, Any]]:
        ...

    @abstractmethod
    def add_product(
        self, name: str, image: str, category: str, new_price: float, old_price: float
    ) -> dict[str, Any]:
        ...

    @abstractmethod
    def update_product(self, product_id: int, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        ...

    @abstractmethod
    def remove_product(self, product_id: int) -> bool:
        ...

    @abstractmethod
    def get_user_cart(self, user_id: str) -> dict[str, int]:
        ...

    @abstractmethod
    def update_user_cart(self, user_id: str, cart_data: dict[str, int]) -> None:
        ...

    @abstractmethod
    def create_order(
        self,
        user_id: Optional[str],
        items: list[dict[str, Any]],
        subtotal: float,
        discount: float,
        total: float,
        promo_code: Optional[str],
    ) -> int:
        ...

    @abstractmethod
    def subscribe_newsletter(self, email: str) -> bool:
        ...

    def close(self) -> None:
        pass
