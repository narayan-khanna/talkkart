from fastapi import FastAPI
from app.api.v1 import cart_routes
from app.core.logging import setup_logger
from app.core.exceptions import CartException, cart_exception_handler
from fastapi.middleware.cors import CORSMiddleware

setup_logger()

app = FastAPI(title="Cart Microservice")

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


# Global Exception Handlers
app.add_exception_handler(CartException, cart_exception_handler)

# Route registration
app.include_router(cart_routes.router)

from app.db.base import Base
from app.db.session import engine

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# @app.get("/")
# def health_check():
#     return {"status": "Cart service is up"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
