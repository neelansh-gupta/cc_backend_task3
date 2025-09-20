from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import Item, Order, OrderItem, User
from schemas import ItemCreate, ItemUpdate, ItemRestock, Item as ItemSchema, OrderWithUser
from auth import get_current_shopkeeper
from typing import List, Optional
from datetime import datetime

router = APIRouter()

@router.get("/list", response_model=List[ItemSchema])
def list_items(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    items = db.query(Item).offset(skip).limit(limit).all()
    return items

@router.post("/new", response_model=ItemSchema)
def create_item(
    item: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    db_item = Item(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/update/{item_id}", response_model=ItemSchema)
def update_item(
    item_id: int,
    item_update: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

@router.patch("/restock/{item_id}", response_model=ItemSchema)
def restock_item(
    item_id: int,
    restock_data: ItemRestock,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db_item.quantity += restock_data.quantity
    db_item.restocked_at = datetime.utcnow()
    db.commit()
    db.refresh(db_item)
    return db_item

@router.get("/orders", response_model=List[OrderWithUser])
def view_orders(
    skip: int = 0,
    limit: int = 100,
    item_id: Optional[int] = Query(None),
    min_total: Optional[float] = Query(None),
    max_total: Optional[float] = Query(None),
    user_email: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    query = db.query(Order)
    
    if item_id:
        query = query.join(OrderItem).filter(OrderItem.item_id == item_id)
    
    if min_total:
        query = query.filter(Order.total_amount >= min_total)
    
    if max_total:
        query = query.filter(Order.total_amount <= max_total)
    
    if user_email:
        query = query.join(User).filter(User.email.contains(user_email))
    
    orders = query.offset(skip).limit(limit).all()
    return orders

@router.get("/revenue")
def get_revenue(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    total_revenue = db.query(func.sum(Order.total_amount)).filter(Order.status == "completed").scalar() or 0
    order_count = db.query(func.count(Order.id)).filter(Order.status == "completed").scalar() or 0
    
    return {
        "total_revenue": total_revenue,
        "completed_orders": order_count
    }

@router.get("/alerts")
def get_stock_alerts(
    threshold: int = Query(5, description="Stock threshold for alerts"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_shopkeeper)
):
    low_stock_items = db.query(Item).filter(Item.quantity <= threshold).all()
    
    alerts = []
    for item in low_stock_items:
        alert_level = "critical" if item.quantity == 0 else "warning"
        alerts.append({
            "item_id": item.id,
            "item_name": item.name,
            "current_quantity": item.quantity,
            "alert_level": alert_level,
            "message": f"{'Out of stock' if item.quantity == 0 else f'Low stock: only {item.quantity} left'}"
        })
    
    return {"alerts": alerts}
