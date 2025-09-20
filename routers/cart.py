from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import CartItem, Item, User
from schemas import CartItemCreate, CartInfo, OrderCreate, Order as OrderSchema
from auth import get_current_user

router = APIRouter()

@router.post("/add")
def add_to_cart(
    cart_item: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(Item).filter(Item.id == cart_item.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    if item.quantity < cart_item.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    existing_cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.item_id == cart_item.item_id
    ).first()
    
    if existing_cart_item:
        existing_cart_item.quantity += cart_item.quantity
        if existing_cart_item.quantity > item.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
    else:
        db_cart_item = CartItem(
            user_id=current_user.id,
            item_id=cart_item.item_id,
            quantity=cart_item.quantity
        )
        db.add(db_cart_item)
    
    db.commit()
    return {"message": "Item added to cart successfully"}

@router.get("/info", response_model=CartInfo)
def get_cart_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    
    total_price = sum(cart_item.item.price * cart_item.quantity for cart_item in cart_items)
    
    return CartInfo(items=cart_items, total_price=total_price)

@router.delete("/remove/{item_id}")
def remove_from_cart(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.item_id == item_id
    ).first()
    
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item not found in cart")
    
    db.delete(cart_item)
    db.commit()
    return {"message": "Item removed from cart successfully"}

@router.post("/checkout", response_model=OrderSchema)
def checkout_cart(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    total_amount = 0
    for cart_item in cart_items:
        if cart_item.item.quantity < cart_item.quantity:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient stock for item: {cart_item.item.name}"
            )
        total_amount += cart_item.item.price * cart_item.quantity
    
    from models import Order, OrderItem
    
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
    
    for cart_item in cart_items:
        order_item = OrderItem(
            order_id=db_order.id,
            item_id=cart_item.item_id,
            quantity=cart_item.quantity,
            price_at_time=cart_item.item.price
        )
        db.add(order_item)
        
        cart_item.item.quantity -= cart_item.quantity
        db.delete(cart_item)
    
    db.commit()
    db.refresh(db_order)
    return db_order
