from typing import Optional
from fastapi import APIRouter, Depends, Header, Response
from fastapi.responses import JSONResponse
from auth import extract_user_id_from_headers, get_current_user_id
from db import get_auth_repo, get_data_repo
from db.base import AuthRepository, StoreDataRepository
from schemas import CartItemRequest, CheckoutRequest, NewsletterRequest, PromoValidateRequest

router = APIRouter(tags=["cart"])

PROMO_CODES = {
    "SHOBBY10": 0.10,
    "WELCOME20": 0.20,
}


@router.post("/addtocart")
def add_to_cart(
    payload: CartItemRequest,
    user_id: str = Depends(get_current_user_id),
    auth_repo: AuthRepository = Depends(get_auth_repo),
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    if not auth_repo.get_user_by_id(user_id):
        return JSONResponse(status_code=404, content={"errors": "User not found"})

    cart = data_repo.get_user_cart(user_id)
    key = str(payload.itemId)
    cart[key] = int(cart.get(key, 0)) + 1
    data_repo.update_user_cart(user_id, cart)
    return Response(content="Added", media_type="text/plain")


@router.post("/removefromcart")
def remove_from_cart(
    payload: CartItemRequest,
    user_id: str = Depends(get_current_user_id),
    auth_repo: AuthRepository = Depends(get_auth_repo),
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    if not auth_repo.get_user_by_id(user_id):
        return JSONResponse(status_code=404, content={"errors": "User not found"})

    cart = data_repo.get_user_cart(user_id)
    key = str(payload.itemId)
    current_qty = int(cart.get(key, 0))
    if current_qty > 1:
        cart[key] = current_qty - 1
    elif key in cart:
        cart[key] = 0

    data_repo.update_user_cart(user_id, cart)
    return Response(content="Removed", media_type="text/plain")


@router.post("/getcart")
def get_cart(
    user_id: str = Depends(get_current_user_id),
    auth_repo: AuthRepository = Depends(get_auth_repo),
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    if not auth_repo.get_user_by_id(user_id):
        return JSONResponse(status_code=404, content={"errors": "User not found"})
    return data_repo.get_user_cart(user_id)


@router.post("/validate-promo")
def validate_promo(payload: PromoValidateRequest):
    code = payload.code.strip().upper()
    if code in PROMO_CODES:
        rate = PROMO_CODES[code]
        return {
            "valid": True,
            "code": code,
            "discount_rate": rate,
            "discount_percent": int(rate * 100),
        }
    return JSONResponse(
        status_code=400,
        content={"valid": False, "message": "Invalid promo code. Try SHOBBY10 or WELCOME20."},
    )


@router.post("/checkout")
def checkout(
    payload: CheckoutRequest,
    auth_token: Optional[str] = Header(default=None, alias="auth-token"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    if not payload.items:
        return JSONResponse(status_code=400, content={"success": False, "message": "Your cart is empty."})

    ids = [item.id for item in payload.items if item.quantity > 0]
    products_map = data_repo.get_products_by_ids(ids)

    verified_items = []
    subtotal = 0.0
    for item in payload.items:
        if item.quantity <= 0 or item.id not in products_map:
            continue
        product = products_map[item.id]
        line_total = round(float(product["new_price"]) * item.quantity, 2)
        subtotal += line_total
        verified_items.append(
            {
                "id": product["id"],
                "name": product["name"],
                "unit_price": float(product["new_price"]),
                "quantity": item.quantity,
                "line_total": line_total,
            }
        )

    if not verified_items:
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "No valid products found in checkout."},
        )

    subtotal = round(subtotal, 2)
    promo_code = (payload.promo_code or "").strip().upper() or None
    rate = PROMO_CODES.get(promo_code, 0.0) if promo_code else 0.0
    discount = round(subtotal * rate, 2)
    total = round(subtotal - discount, 2)

    user_id = extract_user_id_from_headers(auth_token=auth_token, authorization=authorization)
    order_id = data_repo.create_order(
        user_id=user_id,
        items=verified_items,
        subtotal=subtotal,
        discount=discount,
        total=total,
        promo_code=promo_code,
    )

    if user_id:
        data_repo.update_user_cart(user_id, {})

    return {
        "success": True,
        "order_id": order_id,
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
        "message": "Order placed successfully!",
    }


@router.post("/newsletter")
def subscribe_newsletter(
    payload: NewsletterRequest,
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    email = payload.email.strip().lower()
    if not email or "@" not in email:
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Please enter a valid email address."},
        )

    created = data_repo.subscribe_newsletter(email)
    msg = (
        "Subscribed successfully! Watch your inbox for exclusive offers."
        if created
        else "You are already subscribed to Shobby updates!"
    )
    return {"success": True, "message": msg}
