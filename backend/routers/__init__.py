from routers.auth_router import router as auth_router
from routers.cart_router import router as cart_router
from routers.products import router as products_router

__all__ = ["products_router", "auth_router", "cart_router"]
