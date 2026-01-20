from app.db import engine
from app.db import get_session
from app.db import SessionLocal
from app.models.base import Base
from app.models.order import OrderORM
from app.models.order_log import OrderLogORM
from app.schemas.order import OrderCreate, OrderOut
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends
import httpx
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

BOT_URL = os.getenv("BOT_URL", "http://localhost:8001/orders")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Действия при старте
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Действия при выключении (если нужны)

app = FastAPI(title="Orders API", lifespan=lifespan)


async def log_order_error(order_id: int, message: str) -> None:
    async with SessionLocal() as session:
        session.add(OrderLogORM(order_id=order_id, message=message))
        await session.commit()


async def notify_bot(order: OrderORM) -> None:
    payload = {
        "order_id": order.id,
        "article": order.article,
        "brand": order.brand,
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(BOT_URL, json=payload)
        if response.is_error:
            await log_order_error(
                order.id,
                f"Bot request failed: {response.status_code} {response.text}",
            )
    except httpx.HTTPError as exc:
        await log_order_error(order.id, f"Bot request error: {exc}")


@app.get("/health")
async def health():
    return {"status": "OK"}


@app.post("/orders", response_model=OrderOut)
async def create_order(order: OrderCreate, session: AsyncSession = Depends(get_session)):
    obj = OrderORM(**order.model_dump(), status="created")
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    asyncio.create_task(notify_bot(obj))
    return obj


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
        created_at=obj.created_at or datetime.utcnow(),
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
            created_at=o.created_at or datetime.utcnow(),
        )
        for o in orders
    ]
