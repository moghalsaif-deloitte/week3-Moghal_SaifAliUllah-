from fastapi import FastAPI

from app.core.logger import get_logger, setup_logging
from app.db.base import Base
from app.db.session import engine
from fastapi import Request
from fastapi.responses import JSONResponse
from app.models import cart, category, order, product, user

from app.core.logger import setup_logging, get_logger


from app.routers.auth_router import router as auth_router
from app.routers.user_router import router as user_router
from app.routers.product_router import router as product_router
from app.routers.cart_router import router as cart_router
from app.routers.order_router import router as order_router
from app.routers.admin_router import router as admin_router


setup_logging()

logger = get_logger(__name__)

app = FastAPI(
    title="Online Shopping API",
    description=(
        "A shopping platform API with user authentication, "
        "customer carts, checkout, and admin management."
    ),
    version="2.0.0",
)


Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(admin_router)


logger.info("Online Shopping API started")
