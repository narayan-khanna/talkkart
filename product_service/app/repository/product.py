from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate

class ProductRepository:
    @staticmethod
    async def get_all(db: AsyncSession):
        result = await db.execute(select(Product))
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, product_in: ProductCreate):
        product = Product(**product_in.dict())
        db.add(product)
        await db.commit()
        await db.refresh(product)
        return product

    @staticmethod
    async def update(db: AsyncSession, product_id: int, product_in: ProductUpdate):
        result = await db.get(Product, product_id)
        if not result:
            return None
        for field, value in product_in.dict().items():
            setattr(result, field, value)
        await db.commit()
        await db.refresh(result)
        return result

    @staticmethod
    async def get_by_id(db: AsyncSession, product_id: int):
        return await db.get(Product, product_id)

    @staticmethod
    async def delete(db: AsyncSession, product_id: int):
        product = await db.get(Product, product_id)
        if not product:
            return None
        await db.delete(product)
        await db.commit()
        return product
