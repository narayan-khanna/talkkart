from fastapi import FastAPI
from app.api.routes import product
from app.core.logging import logger
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Product Microservice")

app.include_router(product.router)

origins = [
    "http://localhost:3000",   # React local dev
    "http://127.0.0.1:3000",   # Alternate local
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    logger.info("Health check triggered")
    return {"status": "ok"}


from app.db.base import Base
from app.db.session import engine

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


