from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
products = [
    {"id": "1", "name": "Product A", "description": "Description of Product A", "price": 29.99, "stock": 100, "category": "Electronics", "imageUrl": "http://example.com/product-a.jpg"},
    {"id": "2", "name": "Product B", "description": "Description of Product B", "price": 49.99, "stock": 50, "category": "Electronics", "imageUrl": "http://example.com/product-b.jpg"},
    {"id": "3", "name": "Product C", "description": "Description of Product C", "price": 19.99, "stock": 200, "category": "Home", "imageUrl": "http://example.com/product-c.jpg"},
    {"id": "4", "name": "Product D", "description": "Description of Product D", "price": 99.99, "stock": 10, "category": "Sports", "imageUrl": "http://example.com/product-d.jpg"},
    {"id": "5", "name": "Product E", "description": "Description of Product E", "price": 39.99, "stock": 75, "category": "Books", "imageUrl": "http://example.com/product-e.jpg"},
]

orders = []

class Product(BaseModel):
    id: str
    name: str
    description: str
    price: float
    stock: int
    category: str
    imageUrl: str

class OrderItem(BaseModel):
    productId: str
    quantity: int

class Order(BaseModel):
    id: str
    customerId: str
    products: List[OrderItem]
    totalAmount: float
    status: str
    createdAt: str
    updatedAt: str

@app.get("/api/products", response_model=List[Product])
def get_products():
    return products

@app.get("/api/products/{id}", response_model=Product)
def get_product(id: str):
    product = next((p for p in products if p["id"] == id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/api/orders", response_model=Order)
def create_order(order: Order):
    order.id = f"order-{uuid4()}"
    order.totalAmount = sum(item.quantity * next((p["price"] for p in products if p["id"] == item.productId), 0) for item in order.products)
    order.status = "pending"
    order.createdAt = datetime.utcnow().isoformat() + "Z"
    order.updatedAt = order.createdAt
    orders.append(order.dict())
    return order

@app.get("/api/orders/{id}", response_model=Order)
def get_order(id: str):
    order = next((o for o in orders if o["id"] == id), None)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order