from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from typing import Optional

class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self, skip: int = 0, limit: int = 10) -> tuple[list[Product], int]:
        count_q = select(func.count()).select_from(Product).where(Product.is_active == True)
        total = (await self.db.execute(count_q)).scalar()

        q = select(Product).where(Product.is_active == True).offset(skip).limit(limit)
        result = await self.db.execute(q)
        return result.scalars().all(), total

    async def get_by_id(self, product_id: str) -> Optional[Product]:
        q = select(Product).where(Product.id == product_id)
        result = await self.db.execute(q)
        return result.scalar_one_or_none()

    async def create(self, data: ProductCreate) -> Product:
        product = Product(**data.model_dump())
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def update(self, product_id: str, data: ProductUpdate) -> Optional[Product]:
        payload = {k: v for k, v in data.model_dump().items() if v is not None}
        if not payload:
            return await self.get_by_id(product_id)
        q = update(Product).where(Product.id == product_id).values(**payload).returning(Product)
        result = await self.db.execute(q)
        return result.scalar_one_or_none()

    async def delete(self, product_id: str) -> bool:
        q = update(Product).where(Product.id == product_id).values(is_active=False)
        result = await self.db.execute(q)
        return result.rowcount > 0