from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Order, OrderItem, Item, User
from schemas import OrderCreate, Order as OrderSchema
from auth import get_current_user
from typing import List

router = APIRouter()

@router.get("/past", response_model=List[OrderSchema])
def get_past_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).offset(skip).limit(limit).all()
    return orders

@router.post("/new", response_model=OrderSchema)
def create_order(
    order_data: OrderCreate,
    item_id: int,
    quantity: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    if item.quantity < quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    total_amount = item.price * quantity
    
    db_order = Order(
        user_id=current_user.id,
        total_amount=total_amount,
        shipping_address=order_data.shipping_address,
        phone_number=order_data.phone_number,
        special_instructions=order_data.special_instructions,
        status="pending"
    )
    db.add(db_order)
    db.flush()
    
    order_item = OrderItem(
        order_id=db_order.id,
        item_id=item_id,
        quantity=quantity,
        price_at_time=item.price
    )
    db.add(order_item)
    
    item.quantity -= quantity
    
    db.commit()
    db.refresh(db_order)
    return db_order

@router.get("/{order_id}", response_model=OrderSchema)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order
