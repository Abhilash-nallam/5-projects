import re
import uuid

import folium
import pandas as pd
import streamlit as st
from geopy.distance import geodesic
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from streamlit_folium import st_folium

from database import SessionLocal, init_db
from invoice import create_invoice
from models import Address, Category, Order, Product, Store, Wishlist
from services import (
    ORDER_STATUSES,
    add_to_cart,
    calculate_totals,
    cart_rows,
    change_cart_item,
    change_cart_size,
    get_customer,
    get_order,
    is_wishlisted,
    place_paid_order,
    remove_cart_item,
    save_address,
    toggle_wishlist,
)
from utils import format_local_datetime

st.set_page_config(
    page_title="Fashion at Your Doorstep",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui_theme import apply_theme

init_db()
st.session_state.setdefault("page", "Home")
st.session_state.setdefault("coupon_code", "")
st.session_state.setdefault("checkout_phase", "address")
st.session_state.setdefault("checkout_key", uuid.uuid4().hex)
st.session_state.setdefault("delivery_zone", "Jubilee Hills")
st.session_state.setdefault("last_order_number", "")
if "navigation_target" in st.session_state:
    st.session_state.page = st.session_state.pop("navigation_target")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
    :root { --ink:#191a18; --muted:#777a73; --cream:#f7f6f2; --line:#e9e7e0; --lime:#d8f36a; --green:#294332; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
    .stApp { background:#fbfaf7; }
    .block-container { max-width:1420px; padding-top:1.35rem; padding-bottom:3rem; }
    [data-testid="stSidebar"] { background:#f3f2ed; border-right:1px solid var(--line); }
    [data-testid="stSidebar"] .block-container { padding-top:1.6rem; }
    h1,h2,h3 { letter-spacing:-.035em; }
    h1 { font-family:'Playfair Display',serif; font-size:clamp(2.4rem,5vw,4.6rem)!important; line-height:1.03!important; }
    h2 { font-size:1.8rem!important; }
    .brand { font-family:'Playfair Display',serif; font-size:1.35rem; font-weight:700; letter-spacing:-.04em; }
    .brand-mark { display:inline-grid; place-items:center; background:#d8f36a; width:30px;height:30px;border-radius:50%; margin-right:8px; font-family:'DM Sans'; }
    .eyebrow { color:#647257; font-size:.72rem; font-weight:700; letter-spacing:.18em; text-transform:uppercase; }
    .hero { background:linear-gradient(112deg,rgba(18,30,24,.92),rgba(34,54,42,.62)),url('https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1800&q=88') center 43%/cover; border-radius:24px; min-height:380px; padding:clamp(28px,6vw,76px); display:flex; flex-direction:column; justify-content:center; color:white; }
    .hero h1 { max-width:700px; margin:.4rem 0 1rem; color:white; }
    .hero p { color:#eef0e9; max-width:510px; font-size:1.05rem; }
    .hero .eyebrow { color:#d8f36a; }
    .promo { background:#d8f36a; border-radius:18px; padding:24px 26px; min-height:140px; color:#19251c; }
    .dark-promo { background:#21392a; color:white; }
    .product-title { font-weight:700; font-size:1.02rem; margin:.3rem 0 0; }
    .muted { color:#777a73; font-size:.85rem; }
    .price { font-weight:700; font-size:1.07rem; }
    .old-price { color:#8b8b85; text-decoration:line-through; font-size:.84rem; margin-left:.45rem; }
    .discount { color:#54702d; font-size:.78rem; font-weight:700; margin-left:.45rem; }
    .section-label { border-bottom:1px solid #e8e6df; padding-bottom:.65rem; margin:2rem 0 1.15rem; }
    .store-card { background:#f2f1eb; padding:20px; border-radius:16px; height:100%; }
    .tracking-card { border:1px solid var(--line); border-radius:16px; padding:20px; background:white; }
    .step-active { color:#294332; font-weight:700; }
    .step-muted { color:#989a94; }
    [data-testid="stMetric"] { background:#f3f2ed; padding:14px 18px; border-radius:14px; }
    .stButton>button[kind="primary"] { background:#233b2b; border-color:#233b2b; color:white; border-radius:10px; min-height:2.7rem; }
    .stButton>button { border-radius:10px; }
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] { border-radius:9px; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-color:#e9e7e0; border-radius:16px; }
    @media (max-width: 700px) { .block-container { padding-left:1rem;padding-right:1rem; } .hero{min-height:320px;padding:26px;} }
    </style>
    """,
    unsafe_allow_html=True,
)

ZONES = {
    "Jubilee Hills": (17.4310, 78.4070),
    "Banjara Hills": (17.4120, 78.4480),
    "Madhapur": (17.4480, 78.3910),
    "Gachibowli": (17.4400, 78.3480),
}


def money(value: int) -> str:
    return f"₹{value:,.0f}"


def product_frame(products: list[Product]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "id": item.id,
                "name": item.name,
                "brand": item.brand,
                "category": item.category.name,
                "description": item.description,
                "price": item.price,
                "rating": item.rating,
                "discount": item.discount_percent,
                "sizes": item.sizes,
                "colors": item.colors,
                "store": item.store.name,
                "stock": item.stock,
                "popularity": item.popularity,
                "created_at": item.created_at,
                "image_url": item.image_url,
            }
            for item in products
        ]
    )


def set_page(page: str) -> None:
    st.session_state.navigation_target = page


def render_product_cards(products: list[Product], columns: int = 4, section: str = "catalog") -> None:
    if not products:
        st.info("No products match these filters. Try adjusting your search.")
        return
    for start in range(0, len(products), columns):
        row = st.columns(columns, gap="medium")
        for offset, product in enumerate(products[start : start + columns]):
            with row[offset]:
                with st.container(border=True):
                    st.image(product.image_url, use_container_width=True)
                    st.markdown(
                        f'<div class="muted">{product.brand} · {product.category.name}</div>'
                        f'<div class="product-title">{product.name}</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f'<span class="price">{money(product.price)}</span>'
                        f'<span class="old-price">{money(product.original_price)}</span>'
                        f'<span class="discount">{product.discount_percent}% OFF</span>',
                        unsafe_allow_html=True,
                    )
                    st.caption(f"★ {product.rating:.1f}  ·  {product.store.name}  ·  15–20 min")
                    st.caption(f"Colours · {product.colors}")
                    size_options = [size.strip() for size in product.sizes.split(",")]
                    selected_size = st.selectbox(
                        "Size",
                        size_options,
                        key=f"{section}_size_{product.id}",
                        label_visibility="collapsed",
                    )
                    left, right = st.columns([3, 1])
                    with left:
                        if st.button(
                            "Add to bag",
                            key=f"{section}_add_{product.id}",
                            type="primary",
                            use_container_width=True,
                            disabled=product.stock <= 0,
                        ):
                            try:
                                with SessionLocal() as db:
                                    customer = get_customer(db)
                                    add_to_cart(db, customer.id, product.id, selected_size)
                                st.toast(f"{product.name} added to your bag.")
                            except ValueError as error:
                                st.error(str(error))
                    if st.button("Buy now", key=f"{section}_buy_{product.id}", use_container_width=True, disabled=product.stock <= 0):
                        try:
                            with SessionLocal() as db:
                                customer = get_customer(db)
                                add_to_cart(db, customer.id, product.id, selected_size)
                            st.session_state.checkout_phase = "address"
                            st.session_state.checkout_key = uuid.uuid4().hex
                            set_page("Checkout")
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
                    with right:
                        with SessionLocal() as db:
                            customer = get_customer(db)
                            wished = is_wishlisted(db, customer.id, product.id)
                        if st.button(
                            "♥" if wished else "♡",
                            key=f"{section}_wish_{product.id}",
                            help="Remove from wishlist" if wished else "Add to wishlist",
                            use_container_width=True,
                        ):
                            with SessionLocal() as db:
                                customer = get_customer(db)
                                now_wished = toggle_wishlist(db, customer.id, product.id)
                            st.toast("Saved to wishlist." if now_wished else "Removed from wishlist.")
                            st.rerun()


def cart_context():
    db = SessionLocal()
    customer = get_customer(db)
    items = cart_rows(db, customer.id)
    return db, customer, items


apply_theme()

with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">F</span>&nbsp;fashion, fast.</div>', unsafe_allow_html=True)
    st.caption("YOUR LOCAL STYLE EDIT")
    st.markdown("---")
    st.markdown("**Delivering to**")
    zone = st.selectbox(
        "Delivery neighbourhood",
        list(ZONES),
        index=list(ZONES).index(st.session_state.delivery_zone),
        label_visibility="collapsed",
    )
    st.session_state.delivery_zone = zone
    st.caption("Demo delivery · approx. 15–20 min")
    st.markdown("---")
    page = st.radio(
        "Explore",
        ["Home", "Shop", "Bag", "Checkout", "Orders & tracking", "Wishlist", "Store desk"],
        key="page",
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("DEMO STORE · FICTIONAL STOCK & DELIVERY")
    st.caption("Payments are simulated. No real money is charged. Use fictional details only; this demo is shared.")

with SessionLocal() as db:
    customer = get_customer(db)
    cart_count = sum(item.quantity for item in cart_rows(db, customer.id))

header_left, header_search, header_bag = st.columns([2.2, 4.4, 1.2], vertical_alignment="center")
with header_left:
    st.markdown('<div class="brand"><span class="brand-mark">F</span>&nbsp;Fashion at Your Doorstep</div>', unsafe_allow_html=True)
with header_search:
    top_search = st.text_input(
        "Search",
        placeholder="Search outfits, brands, footwear...",
        label_visibility="collapsed",
        key="global_search",
        on_change=lambda: set_page("Shop"),
    )
with header_bag:
    if st.button(f"Bag  ·  {cart_count}", use_container_width=True):
        set_page("Bag")
        st.rerun()
nav_cols = st.columns(5, gap="small")
for col, label, target in zip(nav_cols, ["Home", "Shop", "Bag", "Orders", "Saved"], ["Home", "Shop", "Bag", "Orders & tracking", "Wishlist"]):
    with col:
        if st.button(label, key=f"topnav_{target}", type="primary" if page == target else "secondary", use_container_width=True):
            set_page(target)
            st.rerun()
st.markdown("---")


if page == "Home":
    st.markdown('<div class="market-strip"><b>✦ FASHION MARKET</b><span>Demo storefront · Local delivery in 15–20 min</span></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <section class="hero">
          <div class="eyebrow">✦ THE STYLE SALE · DEMO</div>
          <h1>Big style. Small prices.</h1>
          <p>Explore fashion, footwear and accessories from nearby stores. Discover your next favourite in minutes.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    categories = ["Men", "Women", "Kids", "Footwear", "Accessories", "Ethnic Wear", "Sportswear"]
    st.markdown('<div class="section-label"><h2>Shop by category</h2></div>', unsafe_allow_html=True)
    category_cols = st.columns(len(categories))
    for col, category_name in zip(category_cols, categories):
        with col:
            if st.button(category_name, key=f"category_{category_name}", use_container_width=True):
                st.session_state["shop_category"] = category_name
                set_page("Shop")
                st.rerun()
    with SessionLocal() as db:
        featured = list(
            db.scalars(
                select(Product)
                .options(joinedload(Product.category), joinedload(Product.store))
                .order_by(Product.popularity.desc())
                .limit(4)
            ).unique()
        )
        new_arrivals = list(
            db.scalars(
                select(Product)
                .options(joinedload(Product.category), joinedload(Product.store))
                .order_by(Product.created_at.desc(), Product.id.desc())
                .limit(4)
            ).unique()
        )
        best_sellers = list(
            db.scalars(
                select(Product)
                .options(joinedload(Product.category), joinedload(Product.store))
                .order_by(Product.popularity.desc())
                .offset(4)
                .limit(4)
            ).unique()
        )
        stores = list(db.scalars(select(Store).order_by(Store.name)))
    st.markdown('<div class="section-label"><h2>Trending deals</h2></div>', unsafe_allow_html=True)
    render_product_cards(featured, section="trending")
    promo_a, promo_b = st.columns(2)
    with promo_a:
        st.markdown(
            '<div class="promo"><div class="eyebrow">A little treat</div><h3>10% off your first edit</h3><div>Use <b>STYLE10</b> on orders over ₹1,500.</div></div>',
            unsafe_allow_html=True,
        )
    with promo_b:
        st.markdown(
            '<div class="promo dark-promo"><div class="eyebrow">The neighbourhood edit</div><h3>Local stores. New favourites.</h3><div>Thoughtfully picked pieces, brought closer.</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="section-label"><h2>Just landed</h2></div>', unsafe_allow_html=True)
    render_product_cards(new_arrivals, section="arrivals")
    st.markdown('<div class="section-label"><h2>Neighbourhood best sellers</h2></div>', unsafe_allow_html=True)
    render_product_cards(best_sellers, section="bestsellers")
    st.markdown('<div class="section-label"><h2>Stores around you</h2></div>', unsafe_allow_html=True)
    store_cols = st.columns(len(stores))
    for col, store in zip(store_cols, stores):
        with col:
            st.markdown(
                f'<div class="store-card"><div class="eyebrow">NEARBY STYLE PARTNER</div><h3>{store.name}</h3><div class="muted">{store.address}</div><br><b>15–20 min</b> · Demo estimate</div>',
                unsafe_allow_html=True,
            )
    st.markdown('<div class="section-label"><h2>Find us nearby</h2></div>', unsafe_allow_html=True)
    selected_point = ZONES[st.session_state.delivery_zone]
    demo_map = folium.Map(location=selected_point, zoom_start=13, control_scale=True)
    folium.Marker(selected_point, tooltip="Selected delivery area", icon=folium.Icon(color="darkblue", icon="home")).add_to(demo_map)
    for store in stores:
        folium.Marker(
            [store.latitude, store.longitude],
            tooltip=store.name,
            popup=f"{store.name} · fictional demo store",
            icon=folium.Icon(color="green", icon="shopping-bag", prefix="fa"),
        ).add_to(demo_map)
    st_folium(demo_map, height=320, use_container_width=True, returned_objects=[])
    st.markdown("---")
    st.caption("FASHION AT YOUR DOORSTEP  ·  A fashion demo for your neighbourhood. Stores, inventory and delivery estimates are fictional.")


elif page == "Shop":
    st.markdown('<div class="eyebrow">The neighbourhood edit</div><h1>Find your next favourite.</h1>', unsafe_allow_html=True)
    with SessionLocal() as db:
        products = list(
            db.scalars(
                select(Product)
                .options(joinedload(Product.category), joinedload(Product.store))
                .where(Product.stock > 0)
            ).unique()
        )
        categories = ["All"] + list(db.scalars(select(Category.name).order_by(Category.name)))
    data = product_frame(products)
    filter_one, filter_two, filter_three, filter_four = st.columns([1.2, 1.1, 1, 1])
    with filter_one:
        default_cat = st.session_state.pop("shop_category", "All")
        category_filter = st.selectbox("Category", categories, index=categories.index(default_cat) if default_cat in categories else 0)
    with filter_two:
        price_range = st.slider("Price range", 500, 7000, (500, 7000), step=250)
    with filter_three:
        size_filter = st.selectbox("Size", ["Any size", "XS", "S", "M", "L", "XL", "28", "30", "32", "34", "One size"])
    with filter_four:
        sort_by = st.selectbox("Sort by", ["Popular", "Price: low to high", "Price: high to low", "Top rated", "New arrivals"])
    more_one, more_two, more_three = st.columns([1, 1, 1])
    with more_one:
        color_filter = st.selectbox("Colour", ["Any colour", "Black", "White", "Blue", "Indigo", "Cream", "Olive", "Rust", "Sage"])
    with more_two:
        rating_filter = st.selectbox("Rating", ["Any rating", "4.0+", "4.5+", "4.8+"])
    with more_three:
        discount_filter = st.selectbox("Discount", ["Any discount", "10%+", "20%+", "30%+"])
    search_query = top_search or st.text_input("Search the collection", placeholder="Try 'linen shirt' or 'Aangan'")
    filtered = data.copy()
    if category_filter != "All":
        filtered = filtered[filtered.category == category_filter]
    filtered = filtered[
        (filtered.price >= price_range[0]) & (filtered.price <= price_range[1])
    ]
    if size_filter != "Any size":
        filtered = filtered[filtered.sizes.str.contains(rf"(^|,){re.escape(size_filter)}(,|$)", regex=True)]
    if color_filter != "Any colour":
        filtered = filtered[filtered.colors.str.contains(color_filter, case=False)]
    if rating_filter != "Any rating":
        filtered = filtered[filtered.rating >= float(rating_filter[:3])]
    if discount_filter != "Any discount":
        filtered = filtered[filtered.discount >= int(discount_filter.split("%")[0])]
    if search_query.strip() and not filtered.empty:
        corpus = (
            filtered["name"] + " " + filtered["brand"] + " " + filtered["category"]
            + " " + filtered["description"] + " " + filtered["colors"]
        ).tolist()
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        matrix = vectorizer.fit_transform(corpus)
        scores = cosine_similarity(vectorizer.transform([search_query]), matrix).ravel()
        filtered = filtered.assign(search_score=scores)
        filtered = filtered[filtered.search_score > 0].sort_values("search_score", ascending=False)
    if sort_by == "Price: low to high":
        filtered = filtered.sort_values("price")
    elif sort_by == "Price: high to low":
        filtered = filtered.sort_values("price", ascending=False)
    elif sort_by == "Top rated":
        filtered = filtered.sort_values("rating", ascending=False)
    elif sort_by == "New arrivals":
        filtered = filtered.sort_values("created_at", ascending=False)
    else:
        filtered = filtered.sort_values("popularity", ascending=False)
    st.caption(f"{len(filtered)} pieces · available from neighbourhood stores · delivery estimate 15–20 min")
    product_by_id = {product.id: product for product in products}
    render_product_cards([product_by_id[int(pid)] for pid in filtered["id"].tolist()])


elif page == "Bag":
    st.markdown('<div class="eyebrow">Your selection</div><h1>The bag.</h1>', unsafe_allow_html=True)
    db, customer, items = cart_context()
    if not items:
        st.info("Your bag is waiting for something good.")
        if st.button("Explore the collection", type="primary"):
            db.close()
            set_page("Shop")
            st.rerun()
    else:
        for item in items:
            with st.container(border=True):
                image, detail, controls, line_total = st.columns([1, 3, 2, 1.4], vertical_alignment="center")
                image.image(item.product.image_url, use_container_width=True)
                detail.markdown(f"**{item.product.name}**  \n{item.product.brand} · {item.product.store.name}  \nSize: {item.size}")
                detail.caption(f"{money(item.product.price)} each")
                with controls:
                    size_options = [size.strip() for size in item.product.sizes.split(",")]
                    selected_size = st.selectbox(
                        "Size",
                        size_options,
                        index=size_options.index(item.size),
                        key=f"cart_size_{item.id}",
                    )
                    if selected_size != item.size:
                        try:
                            change_cart_size(db, item.id, selected_size)
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
                    quantity = st.number_input(
                        "Quantity", min_value=0, max_value=max(item.product.stock, item.quantity),
                        value=item.quantity, key=f"cart_quantity_{item.id}",
                    )
                    if quantity != item.quantity:
                        try:
                            change_cart_item(db, item.id, quantity)
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
                    if st.button("Remove", key=f"cart_remove_{item.id}"):
                        remove_cart_item(db, item.id)
                        st.rerun()
                line_total.markdown(f"**{money(item.product.price * item.quantity)}**")
        with st.form("coupon_form"):
            coupon_input, coupon_button = st.columns([3, 1])
            with coupon_input:
                coupon_text = st.text_input("Promo code", value=st.session_state.coupon_code, placeholder="Try STYLE10")
            with coupon_button:
                st.write("")
                apply_coupon = st.form_submit_button("Apply code")
        if apply_coupon:
            with SessionLocal() as coupon_db:
                current_customer = get_customer(coupon_db)
                current_items = cart_rows(coupon_db, current_customer.id)
                amount_check = calculate_totals(coupon_db, current_items, coupon_text)
            if coupon_text and not amount_check["coupon_code"]:
                st.error("That code is unavailable or your subtotal does not meet its minimum.")
            else:
                st.session_state.coupon_code = str(amount_check["coupon_code"])
                st.success("Code applied." if coupon_text else "Promo code cleared.")
                st.rerun()
        totals = calculate_totals(db, items, st.session_state.coupon_code)
        st.markdown("#### Order summary")
        st.write(f"Subtotal  ·  {money(int(totals['subtotal']))}")
        st.write(f"Discount  ·  −{money(int(totals['discount']))}")
        st.write(f"Delivery  ·  {money(int(totals['delivery_fee']))}")
        st.markdown(f"### Total  ·  {money(int(totals['total']))}")
        left, right = st.columns(2)
        if left.button("Continue shopping", use_container_width=True):
            db.close()
            set_page("Shop")
            st.rerun()
        if right.button("Continue to checkout", type="primary", use_container_width=True):
            st.session_state.checkout_phase = "address"
            st.session_state.checkout_key = uuid.uuid4().hex
            db.close()
            set_page("Checkout")
            st.rerun()
    db.close()


elif page == "Checkout":
    st.markdown('<div class="eyebrow">Secure demo checkout</div><h1>Make it yours.</h1>', unsafe_allow_html=True)
    db, customer, items = cart_context()
    if not items:
        st.warning("Add something to your bag before checking out.")
        db.close()
        if st.button("Back to shop"):
            set_page("Shop")
            st.rerun()
    else:
        totals = calculate_totals(db, items, st.session_state.coupon_code)
        phase = st.session_state.checkout_phase
        phase_index = {"address": 0, "delivery": 1, "payment": 2}.get(phase, 0)
        st.progress((phase_index + 1) / 3, text=["Step 1 of 3 · Delivery details", "Step 2 of 3 · Delivery area", "Step 3 of 3 · Demo payment"][phase_index])
        st.markdown('<div class="track-steps">' + "".join(
            f'<span class="track-step {"done" if i <= phase_index else ""}">{label}</span>'
            for i, label in enumerate(["Address", "Delivery", "Payment"])
        ) + '</div>', unsafe_allow_html=True)
        st.markdown("---")
        if phase == "address":
            st.subheader("Where should we bring it?")
            with st.form("customer_details"):
                name = st.text_input("Full name", value=customer.name if customer.name != "Fashion Guest" else "")
                mobile = st.text_input("Mobile number", value=customer.mobile)
                email = st.text_input("Email", value=customer.email if customer.email != "guest@fashion-demo.local" else "")
                house = st.text_input("House / apartment number")
                street = st.text_input("Street / area")
                city = st.text_input("City", value=st.session_state.delivery_zone + ", Hyderabad")
                pin = st.text_input("PIN code", max_chars=6)
                submitted = st.form_submit_button("Continue to delivery area", type="primary")
            if submitted:
                valid_email = re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip())
                if not all([name.strip(), re.fullmatch(r"[6-9]\d{9}", mobile.strip()), valid_email, house.strip(), street.strip(), city.strip(), re.fullmatch(r"\d{6}", pin.strip())]):
                    st.error("Please enter a name, valid 10-digit mobile, email, complete address and 6-digit PIN code.")
                else:
                    try:
                        address = save_address(db, customer, name, mobile, email, house, street, city, pin)
                        db.commit()
                        st.session_state.checkout_address_id = address.id
                        st.session_state.checkout_phase = "delivery"
                        st.rerun()
                    except IntegrityError:
                        db.rollback()
                        st.error("That email is already in use for another demo customer. Please use another email.")
        elif phase == "delivery":
            st.subheader("Delivery area")
            address = db.get(Address, st.session_state.get("checkout_address_id"))
            if address is None:
                st.session_state.checkout_phase = "address"
                st.rerun()
            delivery_point = ZONES[st.session_state.delivery_zone]
            stores = list(db.scalars(select(Store)))
            nearest = min(stores, key=lambda shop: geodesic(delivery_point, (shop.latitude, shop.longitude)).km)
            distance_km = geodesic(delivery_point, (nearest.latitude, nearest.longitude)).km
            st.success(f"Delivering to **{address.house_number}, {address.street}, {address.city} {address.pin_code}**")
            metric_a, metric_b, metric_c = st.columns(3)
            metric_a.metric("Nearest demo store", nearest.name)
            metric_b.metric("Approx. distance", f"{distance_km:.1f} km")
            metric_c.metric("Estimated delivery", "15–20 min")
            delivery_map = folium.Map(location=delivery_point, zoom_start=13)
            folium.Marker(delivery_point, tooltip="Selected delivery area", icon=folium.Icon(color="blue")).add_to(delivery_map)
            for shop in stores:
                folium.Marker([shop.latitude, shop.longitude], tooltip=shop.name, icon=folium.Icon(color="green", icon="shopping-bag", prefix="fa")).add_to(delivery_map)
            st_folium(delivery_map, height=280, use_container_width=True, returned_objects=[])
            if st.button("Continue to demo payment", type="primary"):
                st.session_state.checkout_phase = "payment"
                st.rerun()
        else:
            st.subheader("Payment · demonstration only")
            st.info("This is a fictional payment sandbox. No bank, payment gateway or real card is connected.")
            method = st.radio("Choose payment method", ["UPI", "Debit Card", "Credit Card", "Cash on Delivery"], horizontal=True)
            upi_id = ""
            if method == "UPI":
                st.caption("Demo VPA: fashion.demo@upi · use any fictional UPI ID")
                upi_id = st.text_input("Demo UPI ID", placeholder="name@demo")
            elif method in ("Debit Card", "Credit Card"):
                st.caption("Use fictional test data only. Card details are neither stored nor sent anywhere.")
                card_number = st.text_input("Demo card number", placeholder="4242 4242 4242 4242")
                exp_col, cvv_col = st.columns(2)
                with exp_col:
                    expiry = st.text_input("Expiry", placeholder="12/30")
                with cvv_col:
                    cvv = st.text_input("CVV", type="password", max_chars=4, placeholder="123")
            fail_payment = (
                st.checkbox("Simulate a declined payment (demo test)")
                if method != "Cash on Delivery"
                else False
            )
            with st.container(border=True):
                st.markdown(f"**Payable now · {money(int(totals['total']))}**")
                st.caption(f"{len(items)} line items · delivery in 15–20 minutes · fictional inventory")
            pay_clicked = st.button(
                "Place demo order" if method == "Cash on Delivery" else "Pay now · demo",
                type="primary",
                use_container_width=True,
            )
            if pay_clicked:
                valid_method = True
                if method == "UPI":
                    valid_method = bool(re.fullmatch(r"[\w.-]{2,}@[a-zA-Z0-9.-]{2,}", upi_id.strip()))
                elif method in ("Debit Card", "Credit Card"):
                    digits = re.sub(r"\D", "", card_number)
                    valid_method = (
                        bool(re.fullmatch(r"\d{16}", digits))
                        and bool(re.fullmatch(r"(0[1-9]|1[0-2])/\d{2}", expiry))
                        and bool(re.fullmatch(r"\d{3,4}", cvv))
                    )
                if not valid_method:
                    st.error("Enter valid fictional demo payment details to continue.")
                elif fail_payment:
                    st.error("Demo payment declined. No order was placed and your bag is unchanged. Retry or choose another demo method.")
                else:
                    address = db.get(Address, st.session_state.get("checkout_address_id"))
                    if address is None:
                        st.session_state.checkout_phase = "address"
                        st.error("Please enter your delivery details again.")
                    else:
                        try:
                            order = place_paid_order(
                                db, customer, address, items, totals, method, st.session_state.checkout_key
                            )
                            st.session_state.last_order_number = order.order_number
                            st.session_state.checkout_key = uuid.uuid4().hex
                            st.session_state.coupon_code = ""
                            st.session_state.checkout_phase = "address"
                            set_page("Orders & tracking")
                            st.session_state.show_confirmation = True
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
            if st.button("Back to delivery details"):
                st.session_state.checkout_phase = "delivery"
                st.rerun()
        st.markdown("---")
        st.write(f"Order total: **{money(int(totals['total']))}**")
    db.close()


elif page == "Orders & tracking":
    if st.session_state.pop("show_confirmation", False) and st.session_state.last_order_number:
        with SessionLocal() as db:
            order = get_order(db, st.session_state.last_order_number)
            customer = get_customer(db)
            if order:
                st.balloons()
                is_paid = order.payment.status == "Success"
                confirmation_heading = "Payment successful." if is_paid else "Order placed successfully."
                st.markdown(
                    f'<div class="eyebrow">Your style is on its way</div><h1>{confirmation_heading}</h1>',
                    unsafe_allow_html=True,
                )
                if is_paid:
                    st.success(
                        f"Order {order.order_number} is confirmed · demo transaction "
                        f"{order.payment.transaction_id}"
                    )
                else:
                    st.success(
                        f"Order {order.order_number} is confirmed · collect on delivery · "
                        "no payment was collected now."
                    )
                st.write(f"**Order date:** {format_local_datetime(order.order_date)}　·　**Payment:** {order.payment_method}")
                st.write(f"**Delivery address:** {order.house_number}, {order.street}, {order.city} - {order.pin_code}")
                st.write(f"**Estimated delivery:** 15–20 minutes · demonstration estimate")
                for item in order.items:
                    st.write(f"• {item.product_name} · {item.size} × {item.quantity} — {money(item.unit_price * item.quantity)}")
                amount_label = "Paid in demo" if is_paid else "Pay on delivery · demo"
                st.markdown(f"### {amount_label} · {money(order.total)}")
                st.download_button(
                    "Download invoice PDF",
                    data=create_invoice(order, customer.name),
                    file_name=f"fashion-invoice-{order.order_number}.pdf",
                    mime="application/pdf",
                    type="primary",
                )
                if st.button("Track my order"):
                    st.session_state.show_confirmation = False
                    st.rerun()
                if st.button("Continue shopping"):
                    set_page("Shop")
                    st.rerun()
                st.markdown("---")
    with SessionLocal() as db:
        customer = get_customer(db)
        orders = list(
            db.scalars(
                select(Order)
                .options(joinedload(Order.items), joinedload(Order.payment))
                .where(Order.customer_id == customer.id)
                .order_by(Order.order_date.desc())
            ).unique()
        )
    st.markdown('<div class="eyebrow">Your account</div><h1>Orders & tracking.</h1>', unsafe_allow_html=True)
    with SessionLocal() as db:
        customer = get_customer(db)
        addresses = list(
            db.scalars(
                select(Address).where(Address.customer_id == customer.id).order_by(Address.id.desc())
            )
        )
        profile_customer = customer
    with st.expander("My profile & saved addresses", expanded=False):
        st.write(f"**{profile_customer.name}** · {profile_customer.email}")
        st.write(f"Mobile: {profile_customer.mobile or 'Not provided'}")
        for saved_address in addresses:
            st.caption(
                f"{saved_address.label}: {saved_address.house_number}, {saved_address.street}, "
                f"{saved_address.city} - {saved_address.pin_code}"
            )
        if not addresses:
            st.caption("Addresses are saved when you complete checkout.")
    if not orders:
        st.info("Your order history will appear here.")
    for order in orders:
        with st.container(border=True):
            st.markdown(f"### {order.order_number}　·　{money(order.total)}")
            st.caption(f"{format_local_datetime(order.order_date)} · {order.payment_method} · Demo tracking")
            st.write(" · ".join(f"{line.product_name} ({line.size}) × {line.quantity}" for line in order.items))
            st.write(f"Delivery to {order.house_number}, {order.street}, {order.city} {order.pin_code}")
            active_index = ORDER_STATUSES.index(order.status) if order.status in ORDER_STATUSES else 0
            st.progress((active_index + 1) / len(ORDER_STATUSES), text=f"Current status · {order.status}")
            steps_html = "".join(
                f'<span class="track-step {"done" if index <= active_index else ""}">{"✓ " if index <= active_index else ""}{status}</span>'
                for index, status in enumerate(ORDER_STATUSES)
            )
            st.markdown(f'<div class="track-steps">{steps_html}</div>', unsafe_allow_html=True)
            if order.status != "Delivered":
                if st.button("Advance demo tracking", key=f"advance_{order.id}"):
                    with SessionLocal() as db:
                        db_order = db.get(Order, order.id)
                        if db_order:
                            current = ORDER_STATUSES.index(db_order.status)
                            db_order.status = ORDER_STATUSES[min(current + 1, len(ORDER_STATUSES) - 1)]
                            db.commit()
                    st.rerun()
            st.caption(f"Demo estimate: {order.estimated_minutes} min from a nearby fictional store.")
            if order.payment:
                with SessionLocal() as db:
                    latest = get_order(db, order.order_number)
                    if latest:
                        customer = get_customer(db)
                        pdf = create_invoice(latest, customer.name)
                st.download_button(
                    "Download invoice",
                    data=pdf,
                    file_name=f"fashion-invoice-{order.order_number}.pdf",
                    mime="application/pdf",
                    key=f"invoice_{order.id}",
                )


elif page == "Wishlist":
    st.markdown('<div class="eyebrow">Saved for later</div><h1>Your wishlist.</h1>', unsafe_allow_html=True)
    with SessionLocal() as db:
        customer = get_customer(db)
        saved = list(
            db.scalars(
                select(Product)
                .join(Wishlist, Wishlist.product_id == Product.id)
                .options(joinedload(Product.category), joinedload(Product.store))
                .where(Wishlist.customer_id == customer.id)
            ).unique()
        )
    render_product_cards(saved)


elif page == "Store desk":
    st.markdown('<div class="eyebrow">Partner tools · demo</div><h1>Store desk.</h1>', unsafe_allow_html=True)
    st.caption("Manage fictional inventory and advance the status of incoming demo orders.")
    with SessionLocal() as db:
        stores = list(db.scalars(select(Store).order_by(Store.name)))
    store_names = [store.name for store in stores]
    selected_store_name = st.selectbox("Select a store", store_names)
    with SessionLocal() as db:
        store = db.scalar(select(Store).where(Store.name == selected_store_name))
        stock_items = list(
            db.scalars(
                select(Product)
                .options(joinedload(Product.category))
                .where(Product.store_id == store.id)
                .order_by(Product.name)
            ).unique()
        )
        orders = list(
            db.scalars(
                select(Order)
                .options(joinedload(Order.items))
                .order_by(Order.order_date.desc())
                .limit(20)
            ).unique()
        )
    st.markdown("#### Store information")
    st.write(f"**{store.name}** · {store.address}")
    st.markdown("#### Inventory")
    for product in stock_items:
        with st.expander(f"{product.name} · {product.stock} in stock · {money(product.price)}"):
            with st.form(f"inventory_{product.id}"):
                price_col, stock_col = st.columns(2)
                with price_col:
                    new_price = st.number_input("Price (₹)", min_value=1, max_value=100000, value=product.price)
                with stock_col:
                    new_stock = st.number_input("Available stock", min_value=0, max_value=1000, value=product.stock)
                save_inventory = st.form_submit_button("Save inventory")
            if save_inventory:
                with SessionLocal() as db:
                    db_product = db.get(Product, product.id)
                    if db_product:
                        db_product.price = new_price
                        db_product.stock = new_stock
                        db.commit()
                st.success("Inventory updated.")
                st.rerun()
    st.markdown("#### Incoming demo orders")
    if not orders:
        st.info("No incoming demo orders yet.")
    for order in orders:
        order_lines = [item for item in order.items if any(item.product_name == p.name for p in stock_items)]
        if not order_lines:
            continue
        with st.container(border=True):
            st.markdown(f"**{order.order_number}** · {order.status}")
            st.write(" · ".join(f"{line.product_name} × {line.quantity}" for line in order_lines))
            next_status = st.selectbox(
                "Update demo status",
                ORDER_STATUSES,
                index=ORDER_STATUSES.index(order.status) if order.status in ORDER_STATUSES else 0,
                key=f"store_status_{order.id}",
            )
            if st.button("Update order", key=f"save_status_{order.id}"):
                with SessionLocal() as db:
                    db_order = db.get(Order, order.id)
                    if db_order:
                        db_order.status = next_status
                        db.commit()
                st.success("Demo order status updated.")
                st.rerun()
