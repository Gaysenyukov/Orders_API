from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class OrderCreate(BaseModel):
    article: str = Field(..., examples=["DT-1576"])
    brand: str = Field(..., examples=["Grass"])
    quantity: int = Field(..., gt=0, examples=[2])


class OrderOut(OrderCreate):
    id: int
    status: str = Field(default="created", examples=["created"])
    created_at: Optional[datetime] = None
