# Fashion at Your Doorstep

A premium Streamlit fashion quick-commerce demo. Browse a local-style catalogue, refine products with TF-IDF search and filters, save a persistent cart and wishlist, complete a multi-step checkout, and follow simulated order progress.

All people, products, stores, inventory, delivery estimates and payment outcomes in this application are fictional. It does not connect to GPS, couriers, banks or payment gateways and never charges real money.

## Requirements

- Python 3.11.9 (or another Python 3.11 patch release)
- Windows, macOS or Linux

## Run on Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Run on macOS/Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally <http://localhost:8501>). The app creates and seeds `fashion_demo.db` beside `app.py` on first launch. Set `FASHION_DATABASE_URL` to use another SQLAlchemy database URL. The included database is intended for local demonstration use.

## Demo flow

1. Browse **Home** or **Shop** and add a product, choosing a size.
2. Open **Bag**, adjust quantities and optionally apply `STYLE10` (10% off orders of ₹1,500 or more).
3. Continue to **Checkout**, enter demo contact and delivery details, select a neighbourhood, and review the nearby-store map.
4. Choose UPI, Debit Card, Credit Card or Cash on Delivery. The card fields accept fictional test values only; choose **Simulate a declined payment** to verify the failure path.
5. On success, view the confirmation, download the PDF invoice, and open **Orders & tracking**. Tracking changes only when you advance the clearly labelled demo status.

UPI accepts a fictional ID such as `style@demo`. For card demos, use a 16-digit fictional number, a future-looking `MM/YY` expiry, and a 3–4 digit CVV. These fields are validated in the browser app and are never saved to SQLite or sent to a payment provider.

## Project layout

- `app.py` — Streamlit pages, search, filters and checkout UX
- `models.py` — SQLAlchemy entities and relationships
- `database.py` — SQLite setup and realistic fictional seed data
- `services.py` — cart, coupon, wishlist and idempotent order operations
- `invoice.py` — downloadable PDF invoice creation
- `utils.py` — local-time formatting for persisted UTC timestamps
- `tests/` — focused persistence, pricing and payment-flow service tests

Run the focused checks with:

```bash
python -m unittest discover -s tests -v
```

Product photography is loaded from Unsplash URLs, so images require an internet connection. If unavailable, all shopping, payment simulation, database and tracking interactions continue to work.
