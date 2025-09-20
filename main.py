from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, inventory, shop, orders, cart

Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-Commerce Shop API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(inventory.router, prefix="/inventory", tags=["Inventory Management"])
app.include_router(shop.router, prefix="/shop", tags=["Shop Catalogue"])
app.include_router(orders.router, prefix="/orders", tags=["Order Management"])
app.include_router(cart.router, prefix="/cart", tags=["Cart Management"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the E-Commerce Shop API"}
