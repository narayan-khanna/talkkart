from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.product import ProductCreate, ProductUpdate
from app.repository.product import ProductRepository
from app.exceptions.http_exceptions import NotFoundException

class ProductService:
    @staticmethod
    async def list_products(db: AsyncSession):
        return await ProductRepository.get_all(db)

    @staticmethod
    async def create_product(db: AsyncSession, product: ProductCreate):
        return await ProductRepository.create(db, product)

    @staticmethod
    async def update_product(db: AsyncSession, product_id: int, product: ProductUpdate):
        updated = await ProductRepository.update(db, product_id, product)
        if not updated:
            raise NotFoundException("Product not found")
        return updated

    @staticmethod
    async def get_product(db: AsyncSession, product_id: int):
        product = await ProductRepository.get_by_id(db, product_id)
        if not product:
            raise NotFoundException("Product not found")
        return product

    @staticmethod
    async def delete_product(db: AsyncSession, product_id: int):
        product = await ProductRepository.delete(db, product_id)
        if not product:
            raise NotFoundException("Product not found")
        return product
