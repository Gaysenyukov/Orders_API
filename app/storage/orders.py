from typing import Dict
from app.models.order import Order, OrderCreate

class OrderStorage:
    def __init__(self):
        self._orders: Dict[int, Order] = {} #
        self._next_id: int = 1

    def create(self, order_data: OrderCreate) -> Order:
        order = Order(
            id=self._next_id,
            article=order_data.article,
            quantity=order_data.quantity,
            status="created"
        )
        self._orders[self._next_id] = order
        self._next_id += 1

        return order

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def list(self) -> list[Order]:
        return list(self._orders.values())