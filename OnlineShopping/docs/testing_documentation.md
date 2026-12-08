# ShopEase testing documentation

## What is automated

Selenium drives Chrome against a local Flask server. The server uses the same MongoDB database as the application. Tests do not replace the database with mock data.

| File | Tests |
| --- | --- |
| `tests/test_auth.py` | Successful registration, duplicate email, valid login, invalid login, logout |
| `tests/test_products.py` | Catalog loading, search, category filter, price filter, price sort, product details |
| `tests/test_cart.py` | Add to cart, increase quantity, decrease quantity, remove product, cart total |
| `tests/test_orders.py` | Checkout validation, successful placement, confirmation details, order history |
| `tests/test_boot.py` | 404 page, stylesheet, and home page with or without MongoDB. This file does not use Selenium |

Price filter and price sort are extra catalog checks beyond the eighteen named browser scenarios. They use the same product pages.

## How a test is written

- Elements are found by id, name, or `data-testid`.
- `WebDriverWait` waits until an element or a piece of text is present. Assertion steps do not call `time.sleep`.
- The server fixture polls the port until Flask accepts connections. That short poll is startup code, not a test assertion.
- Each browser test gets a new headless Chrome window at 1440×1100 and closes it afterward.
- Registration uses `selenium+<random>@shopease.test` and the password `TestPass1`.
- The session fixture seeds products, restores their sample stock, and deletes previous Selenium users. It repeats the cleanup at the end.

## How to run

From the `OnlineShopping` folder, with the virtual environment active, Chrome installed, and `MONGO_URI` set:

```bash
pytest -v
```

HTML report:

```bash
pytest -v --html=reports/selenium-report.html --self-contained-html
```

Run one area while debugging:

```bash
pytest -v tests/test_auth.py
pytest -v tests/test_boot.py
```

`test_boot.py` can run before Atlas is configured. The Selenium modules skip until both Atlas and Chrome work. Read the skip reason. A skipped test is not a passed test.

## What each important assertion checks

| Scenario | Assertion |
| --- | --- |
| Registration | The browser lands on `/login` and shows “Registration successful. Please log in.” |
| Duplicate email | The same address stays on `/register` and shows “An account with this email already exists.” |
| Valid login | The header shows the registered name and “Welcome back, Test.” |
| Invalid login | The page shows “Invalid email or password.” and Logout is absent |
| Logout | The page shows “You have been logged out.” and Login is present |
| Catalog | At least one product card is visible, with Add to Cart and View Details |
| Search | NovaPhone X1 is the only card, and Linen Everyday Shirt is absent |
| Category | Every product category on the Electronics page is Electronics |
| Details | The title is NovaPhone X1, the description is present, and related products render |
| Add to cart | The cart shows quantity 1 and “Added to cart.” |
| Quantities | Increase moves the line from 1 to 2, then decrease returns it to 1 |
| Remove | The empty-cart message is shown |
| Total | One NovaPhone is ₹20,000 and two are ₹40,000, including the line subtotal |
| Checkout validation | An emptied form shows “This field is required.” and no order ID |
| Placement | The order ID matches `SE` plus hexadecimal characters, the total is ₹20,000, and the success flash is present |
| Confirmation | The address, Cash on Delivery, and Confirmed status are visible |
| History | My Orders contains that order ID, the product, and the street address |

## Manual checks still worth doing before the viva

- Register with a password that has no number and confirm the inline error.
- Try to open `/cart` while logged out and confirm the login page appears.
- Place an order, log in as a second user, and confirm the first order is not listed.
- Narrow the browser to about 390 pixels and check the menu, product grid, cart, and checkout.
- Disconnect from Atlas and confirm the setup page appears without the connection string.

## Latest execution in this workspace

The result of the run on the machine that built this project is recorded in the project hand-off, not invented here. If that note says the Selenium suite was skipped, run the command above on your computer after Atlas and Chrome are available, and keep the pytest output for the submission.
