from typing import Any, Optional
from pydantic import BaseModel, Field


class AddProductRequest(BaseModel):
    name: str = Field(..., min_length=1)
    image: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    new_price: float
    old_price: float


class RemoveProductRequest(BaseModel):
    id: int
    name: Optional[str] = None


class UpdateProductRequest(BaseModel):
    name: Optional[str] = None
    image: Optional[str] = None
    category: Optional[str] = None
    new_price: Optional[float] = None
    old_price: Optional[float] = None
    available: Optional[bool] = None


class SignupRequest(BaseModel):
    username: Optional[str] = None
    name: Optional[str] = None
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class CartItemRequest(BaseModel):
    itemId: int | str


class PromoValidateRequest(BaseModel):
    code: str


class CheckoutItem(BaseModel):
    id: int
    quantity: int


class CheckoutRequest(BaseModel):
    items: list[CheckoutItem] = Field(default_factory=list)
    promo_code: Optional[str] = None


class NewsletterRequest(BaseModel):
    email: str


class ProductOut(BaseModel):
    id: int
    name: str
    image: str
    category: str
    new_price: float
    old_price: float
    date: Any
    available: bool = True
