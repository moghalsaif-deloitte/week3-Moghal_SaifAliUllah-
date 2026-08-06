from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine

from app.models import cart, category, order, product, user


from app.routers.cart_router import router as cart_router
from app.routers.category_router import router as category_router
from app.routers.order_router import router as order_router
from app.routers.product_router import router as product_router
from app.routers.user_router import router as user_router

Base.metadata.create_all(engine)

app = FastAPI(title="Online Shopping API",description="Backend API for the online shopping application")

app.include_router(user_router)
app.include_router(product_router)
app.include_router(category_router)
app.include_router(cart_router)
app.include_router(order_router)


@app.get("/")
def root():
    return {"message": "Online Shopping API is running"}