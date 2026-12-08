# ShopEase

ShopEase is a small online shopping application for an Agile coursework demonstration. Shoppers can register, browse a real product catalog, search and filter products, keep a cart, and place a cash-on-delivery order. Product, account, cart, and order data are stored in MongoDB Atlas.

The interface is server-rendered HTML with Bootstrap 5. The backend is Flask. There is no React, Node.js, or MySQL in this project.

## What you can demonstrate

- Home page with categories, featured products, best sellers, and offers
- Registration, login, remember-me session, and logout
- Product listing, search, category filter, price filter, and sorting
- Product details, stock limits, and related products
- Cart updates and a total calculated on the server
- Checkout with cash on delivery, a unique order ID, and order history
- Selenium tests for the main shopper flows
- Agile documents in `docs/` for the Taiga backlog

Taiga itself is not updated by this repository. The documents are the source you can enter into Taiga separately.

## Project structure

```text
OnlineShopping/
├── app.py                 # Flask entry point
├── config.py              # Settings from .env
├── db.py                  # MongoDB connection and indexes
├── forms.py               # Registration, login, and checkout forms
├── seed_products.py       # Loads the sample catalog once, then updates without duplicates
├── utils.py               # Pricing, sessions, and cart totals
├── routes/                # Auth, catalog, cart, and order routes
├── templates/             # HTML pages
├── static/                # CSS, JavaScript, and fallback images
├── tests/                 # Selenium tests and a small boot check
└── docs/                  # Agile plan, stories, sprints, testing, and the demo script
```

## Requirements

- Python 3.10 or newer
- Google Chrome, for the Selenium tests
- A free MongoDB Atlas cluster
- Git, if you want to publish the project

## 1. Create a virtual environment

Open a terminal in the `OnlineShopping` folder.

Windows PowerShell:

```powershell
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 2. Configure MongoDB Atlas

1. Create a free cluster at [https://www.mongodb.com/atlas](https://www.mongodb.com/atlas).
2. Create a database user and save the username and password.
3. In Network Access, allow your current IP address. `0.0.0.0/0` also works for a short demo, but it is less safe.
4. Click Connect and copy the SRV connection string.
5. Copy the example environment file:

Windows:

```powershell
copy .env.example .env
```

macOS or Linux:

```bash
cp .env.example .env
```

6. Edit `.env`:

```text
SECRET_KEY=paste-a-long-random-string
MONGO_URI=mongodb+srv://USER:PASSWORD@cluster-host/?retryWrites=true&w=majority&appName=ShopEase
MONGO_DB_NAME=shopease
FLASK_DEBUG=0
SESSION_COOKIE_SECURE=0
PORT=5000
```

Generate a secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

If the password contains characters such as `@`, `#`, or `:`, URL-encode them in the connection string. Atlas shows this reminder on the connect screen.

Do not commit `.env`. It is listed in `.gitignore`.

## 3. Seed the catalog and start the site

