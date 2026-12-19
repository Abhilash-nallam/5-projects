import secrets
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from models import (
    Address,
    CartItem,
    Coupon,
    Customer,
    Order,
    OrderItem,
    Payment,
    Product,
    Wishlist,
)

DELIVERY_FEE = 49
FREE_DELIVERY_THRESHOLD = 1499
ORDER_STATUSES = [
    "Order Placed",
    "Payment Confirmed",
    "Store Preparing Order",
    "Order Picked Up",
    "Out for Delivery",
    "Delivered",
]


def get_customer(db: Session) -> Customer:
    customer = db.scalar(select(Customer).where(Customer.demo_key == "primary"))
    if customer is None:
        raise RuntimeError("Demo customer is missing; initialize the database first.")
    return customer


def cart_rows(db: Session, customer_id: int) -> list[CartItem]:
    return list(
        db.scalars(
            select(CartItem)
            .options(joinedload(CartItem.product).joinedload(Product.store))
            .where(CartItem.customer_id == customer_id)
            .order_by(CartItem.id)
        ).unique()
    )


def add_to_cart(db: Session, customer_id: int, product_id: int, size: str, quantity: int = 1) -> None:
    product = db.get(Product, product_id)
    if product is None or quantity < 1:
        raise ValueError("Choose an available product and a valid quantity.")
    if product.stock < quantity:
        raise ValueError("There is not enough stock available for that quantity.")
    item = db.scalar(
        select(CartItem).where(
            CartItem.customer_id == customer_id,
            CartItem.product_id == product_id,
            CartItem.size == size,
        )
    )
    if item:
        if item.quantity + quantity > product.stock:
            raise ValueError(f"Only {product.stock} units are currently available.")
        item.quantity += quantity
    else:
        db.add(CartItem(customer_id=customer_id, product_id=product_id, size=size, quantity=quantity))
    db.commit()


def change_cart_item(db: Session, item_id: int, quantity: int) -> None:
    item = db.get(CartItem, item_id)
    if item is None:
        return
    if quantity <= 0:
        db.delete(item)
    elif quantity <= item.product.stock:
        item.quantity = quantity
    else:
        raise ValueError(f"Only {item.product.stock} units are currently available.")
    db.commit()


def change_cart_size(db: Session, item_id: int, size: str) -> None:
    item = db.get(CartItem, item_id)
    if item is None:
        return
    valid_sizes = {value.strip() for value in item.product.sizes.split(",")}
    if size not in valid_sizes:
        raise ValueError("Choose a size available for this product.")
    existing = db.scalar(
        select(CartItem).where(
            CartItem.customer_id == item.customer_id,
            CartItem.product_id == item.product_id,
            CartItem.size == size,
            CartItem.id != item.id,
        )
    )
    if existing:
        if existing.quantity + item.quantity > item.product.stock:
            raise ValueError(f"Only {item.product.stock} units are currently available.")
        existing.quantity += item.quantity
        db.delete(item)
    else:
        item.size = size
    db.commit()


def remove_cart_item(db: Session, item_id: int) -> None:
    item = db.get(CartItem, item_id)
    if item is not None:
        db.delete(item)
        db.commit()


def calculate_totals(db: Session, items: list[CartItem], coupon_code: str = "") -> dict[str, int | str]:
    subtotal = sum(item.product.price * item.quantity for item in items)
    discount = 0
    applied_code = ""
    if coupon_code:
        coupon = db.scalar(select(Coupon).where(Coupon.code == coupon_code.upper(), Coupon.active.is_(True)))
        if coupon and subtotal >= coupon.minimum_amount:
            discount = subtotal * coupon.discount_percent // 100
            applied_code = coupon.code
    delivery = 0 if subtotal >= FREE_DELIVERY_THRESHOLD or subtotal == 0 else DELIVERY_FEE
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery_fee": delivery,
        "total": subtotal - discount + delivery,
        "coupon_code": applied_code,
    }


def toggle_wishlist(db: Session, customer_id: int, product_id: int) -> bool:
    existing = db.scalar(
        select(Wishlist).where(
            Wishlist.customer_id == customer_id, Wishlist.product_id == product_id
        )
    )
    if existing:
        db.delete(existing)
        db.commit()
        return False
    db.add(Wishlist(customer_id=customer_id, product_id=product_id))
    db.commit()
    return True


def is_wishlisted(db: Session, customer_id: int, product_id: int) -> bool:
    return db.scalar(
        select(Wishlist.id).where(
            Wishlist.customer_id == customer_id, Wishlist.product_id == product_id
        )
    ) is not None


def save_address(
    db: Session,
    customer: Customer,
    name: str,
    mobile: str,
    email: str,
    house_number: str,
    street: str,
    city: str,
    pin_code: str,
) -> Address:
    customer.name = name.strip()
    customer.mobile = mobile.strip()
    customer.email = email.strip().lower()
    address = Address(
        customer_id=customer.id,
        label="Home",
        house_number=house_number.strip(),
        street=street.strip(),
        city=city.strip(),
        pin_code=pin_code.strip(),
    )
    db.add(address)
    db.flush()
    return address


def place_paid_order(
    db: Session,
    customer: Customer,
    address: Address,
    items: list[CartItem],
    amounts: dict[str, int | str],
    payment_method: str,
    idempotency_key: str,
) -> Order:
    prior = db.scalar(select(Order).where(Order.idempotency_key == idempotency_key))
    if prior:
        return prior
    if not items:
        raise ValueError("Your cart is empty.")
    for item in items:
        if item.quantity > item.product.stock:
            raise ValueError(f"{item.product.name} no longer has enough stock.")
    order_number = f"FAD-{datetime.now():%y%m%d}-{secrets.token_hex(3).upper()}"
    transaction_prefix = "COD" if payment_method == "Cash on Delivery" else "DEMO"
    transaction_id = f"{transaction_prefix}-{secrets.token_hex(6).upper()}"
    order = Order(
        order_number=order_number,
        idempotency_key=idempotency_key,
        customer_id=customer.id,
        status=ORDER_STATUSES[1],
        estimated_minutes=18,
        subtotal=int(amounts["subtotal"]),
        discount=int(amounts["discount"]),
        delivery_fee=int(amounts["delivery_fee"]),
        total=int(amounts["total"]),
        house_number=address.house_number,
        street=address.street,
        city=address.city,
        pin_code=address.pin_code,
        payment_method=payment_method,
    )
    db.add(order)
    db.flush()
    for item in items:
        db.add(
            OrderItem(
                order_id=order.id,
                product_name=item.product.name,
                brand=item.product.brand,
                size=item.size,
                quantity=item.quantity,
                unit_price=item.product.price,
            )
        )
        item.product.stock -= item.quantity
        db.delete(item)
    db.add(
        Payment(
            transaction_id=transaction_id,
            order_id=order.id,
            method=payment_method,
            amount=order.total,
            status="Pending collection" if payment_method == "Cash on Delivery" else "Success",
        )
    )
    db.commit()
    db.refresh(order)
    return order


def get_order(db: Session, order_number: str) -> Order | None:
    return db.scalar(
        select(Order)
        .options(joinedload(Order.items), joinedload(Order.payment))
        .where(Order.order_number == order_number)
    )
