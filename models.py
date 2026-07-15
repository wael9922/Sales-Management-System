
from sqlalchemy import(
 create_engine,
 Integer,
 String,
 Float,
DateTime,
 ForeignKey,
CheckConstraint

)
from sqlalchemy.orm import (
    DeclarativeBase,
    mapped_column,
    relationship,
)
from datetime import datetime



class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"
    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String, nullable=False, unique=True)

    # Cascade Rule: deleting a category is allowed, and it's product will remain in the DB
    # product.category_id will become null after deleting its category
    products = relationship("Product", back_populates="category", cascade="save-update, merge")

    def __repr__(self):
        return f"{self.id}_{self.name}"


class Product(Base):
    __tablename__ = "products"

    id = mapped_column(Integer, primary_key=True)
    name = mapped_column(String(50), nullable=False)
    price = mapped_column(Float, CheckConstraint("price>0"), nullable=False,)
    stock_quantity = mapped_column(Integer, CheckConstraint("stock_quantity>0"), nullable=False)

    category_id = mapped_column(Integer, ForeignKey("categories.id", ondelete="SET NULL"))

    category = relationship("Category", back_populates="products")
    # Cascade Rule: deleting a product is allowed, and it's items will remain in the DB
    # item.product_id will become null after deleting its product
    sale_items = relationship("SaleItem", back_populates="product", cascade="save-update, merge")

    def __repr__(self):
        return f"{self.id}_{self.name}"


class Sale(Base):
    __tablename__ = "sales"

    id = mapped_column(Integer, primary_key=True)
    customer_name = mapped_column(String(30))
    created_at = mapped_column(DateTime, default=datetime.now)
    total = mapped_column(Float, CheckConstraint("total>=0") )
    # Cascade Rule: Deleting a sale will result in deleting all sale items related to the sale from DB
    # deleting an item from an order is allowed and will delete it from the DB
    sale_items = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")

    def __repr__(self):
        return f"{self.id}_{self.created_at}"


class SaleItem(Base):
    __tablename__ = "sale_items"

    id = mapped_column(Integer, primary_key=True)
    quantity = mapped_column(Integer, CheckConstraint("quantity>0"), nullable=False)
    unit_price = mapped_column(Float, CheckConstraint("unit_price>0"), nullable=False)

    sale_id = mapped_column(Integer, ForeignKey("sales.id"), nullable=False)
    product_id = mapped_column(Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True)

    sale = relationship("Sale", back_populates="sale_items")
    product = relationship("Product", back_populates="sale_items")

    def __repr__(self):
        return f"{self.id}_item"

