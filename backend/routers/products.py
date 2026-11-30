import shutil
import time
from pathlib import Path
from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import JSONResponse
from config import settings
from db import get_data_repo
from db.base import StoreDataRepository
from schemas import AddProductRequest, RemoveProductRequest, UpdateProductRequest

router = APIRouter(tags=["products"])


def _allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in settings.ALLOWED_EXTENSIONS


@router.post("/upload")
def upload_image(request: Request, product: UploadFile = File(...)):
    if not product or not product.filename:
        return JSONResponse(status_code=400, content={"success": 0, "message": "No file uploaded"})

    if not _allowed_file(product.filename):
        return JSONResponse(status_code=400, content={"success": 0, "message": "Unsupported image format"})

    settings.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    ext = product.filename.rsplit(".", 1)[1].lower()
    filename = f"product_{int(time.time() * 1000)}.{ext}"
    dest = Path(settings.UPLOAD_FOLDER) / filename

    with dest.open("wb") as out:
        shutil.copyfileobj(product.file, out)

    if settings.IS_VERCEL:
        return {"success": 1, "image_url": f"/api/images/{filename}"}
    base = str(request.base_url).rstrip("/")
    return {"success": 1, "image_url": f"{base}/images/{filename}"}


@router.post("/addproduct")
@router.post("/add-product")
def add_product(
    payload: AddProductRequest,
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    created = data_repo.add_product(
        name=payload.name.strip(),
        image=payload.image.strip(),
        category=payload.category.strip().lower(),
        new_price=float(payload.new_price),
        old_price=float(payload.old_price),
    )
    return {"success": True, "id": created["id"], "name": created["name"]}


@router.post("/removeproduct")
@router.post("/Remove-product")
def remove_product(
    payload: RemoveProductRequest,
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    data_repo.remove_product(payload.id)
    return {"success": True, "name": payload.name}


@router.put("/updateproduct/{product_id}")
def update_product(
    product_id: int,
    payload: UpdateProductRequest,
    data_repo: StoreDataRepository = Depends(get_data_repo),
):
    updates = payload.model_dump(exclude_unset=True)
    if "category" in updates and updates["category"] is not None:
        updates["category"] = updates["category"].strip().lower()
    if "name" in updates and updates["name"] is not None:
        updates["name"] = updates["name"].strip()

    updated = data_repo.update_product(product_id, updates)
    if not updated:
        return JSONResponse(status_code=404, content={"success": False, "message": "Product not found"})
    return {"success": True, "product": updated}


@router.get("/allproducts")
def all_products(data_repo: StoreDataRepository = Depends(get_data_repo)):
    return data_repo.list_products()


@router.get("/newcollections")
def new_collections(data_repo: StoreDataRepository = Depends(get_data_repo)):
    return data_repo.get_new_collections(limit=8)


@router.get("/popularinwomen")
def popular_in_women(data_repo: StoreDataRepository = Depends(get_data_repo)):
    return data_repo.get_popular_in_women(limit=4)
