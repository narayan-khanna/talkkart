from fastapi import FastAPI
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.api.v1.user_routes import router as user_router
from app.exceptions.handlers import register_exception_handlers
from fastapi.middleware.cors import CORSMiddleware


settings = get_settings()
setup_logging()

app = FastAPI(title=settings.APP_NAME)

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

# Register routes
app.include_router(user_router, prefix="/api/v1/users")

# Register exception handlers
register_exception_handlers(app)

@app.get("/health")
def health_check():
    return {"status": "ok"}


from app.db.base import Base
from app.db.session import engine

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
