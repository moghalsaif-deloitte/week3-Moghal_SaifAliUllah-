from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository

class CartService:

    def __init__(self):
        self.cart_repository = CartRepository()
        self.product_repository = ProductRepository()

    def get_cart(self, db: Session, user_id: int):
        return self.cart_repository.get_cart_by_user_id(db, user_id)

    def add_item(self,db: Session,user_id: int,product_id: int,quantity: int):

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        product = self.product_repository.get_product_by_id(db, product_id)

        if product is None:
            raise ValueError("Product not found")
        existing_item = self.cart_repository.get_cart_item_by_product(db,user_id,product_id)
        total_quantity = quantity

        if existing_item:
            total_quantity = existing_item.quantity + quantity

        if total_quantity > product.available_quantity:
            raise ValueError("Requested quantity exceeds available stock")
        
        if existing_item:
            existing_item.quantity = total_quantity
            return self.cart_repository.update_cart_item(db,existing_item)
        
        cart_item = CartItem(user_id=user_id,product_id=product_id,quantity=quantity)

        return self.cart_repository.create_cart_item(db, cart_item)
    
    def update_item(self,db: Session,cart_item_id: int,quantity: int):

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        cart_item = self.cart_repository.get_cart_item_by_id(db,cart_item_id)

        if cart_item is None:
            raise ValueError("Cart item not found")

        product = self.product_repository.get_product_by_id(db,cart_item.product_id)

        if product is None:
            raise ValueError("Product not found")

        if quantity > product.available_quantity:
            raise ValueError("Requested quantity exceeds available stock")

        cart_item.quantity = quantity

        return self.cart_repository.update_cart_item(db,cart_item)

    def remove_item(self,db: Session,cart_item_id: int):
        cart_item = self.cart_repository.get_cart_item_by_id(db,cart_item_id)

        if cart_item is None:
            raise ValueError("Cart item not found")

        return self.cart_repository.delete_cart_item(db,cart_item)

    def get_cart_summary(self,db: Session,user_id: int):
        return self.cart_repository.get_cart_summary(db,user_id)
