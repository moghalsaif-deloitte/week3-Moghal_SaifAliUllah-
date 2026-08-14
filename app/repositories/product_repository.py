from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    """
    Handles all database operations related to products.
    """

    def get_all_products(
        self,
        db: Session,
        include_inactive: bool = False,
    ) -> list[Product]:
        """
        Return all products.

        By default, inactive products are excluded.
        Admin operations can pass include_inactive=True.
        """
        query = db.query(Product)

        if not include_inactive:
            query = query.filter(Product.is_active.is_(True))

        return query.order_by(
            Product.product_name.asc()
        ).all()

    def get_product_by_id(
        self,
        db: Session,
        product_id: int,
        include_inactive: bool = False,
    ) -> Product | None:
        """
        Find a product by ID.
        """
        query = db.query(Product).filter(
            Product.product_id == product_id
        )

        if not include_inactive:
            query = query.filter(
                Product.is_active.is_(True)
            )

        return query.first()

    def get_by_name(
        self,
        db: Session,
        product_name: str,
        include_inactive: bool = False,
    ) -> Product | None:
        """
        Find a product by its exact name.
        """
        query = db.query(Product).filter(
            Product.product_name == product_name
        )

        if not include_inactive:
            query = query.filter(
                Product.is_active.is_(True)
            )

        return query.first()

    def search_products(
        self,
        db: Session,
        name: str | None = None,
        category_id: int | None = None,
        include_inactive: bool = False,
    ) -> list[Product]:
        """
        Search products by name and/or category.

        Only active products are returned by default.
        """
        query = db.query(Product)

        if not include_inactive:
            query = query.filter(
                Product.is_active.is_(True)
            )

        if name:
            query = query.filter(
                Product.product_name.ilike(f"%{name}%")
            )

        if category_id is not None:
            query = query.filter(
                Product.category_id == category_id
            )

        return query.order_by(
            Product.product_name.asc()
        ).all()

    def create_product(
        self,
        db: Session,
        product_data: dict,
    ) -> Product:
        """
        Create a new product.
        """
        product_data = dict(product_data)

        # New products are active by default.
        product_data.setdefault("is_active", True)

        product = Product(**product_data)

        db.add(product)
        db.commit()
        db.refresh(product)

        return product

    def update_product(
        self,
        db: Session,
        product_id: int,
        product_data: dict,
    ) -> Product | None:
        """
        Update an existing product.

        Returns None if the product does not exist.
        """
        product = self.get_product_by_id(
            db=db,
            product_id=product_id,
            include_inactive=True,
        )

        if product is None:
            return None

        # Do not allow the primary key to be changed.
        product_data = dict(product_data)
        product_data.pop("product_id", None)

        for field, value in product_data.items():
            if hasattr(product, field):
                setattr(product, field, value)

        db.commit()
        db.refresh(product)

        return product

    def deactivate_product(
        self,
        db: Session,
        product_id: int,
    ) -> Product | None:
        """
        Deactivate a product without physically deleting it.
        """
        product = self.get_product_by_id(
            db=db,
            product_id=product_id,
            include_inactive=True,
        )

        if product is None:
            return None

        product.is_active = False

        db.commit()
        db.refresh(product)

        return product

    def activate_product(
        self,
        db: Session,
        product_id: int,
    ) -> Product | None:
        """
        Reactivate a previously deactivated product.
        """
        product = self.get_product_by_id(
            db=db,
            product_id=product_id,
            include_inactive=True,
        )

        if product is None:
            return None

        product.is_active = True

        db.commit()
        db.refresh(product)

        return product

    def delete_product(
        self,
        db: Session,
        product_id: int,
    ) -> bool:
        """
        Permanently delete a product.

        Deactivation is generally safer because products may be
        referenced by order details.
        """
        product = self.get_product_by_id(
            db=db,
            product_id=product_id,
            include_inactive=True,
        )

        if product is None:
            return False

        db.delete(product)
        db.commit()

        return True