from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.repositories.product import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate, ProductListResponse

class ProductService:
    def __init__(self, db: AsyncSession):
        self.repo = ProductRepository(db)

    async def list_products(self, page: int = 1, size: int = 10) -> ProductListResponse:
        skip = (page - 1) * size
        items, total = await self.repo.get_all(skip=skip, limit=size)
        return ProductListResponse(items=items, total=total, page=page, size=size)

    async def get_product(self, product_id: str):
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product

    async def create_product(self, data: ProductCreate):
        return await self.repo.create(data)

    async def update_product(self, product_id: str, data: ProductUpdate):
        await self.get_product(product_id)  # 404 guard
        return await self.repo.update(product_id, data)

    async def delete_product(self, product_id: str):
        await self.get_product(product_id)  # 404 guard
        await self.repo.delete(product_id)
        return {"message": "Product deleted"}