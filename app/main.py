from fastapi import FastAPI, HTTPException

from app.models.order import OrderCreate, Order
from app.storage.orders import OrderStorage

app = FastAPI(title="Orders API", version="0.1.0")
storage = OrderStorage()

@app.get("/health")
def health():
    return {"status": "OK"}

@app.post("/orders", response_model=Order)
def create_order(order: OrderCreate):
    return storage.create(order)

@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    order = storage.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/orders", response_model=list[Order])
def list_orders():
    return storage.list()