```bash
python seed_products.py
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

`seed_products.py` inserts 25 products the first time. If you run it again, it matches each product by SKU, refreshes the description and price, and does not create a second copy. Stock and popularity are left as they are after the first insert, so demonstration orders are not wiped.

If the database is not configured, the site shows a setup page instead of a stack trace. The connection string is never printed on that page.

## 4. Walk through a shopper flow

1. Register with your name, an email, and a password of at least 8 characters that includes a letter and a number.
2. Sign in. Optional: check “Keep me logged in on this device” for a 7-day session cookie.
3. Open Shop, search for `NovaPhone`, filter Electronics, or sort by price.
4. Open a product, choose a quantity, and add it to the cart.
5. Increase, decrease, or remove the item. The total updates from the server.
6. Proceed to checkout, enter a delivery address, leave Cash on Delivery selected, and place the order.
7. Copy the order ID from the confirmation page, then open My Orders.
8. Log out from the navigation bar.

A longer viva script is in `docs/demonstration_guide.md`.

## 5. Run the tests

Start Chrome is installed, `.env` can reach Atlas, and the catalog has been seeded at least once. From `OnlineShopping`:

```bash
pytest
```

To also write an HTML report:

```bash
pytest --html=reports/selenium-report.html --self-contained-html
```

The Selenium tests use explicit waits, a headless Chrome window, and email addresses like `selenium+...@shopease.test`. Those accounts, their carts, and their orders are deleted at the end of the session. Sample product stock is restored so the shop stays usable.

`tests/test_boot.py` does not need a browser. It checks the 404 page, the stylesheet, and whether the home page either renders or explains that MongoDB is not connected.

The Selenium files are skipped, not marked passed, when Atlas or Chrome is unavailable. Do not say the browser suite passed unless you have seen it run.

## Security choices

- Passwords are hashed with Werkzeug before they are stored. The plain password is not kept.
- Login errors do not say whether the email exists. Registration does, because the project requires a duplicate-email message.
- Session cookies are HTTP-only and use `SameSite=Lax`. Set `SESSION_COOKIE_SECURE=1` only when you serve the site over HTTPS.
- Forms that change data use a CSRF token.
- Cart totals, discounts, and stock checks are calculated on the server.
- A checkout token is stored on the order so the same form cannot create two orders.
- Stock is reduced only when the order is saved. The update requires `stock >= quantity`.
- Order pages are filtered by the logged-in user's id. Another user's order id returns 404.
- `.env` holds the database URI and secret key.

`FLASK_DEBUG=1` shows detailed errors. Leave it at `0` during a demonstration on a shared network.

## GitHub

The project is ready to publish. Create the repository yourself; this folder does not push anywhere until you ask it to.

1. Create an empty repository on GitHub. Do not add a generated README if you already have one locally, or be ready to pull first.
2. From `OnlineShopping`, check that `.env` and `venv/` are not staged:

```bash
git status
```

3. If this folder is not yet a repository:

```bash
git init
git add .
git status
git commit -m "Initial project setup"
```

The suggested sprint history, if you are creating the commits while you build, is:

- `Initial project setup`
- `Sprint 1: Authentication and homepage`
- `Sprint 2: Product catalog and search`
- `Sprint 3: Cart and order management`
- `Sprint 4: Selenium testing and improvements`

4. Connect the GitHub repository and push:

```bash
git remote add origin https://github.com/YOUR_USER/shopease.git
git branch -M main
git push -u origin main
```

With the GitHub CLI, from `OnlineShopping`:

```bash
gh repo create shopease --private --source=. --remote=origin --push
```

Use `--public` only if the course asks for a public repository. Confirm `git status` does not list `.env` before you push.

## Agile documents

| Document | Contents |
| --- | --- |
| `docs/agile_plan.md` | Agile approach and definition of done |
| `docs/user_stories.md` | 17 user stories, points, and acceptance criteria |
| `docs/product_backlog.md` | Ordered backlog |
| `docs/sprint_plan.md` | Four sprint plans, review template, and improvement log |
| `docs/testing_documentation.md` | What the automated tests cover and how to read a run |
| `docs/demonstration_guide.md` | College demonstration script |

## Sample catalog

Five categories are seeded: Electronics, Fashion, Home Appliances, Accessories, and Sports and Fitness. Prices are demonstration amounts in Indian rupees. The stored `price` is the MRP. The selling price is `price` after `discount`. Product photos come from Unsplash. If a photo cannot load, the page switches to `static/images/placeholder.svg`.

## Collections

- `users`: name, email, password_hash, created_at. Email is unique.
- `products`: sku, name, description, category, price, selling_price, image, stock, rating, discount, popularity, created_at.
- `carts`: user_id, items, updated_at. One cart per user.
- `orders`: user_id, order_number, items, total_amount, delivery_address, payment_method, order_date, status, checkout_token.

`sku`, `selling_price`, `popularity`, `order_number`, and `checkout_token` support seeding, sorting, and duplicate-order protection. They sit alongside the fields required by the brief.
