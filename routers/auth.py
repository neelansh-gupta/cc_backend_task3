from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import SimpleLoginRequest, UserSignupRequest, Token
from auth import authenticate_user, create_access_token, get_password_hash
from datetime import timedelta

router = APIRouter()

@router.post("/user/signup", response_model=Token)
def signup_user(signup_request: UserSignupRequest, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        (User.username == signup_request.username) | 
        (User.email == signup_request.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    hashed_password = get_password_hash(signup_request.password)
    user = User(
        username=signup_request.username,
        email=signup_request.email,
        name=signup_request.name,
        hashed_password=hashed_password,
        role="user"
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/user/login", response_model=Token)
def login_user(login_request: SimpleLoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, login_request.username, login_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/admin/login", response_model=Token)
def login_admin(login_request: SimpleLoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, login_request.username, login_request.password)
    if not user or user.role != "shopkeeper":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials"
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/create-admin")
def create_admin_user(db: Session = Depends(get_db)):
    existing_admin = db.query(User).filter(User.username == "admin").first()
    if existing_admin:
        return {"message": "Admin user already exists"}
    
    hashed_password = get_password_hash("admin123")
    admin_user = User(
        username="admin",
        email="admin@shop.com",
        name="Shop Admin",
        hashed_password=hashed_password,
        role="shopkeeper"
    )
    
    db.add(admin_user)
    db.commit()
    
    return {"message": "Admin user created successfully", "username": "admin", "password": "admin123"}