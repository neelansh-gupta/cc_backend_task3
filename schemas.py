from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    email: str
    name: str

class UserCreate(UserBase):
    google_id: str

class User(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ItemBase(BaseModel):
    name: str
    description: str
    category: str
    price: float
    quantity: int
    image_url: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    image_url: Optional[str] = None

class ItemRestock(BaseModel):
    quantity: int

class Item(ItemBase):
    id: int
    created_at: datetime
    restocked_at: datetime
    
    class Config:
        from_attributes = True

class ItemPublic(BaseModel):
    id: int
    name: str
    description: str
    category: str
    price: float
    image_url: Optional[str] = None
    
    class Config:
        from_attributes = True

class CartItemBase(BaseModel):
    item_id: int
    quantity: int

class CartItemCreate(CartItemBase):
    pass

class CartItem(CartItemBase):
    id: int
    added_at: datetime
    item: ItemPublic
    
    class Config:
        from_attributes = True

class CartInfo(BaseModel):
    items: List[CartItem]
    total_price: float

class OrderItemBase(BaseModel):
    item_id: int
    quantity: int

class OrderItem(OrderItemBase):
    id: int
    price_at_time: float
    item: ItemPublic
    
    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    shipping_address: str
    phone_number: str
    special_instructions: Optional[str] = None

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    id: int
    total_amount: float
    status: str
    created_at: datetime
    order_items: List[OrderItem]
    
    class Config:
        from_attributes = True

class OrderWithUser(Order):
    user: User
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class SimpleLoginRequest(BaseModel):
    username: str
    password: str

class UserSignupRequest(BaseModel):
    username: str
    password: str
    email: str
    name: str
