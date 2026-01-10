from typing import List

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db import get_session
from app.models.order import OrderORM
from app.schemas.order import OrderCreate, OrderOut


app = FastAPI(title="Orders API", version="0.1.0")


@app.get("/health")
async def health():
    return {"status": "OK"}


@app.post("/orders", response_model=OrderOut)
async def create_order(
    order: OrderCreate,
    session: AsyncSession = Depends(get_session),
):
    obj = OrderORM(
        article=order.article,
        brand=order.brand,
        quantity=order.quantity,
        status="created",
    )
    session.add(obj)
    await session.commit()
    await session.refresh(obj)

    return OrderOut(
        id=obj.id,
        article=obj.article,
        brand=obj.brand,
        quantity=obj.quantity,
        status=obj.status,
    )


@app.get("/orders/{order_id}", response_model=OrderOut)
async def get_order(
    order_id: int,
    session: AsyncSession = Depends(get_session),
):
    obj = await session.get(OrderORM, order_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Order not found")

    return OrderOut(
        id=obj.id,
        article=obj.article,
        brand=obj.brand,
        quantity=obj.quantity,
        status=obj.status,
    )


@app.get("/orders", response_model=List[OrderOut])
async def list_orders(
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(OrderORM))
    orders = result.scalars().all()

    return [
        OrderOut(
            id=o.id,
            article=o.article,
            brand=o.brand,
            quantity=o.quantity,
            status=o.status,
        )
        for o in orders
    ]
