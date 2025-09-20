from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Item
from datetime import datetime

Base.metadata.create_all(bind=engine)

def seed_database():
    db = SessionLocal()
    
    sample_items = [
        {
            "name": "Wireless Bluetooth Headphones",
            "description": "Premium noise-cancelling wireless headphones with 30-hour battery life",
            "category": "Electronics",
            "price": 199.99,
            "quantity": 25,
            "image_url": "https://example.com/headphones.jpg"
        },
        {
            "name": "Organic Cotton T-Shirt",
            "description": "Comfortable 100% organic cotton t-shirt in various colors",
            "category": "Clothing",
            "price": 29.99,
            "quantity": 100,
            "image_url": "https://example.com/tshirt.jpg"
        },
        {
            "name": "Smartphone Case",
            "description": "Durable protective case for latest smartphone models",
            "category": "Accessories",
            "price": 24.99,
            "quantity": 75,
            "image_url": "https://example.com/case.jpg"
        },
        {
            "name": "Coffee Mug",
            "description": "Ceramic coffee mug with ergonomic handle, 12oz capacity",
            "category": "Home & Kitchen",
            "price": 14.99,
            "quantity": 50,
            "image_url": "https://example.com/mug.jpg"
        },
        {
            "name": "Fitness Tracker",
            "description": "Advanced fitness tracker with heart rate monitor and GPS",
            "category": "Electronics",
            "price": 149.99,
            "quantity": 30,
            "image_url": "https://example.com/tracker.jpg"
        },
        {
            "name": "Notebook Set",
            "description": "Set of 3 premium notebooks with dotted pages",
            "category": "Stationery",
            "price": 19.99,
            "quantity": 40,
            "image_url": "https://example.com/notebook.jpg"
        },
        {
            "name": "Wireless Mouse",
            "description": "Ergonomic wireless mouse with precision tracking",
            "category": "Electronics",
            "price": 39.99,
            "quantity": 60,
            "image_url": "https://example.com/mouse.jpg"
        },
        {
            "name": "Water Bottle",
            "description": "Stainless steel insulated water bottle, 24oz",
            "category": "Sports & Outdoors",
            "price": 22.99,
            "quantity": 80,
            "image_url": "https://example.com/bottle.jpg"
        }
    ]
    
    for item_data in sample_items:
        existing_item = db.query(Item).filter(Item.name == item_data["name"]).first()
        if not existing_item:
            item = Item(**item_data)
            db.add(item)
    
    db.commit()
    db.close()
    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()
