from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Date, Time, Text
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    role = Column(String, default="consumer")  # consumer | producer | admin

class Producer(Base):
    __tablename__ = "producers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    city = Column(String, index=True, nullable=False)
    department = Column(String, index=True, nullable=False)  # e.g., "Gard"
    phone = Column(String, default="")
    email = Column(String, default="")
    products = relationship("Product", back_populates="producer")

class PickupPoint(Base):
    __tablename__ = "pickup_points"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    city = Column(String, index=True, nullable=False)
    department = Column(String, index=True, nullable=False)
    weekday = Column(Integer, nullable=False)  # 0=Monday
    start_time = Column(String, nullable=False)  # '17:00'
    end_time = Column(String, nullable=False)    # '19:00'
    details = Column(Text, default="")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    producer_id = Column(Integer, ForeignKey("producers.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    category = Column(String, index=True, default="Autres")
    unit = Column(String, default="kg")  # kg, pièce, botte, litre
    price = Column(Float, nullable=False)  # price per unit
    stock = Column(Integer, default=0)
    is_available = Column(Boolean, default=True)
    city = Column(String, index=True, nullable=False)
    department = Column(String, index=True, nullable=False)

    producer = relationship("Producer", back_populates="products")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    customer_email = Column(String, nullable=False)
    pickup_point_id = Column(Integer, ForeignKey("pickup_points.id"), nullable=False)
    pickup_date = Column(String, nullable=False)  # ISO date 'YYYY-MM-DD'
    status = Column(String, default="pending")  # pending | confirmed | cancelled
    total = Column(Float, default=0.0)

class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    line_total = Column(Float, nullable=False)
