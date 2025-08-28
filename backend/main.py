from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .database import Base, engine, get_db
from . import models

# --- App setup ---
app = FastAPI(title="OcciAMAP", version="0.1.0", description="AMAP-style local sales for Occitanie (France)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables if not exist
Base.metadata.create_all(bind=engine)

# Mount frontend (static)
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

# --- Helpers ---
OCCITANIE_DEPARTMENTS = [
    {"code":"09","name":"Ariège"},
    {"code":"11","name":"Aude"},
    {"code":"12","name":"Aveyron"},
    {"code":"30","name":"Gard"},
    {"code":"31","name":"Haute-Garonne"},
    {"code":"32","name":"Gers"},
    {"code":"34","name":"Hérault"},
    {"code":"46","name":"Lot"},
    {"code":"48","name":"Lozère"},
    {"code":"65","name":"Hautes-Pyrénées"},
    {"code":"66","name":"Pyrénées-Orientales"},
    {"code":"81","name":"Tarn"},
    {"code":"82","name":"Tarn-et-Garonne"},
]

# --- Schemas ---
class ProductOut(BaseModel):
    id: int
    name: str
    description: str = ""
    category: str
    unit: str
    price: float
    stock: int
    is_available: bool
    city: str
    department: str
    producer_id: int
    producer_name: str
    class Config:
        from_attributes = True

class ProducerOut(BaseModel):
    id: int
    name: str
    description: str = ""
    city: str
    department: str
    phone: str = ""
    email: str = ""
    class Config:
        from_attributes = True

class PickupPointOut(BaseModel):
    id: int
    name: str
    address: str
    city: str
    department: str
    weekday: int
    start_time: str
    end_time: str
    details: str = ""
    class Config:
        from_attributes = True

class OrderItemIn(BaseModel):
    product_id: int
    quantity: float = Field(gt=0)

class OrderCreate(BaseModel):
    customer_name: str
    customer_email: str
    pickup_point_id: int
    pickup_date: str  # 'YYYY-MM-DD'
    items: List[OrderItemIn]

class OrderOut(BaseModel):
    id: int
    customer_name: str
    customer_email: str
    pickup_point_id: int
    pickup_date: str
    status: str
    total: float
    items: List[dict]

# --- API Endpoints ---
@app.get("/api/departments")
def list_departments():
    return OCCITANIE_DEPARTMENTS

@app.get("/api/products", response_model=List[ProductOut])
def list_products(department: Optional[str] = None, city: Optional[str] = None, q: Optional[str] = None, db: Session = Depends(get_db)):
    stmt = select(models.Product, models.Producer.name).join(models.Producer, models.Product.producer_id == models.Producer.id)
    if department:
        stmt = stmt.where(models.Product.department.ilike(f"%{department}%"))
    if city:
        stmt = stmt.where(models.Product.city.ilike(f"%{city}%"))
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            (models.Product.name.ilike(like)) | 
            (models.Product.description.ilike(like)) | 
            (models.Product.category.ilike(like))
        )
    results = db.execute(stmt).all()
    out = []
    for prod, producer_name in results:
        d = ProductOut(
            id=prod.id, name=prod.name, description=prod.description, category=prod.category,
            unit=prod.unit, price=prod.price, stock=prod.stock, is_available=prod.is_available,
            city=prod.city, department=prod.department, producer_id=prod.producer_id, producer_name=producer_name
        )
        out.append(d)
    return out

@app.get("/api/producers", response_model=List[ProducerOut])
def list_producers(department: Optional[str] = None, city: Optional[str] = None, q: Optional[str] = None, db: Session = Depends(get_db)):
    stmt = select(models.Producer)
    if department:
        stmt = stmt.where(models.Producer.department.ilike(f"%{department}%"))
    if city:
        stmt = stmt.where(models.Producer.city.ilike(f"%{city}%"))
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            (models.Producer.name.ilike(like)) | 
            (models.Producer.description.ilike(like))
        )
    return db.scalars(stmt).all()

@app.get("/api/pickup-points", response_model=List[PickupPointOut])
def list_pickups(department: Optional[str] = None, city: Optional[str] = None, db: Session = Depends(get_db)):
    stmt = select(models.PickupPoint)
    if department:
        stmt = stmt.where(models.PickupPoint.department.ilike(f"%{department}%"))
    if city:
        stmt = stmt.where(models.PickupPoint.city.ilike(f"%{city}%"))
    return db.scalars(stmt).all()

@app.post("/api/orders", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    # Validate pickup point
    pickup = db.get(models.PickupPoint, payload.pickup_point_id)
    if not pickup:
        raise HTTPException(status_code=404, detail="Point de retrait introuvable")
    if not payload.items:
        raise HTTPException(status_code=400, detail="Aucun article")

    # Build order
    order = models.Order(
        customer_name=payload.customer_name.strip(),
        customer_email=payload.customer_email.strip(),
        pickup_point_id=payload.pickup_point_id,
        pickup_date=payload.pickup_date,
        status="pending",
        total=0.0,
    )
    db.add(order)
    db.flush()  # to get order.id

    total = 0.0
    items_out = []
    for it in payload.items:
        prod = db.get(models.Product, it.product_id)
        if not prod or not prod.is_available:
            raise HTTPException(status_code=400, detail=f"Produit {it.product_id} indisponible")
        if prod.stock is not None and prod.stock < it.quantity:
            raise HTTPException(status_code=400, detail=f"Stock insuffisant pour {prod.name}")
        line_total = round(float(prod.price) * float(it.quantity), 2)
        total += line_total
        # decrement stock (simple optimistic)
        if prod.stock is not None:
            prod.stock -= it.quantity
        oi = models.OrderItem(
            order_id=order.id,
            product_id=prod.id,
            product_name=prod.name,
            quantity=float(it.quantity),
            unit_price=float(prod.price),
            line_total=line_total,
        )
        db.add(oi)
        items_out.append({
            "product_id": prod.id,
            "product_name": prod.name,
            "quantity": float(it.quantity),
            "unit_price": float(prod.price),
            "line_total": line_total
        })

    order.total = round(total, 2)
    db.commit()
    return OrderOut(
        id=order.id,
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        pickup_point_id=order.pickup_point_id,
        pickup_date=order.pickup_date,
        status=order.status,
        total=order.total,
        items=items_out
    )

@app.get("/api/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(models.Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    # gather items
    from sqlalchemy import select
    items = db.execute(select(models.OrderItem).where(models.OrderItem.order_id == order_id)).scalars().all()
    return OrderOut(
        id=order.id,
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        pickup_point_id=order.pickup_point_id,
        pickup_date=order.pickup_date,
        status=order.status,
        total=order.total,
        items=[{
            "product_id": it.product_id,
            "product_name": it.product_name,
            "quantity": it.quantity,
            "unit_price": it.unit_price,
            "line_total": it.line_total,
        } for it in items]
    )
