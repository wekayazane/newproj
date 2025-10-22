from pydantic import BaseModel
from typing import Optional


class UserCreate(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        orm_mode = True


class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    quantity: int


class ItemCreate(ItemBase):
    pass


class ItemOut(ItemBase):
    id: int
    owner_id: Optional[int]

    class Config:
        orm_mode = True


class OrderCreate(BaseModel):
    item_id: int
    quantity: int


class OrderOut(BaseModel):
    id: int
    user_id: int
    item_id: int
    quantity: int
    total_price: float

    class Config:
        orm_mode = True
