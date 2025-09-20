from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Item
from schemas import ItemPublic
from typing import List, Optional

router = APIRouter()

@router.get("/list", response_model=List[ItemPublic])
def list_shop_items(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Item).filter(Item.quantity > 0)
    
    if category:
        query = query.filter(Item.category.ilike(f"%{category}%"))
    
    if min_price:
        query = query.filter(Item.price >= min_price)
    
    if max_price:
        query = query.filter(Item.price <= max_price)
    
    if search:
        search_terms = search.split()
        for term in search_terms:
            search_filter = f"%{term}%"
            query = query.filter(
                (Item.name.ilike(search_filter)) | 
                (Item.description.ilike(search_filter)) |
                (Item.category.ilike(search_filter))
            )
    
    items = query.offset(skip).limit(limit).all()
    return items

@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(Item.category).distinct().all()
    return {"categories": [cat[0] for cat in categories if cat[0]]}

@router.get("/item/{item_id}", response_model=ItemPublic)
def get_item_details(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id, Item.quantity > 0).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found or out of stock")
    return item
