import unittest

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from invoice import create_invoice
from models import (
    Address,
    Base,
    CartItem,
    Category,
    Coupon,
    Customer,
    Order,
    Payment,
    Product,
    Store,
)
from services import (
    add_to_cart,
    calculate_totals,
    cart_rows,
    change_cart_size,
    place_paid_order,
)


class CommerceServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine, expire_on_commit=False)
        category = Category(name="Women")
        store = Store(name="Demo Store", address="Demo", latitude=17.4, longitude=78.4)
        self.customer = Customer(email="guest@fashion-demo.local", name="Demo Guest")
        self.db.add_all([category, store, self.customer, Coupon(code="STYLE10", discount_percent=10, minimum_amount=1500)])
        self.db.flush()
        self.product = Product(
            sku="TEST-1",
            name="Demo Linen Top",
            brand="Demo Label",
            description="Fictional product for tests.",
            category_id=category.id,
            store_id=store.id,
            original_price=2000,
            price=1500,
            discount_percent=25,
            rating=4.8,
            sizes="S,M,L",
            colors="White",
            image_url="https://example.invalid/demo.jpg",
            stock=5,
            popularity=10,
        )
        self.db.add(self.product)
        self.db.flush()
        self.address = Address(
            customer_id=self.customer.id,
            label="Home",
            house_number="1",
            street="Demo Street",
            city="Hyderabad",
            pin_code="500001",
        )
        self.db.add(self.address)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_cart_coupon_and_delivery_totals(self):
        add_to_cart(self.db, self.customer.id, self.product.id, "M", 2)
        items = cart_rows(self.db, self.customer.id)
        amounts = calculate_totals(self.db, items, "style10")
        self.assertEqual(
            amounts,
            {
                "subtotal": 3000,
                "discount": 300,
                "delivery_fee": 0,
                "total": 2700,
                "coupon_code": "STYLE10",
            },
        )

    def test_paid_order_persists_payment_and_is_idempotent(self):
        add_to_cart(self.db, self.customer.id, self.product.id, "M")
        items = cart_rows(self.db, self.customer.id)
        amounts = calculate_totals(self.db, items)
        order = place_paid_order(
            self.db,
            self.customer,
            self.address,
            items,
            amounts,
            "UPI",
            "checkout-once",
        )
        repeated = place_paid_order(
            self.db,
            self.customer,
            self.address,
            [],
            amounts,
            "UPI",
            "checkout-once",
        )
        self.assertEqual(order.id, repeated.id)
        self.assertTrue(order.order_number.startswith("FAD-"))
        self.assertTrue(order.payment.transaction_id.startswith("DEMO-"))
        self.assertEqual(self.db.scalar(select(func.count(Order.id))), 1)
        self.assertEqual(self.db.scalar(select(func.count(Payment.id))), 1)
        self.assertEqual(self.db.get(Product, self.product.id).stock, 4)
        self.assertEqual(self.db.scalar(select(func.count(CartItem.id))), 0)

    def test_changing_size_merges_matching_cart_lines(self):
        add_to_cart(self.db, self.customer.id, self.product.id, "S", 2)
        add_to_cart(self.db, self.customer.id, self.product.id, "M", 1)
        size_m_item = self.db.scalar(
            select(CartItem).where(CartItem.customer_id == self.customer.id, CartItem.size == "M")
        )
        change_cart_size(self.db, size_m_item.id, "S")
        items = cart_rows(self.db, self.customer.id)
        self.assertEqual([(item.size, item.quantity) for item in items], [("S", 3)])

    def test_invoice_is_a_downloadable_pdf(self):
        add_to_cart(self.db, self.customer.id, self.product.id, "M")
        items = cart_rows(self.db, self.customer.id)
        order = place_paid_order(
            self.db,
            self.customer,
            self.address,
            items,
            calculate_totals(self.db, items),
            "Cash on Delivery",
            "invoice-checkout",
        )
        self.assertEqual(order.payment.status, "Pending collection")
        self.assertTrue(create_invoice(order, self.customer.name).startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
