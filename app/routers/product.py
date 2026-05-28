from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.product import ProductService
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse, ProductListResponse
from app.auth.jwt import verify_token, get_current_user   # ← add this

router = APIRouter(prefix="/api/v1/products", tags=["Products"])

def get_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    return ProductService(db)


@router.get("/", response_model=ProductListResponse)
async def list_products(
    page: int = 1,
    size: int = 10,
    service: ProductService = Depends(get_service),
    current_user: dict = Depends(get_current_user),   # ← protected
):
    return await service.list_products(page=page, size=size)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    service: ProductService = Depends(get_service),
    current_user: dict = Depends(get_current_user),   # ← protected
):
    return await service.get_product(product_id)


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_service),
    current_user: dict = Depends(get_current_user),   # ← protected
):
    return await service.create_product(data)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    data: ProductUpdate,
    service: ProductService = Depends(get_service),
    current_user: dict = Depends(get_current_user),   # ← protected
):
    return await service.update_product(product_id, data)


@router.delete("/{product_id}")
async def delete_product(
    product_id: str,
    service: ProductService = Depends(get_service),
    current_user: dict = Depends(get_current_user),   # ← protected
):
    return await service.delete_product(product_id)