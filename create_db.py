from database import engine, Base
from models import User, Item, Order, OrderItem, CartItem
from sqlalchemy.orm import Session
from database import SessionLocal
from auth import get_password_hash

print("Creating database tables...")
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

print("Creating admin user...")
admin_user = User(
    username="admin",
    email="admin@shop.com", 
    name="Shop Admin",
    hashed_password=get_password_hash("admin123"),
    role="shopkeeper"
)
db.add(admin_user)

print("Creating sample items...")
sample_items = [
    Item(name="Laptop", description="Gaming laptop", category="Electronics", price=999.99, quantity=10),
    Item(name="T-Shirt", description="Cotton t-shirt", category="Clothing", price=19.99, quantity=50),
    Item(name="Coffee Mug", description="Ceramic mug", category="Home", price=9.99, quantity=25),
    Item(name="Phone Case", description="Protective case", category="Accessories", price=14.99, quantity=30)
]

for item in sample_items:
    db.add(item)

db.commit()
db.close()

print("✅ Database created successfully!")
print("Admin credentials: username=admin, password=admin123")
