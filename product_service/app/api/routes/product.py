import os
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductHit, ProductUpdate, ProductOut, SearchRequest
from app.services.product_service import ProductService
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue, Range
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


router = APIRouter(prefix="/products", tags=["Products"])
model = SentenceTransformer(EMBEDDING_MODEL)
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
COLLECTION = os.getenv("QDRANT_COLLECTION", "products")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
qdrant = QdrantClient(url=f"http://{QDRANT_HOST}:{QDRANT_PORT}")


@router.get("/", response_model=list[ProductOut])
async def list_products(db: AsyncSession = Depends(get_db)):
    return await ProductService.list_products(db)

@router.post("/", response_model=ProductOut)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    return await ProductService.create_product(db, product)

@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    return await ProductService.get_product(db, product_id)

@router.put("/{product_id}", response_model=ProductOut)
async def update_product(product_id: int, product: ProductUpdate, db: AsyncSession = Depends(get_db)):
    return await ProductService.update_product(db, product_id, product)

@router.delete("/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    return await ProductService.delete_product(db, product_id)


@router.post("/search", response_model=List[ProductHit])
def search(req: SearchRequest):
    if not req.product_name:
        raise HTTPException(status_code=400, detail="product_name is required")
    if req.k <= 0: # type: ignore
        raise HTTPException(status_code=400, detail="k must be > 0")

    # encode the query using same model used in ingestion
    query_vec = model.encode(req.product_name, convert_to_numpy=True).tolist()

    # search Qdrant; no filters, only vector similarity
    results = qdrant.search(
      collection_name=COLLECTION,
      query_vector=query_vec,
      limit=5,
      with_payload=True,
      with_vectors=False,
    )

    hits = []
    for r in results:
        payload = r.payload or {}
        hits.append(ProductHit(
            id=str(payload.get("id") or r.id),
            name=payload.get("name"),
            description=payload.get("description"),
            category=payload.get("category"),
            price=payload.get("price"),
            stock=payload.get("stock"),
            is_active=payload.get("is_active"),
            score=float(r.score) if r.score is not None else 0.0,
            payload=payload
        ))

    return hits

# def build_qdrant_filter_from_request(req: SearchRequest):
#     must_conditions = []

#     if req.category:
#         must_conditions.append(FieldCondition(key="category", match=MatchValue(value=req.category)))

#     if req.price_min is not None or req.price_max is not None:
#         rng = Range(gte=req.price_min, lte=req.price_max)
#         must_conditions.append(FieldCondition(key="price", range=rng))

#     if req.stock_min is not None or req.stock_max is not None:
#         rng = Range(gte=req.stock_min, lte=req.stock_max)
#         must_conditions.append(FieldCondition(key="stock", range=rng))

#     if req.is_active is not None:
#         # match boolean values in payload
#         must_conditions.append(FieldCondition(key="is_active", match=MatchValue(value=req.is_active)))

#     if not must_conditions:
#         return None

#     return Filter(must=must_conditions)
