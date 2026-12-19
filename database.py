import os
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from models import Base, Category, Coupon, Customer, Product, Store

DATABASE_URL = os.getenv(
    "FASHION_DATABASE_URL",
    f"sqlite:///{(Path(__file__).parent / 'fashion_demo.db').as_posix()}",
)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


STORE_SEED = [
    ("Thread & Form", "Jubilee Hills, Hyderabad", 17.4310, 78.4070),
    ("The Style Edit", "Banjara Hills, Hyderabad", 17.4120, 78.4480),
    ("Sole Society", "Madhapur, Hyderabad", 17.4480, 78.3910),
    ("Little Loom", "Gachibowli, Hyderabad", 17.4400, 78.3480),
]

PRODUCT_SEED = [
    ("TF-101", "Relaxed Oxford Shirt", "Northline", "A crisp cotton staple with an easy, modern fit.", "Men", "Thread & Form", 2499, 1799, 28, 4.8, "S,M,L,XL", "White,Blue", "photo-1596755094514-f87e34085b2c", 14, 96),
    ("TF-102", "Everyday Linen Tee", "Common Ground", "Soft heavyweight cotton for everyday layering.", "Men", "Thread & Form", 1199, 799, 33, 4.6, "S,M,L,XL", "Black,Olive,White", "photo-1521572163474-6864f9cf17ab", 20, 84),
    ("SE-201", "Straight-Leg Denim", "Blue Hour", "Vintage-wash denim with a comfortable straight leg.", "Men", "The Style Edit", 3299, 2499, 24, 4.7, "28,30,32,34", "Indigo", "photo-1542272604-787c3835535d", 9, 90),
    ("SE-202", "Sculpted Midi Dress", "Sunday Muse", "A fluid midi dress made for plans after work.", "Women", "The Style Edit", 3899, 2799, 28, 4.9, "XS,S,M,L", "Black,Plum", "photo-1539008835657-9e8e9680c956", 7, 99),
    ("TF-103", "Ribbed Knit Co-ord", "Sunday Muse", "A polished, soft-touch set with a relaxed drape.", "Women", "Thread & Form", 4299, 3299, 23, 4.7, "XS,S,M,L", "Sage,Cream", "photo-1551163943-3f6a855d1153", 8, 76),
    ("LL-301", "Printed Cotton Kurta", "Aangan", "Breathable cotton with a contemporary block print.", "Ethnic Wear", "Little Loom", 2199, 1599, 27, 4.8, "S,M,L,XL", "Rust,Indigo", "photo-1583391733956-6c78276477e3", 12, 88),
    ("LL-302", "Festive Anarkali Set", "Aangan", "An occasion-ready silhouette with delicate detailing.", "Ethnic Wear", "Little Loom", 5999, 4499, 25, 4.9, "S,M,L,XL", "Wine,Emerald", "photo-1610030469983-98e550d6193c", 5, 82),
    ("SS-401", "Cloudstep Trainers", "Pace Studio", "Lightweight everyday trainers with cushioned support.", "Footwear", "Sole Society", 4999, 3699, 26, 4.8, "6,7,8,9,10", "White,Stone", "photo-1542291026-7eec264c27ff", 11, 97),
    ("SS-402", "Minimal Leather Slides", "Forma", "Clean-lined slides for effortless warm-weather styling.", "Footwear", "Sole Society", 2799, 1999, 29, 4.5, "6,7,8,9,10", "Tan,Black", "photo-1543163521-1bf539c55dd2", 16, 68),
    ("LL-303", "Kids Weekend Set", "Little Day", "A soft cotton top and shorts made for little explorers.", "Kids", "Little Loom", 1799, 1299, 28, 4.7, "2-3Y,4-5Y,6-7Y", "Coral,Blue", "photo-1519238263530-99bdd11df2ea", 13, 70),
    ("TF-104", "Everyday Canvas Tote", "Common Ground", "Roomy, durable canvas tote with an inside pocket.", "Accessories", "Thread & Form", 1499, 999, 33, 4.6, "One size", "Natural,Black", "photo-1548036328-c9fa89d128fa", 18, 75),
    ("SE-203", "Active Zip Jacket", "Pace Studio", "A lightweight layer with a breathable, flexible feel.", "Sportswear", "The Style Edit", 3499, 2599, 26, 4.6, "S,M,L,XL", "Black,Slate", "photo-1551488831-00ddcb6c6bd3", 6, 73),
]


def init_db() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for name, address, latitude, longitude in STORE_SEED:
            if db.scalar(select(Store).where(Store.name == name)) is None:
                db.add(Store(name=name, address=address, latitude=latitude, longitude=longitude))
        for name in (
            "Men", "Women", "Kids", "Footwear", "Accessories", "Ethnic Wear", "Sportswear"
        ):
            if db.scalar(select(Category).where(Category.name == name)) is None:
                db.add(Category(name=name))
        if db.scalar(select(Customer).where(Customer.demo_key == "primary")) is None:
            db.add(Customer(demo_key="primary", email="guest@fashion-demo.local", name="Fashion Guest"))
        if db.scalar(select(Coupon).where(Coupon.code == "STYLE10")) is None:
            db.add(Coupon(code="STYLE10", discount_percent=10, minimum_amount=1500))
        db.flush()
        for row in PRODUCT_SEED:
            sku, name, brand, description, category, store, original, price, discount, rating, sizes, colors, image, stock, popularity = row
            if db.scalar(select(Product).where(Product.sku == sku)) is None:
                db.add(
                    Product(
                        sku=sku,
                        name=name,
                        brand=brand,
                        description=description,
                        category_id=db.scalar(select(Category.id).where(Category.name == category)),
                        store_id=db.scalar(select(Store.id).where(Store.name == store)),
                        original_price=original,
                        price=price,
                        discount_percent=discount,
                        rating=rating,
                        sizes=sizes,
                        colors=colors,
                        image_url=f"https://images.unsplash.com/{image}?auto=format&fit=crop&w=800&q=85",
                        stock=stock,
                        popularity=popularity,
                    )
                )
        db.commit()
