# ShopEase college demonstration guide

Use this as a speaking script. Have the site running before the review starts. Keep `.env` closed so the database password is not on screen.

## Before the room

1. Activate the virtual environment and confirm `MONGO_URI` is set.
2. Run `python seed_products.py`.
3. Run `python app.py`.
4. Open http://127.0.0.1:5000 in Chrome.
5. Optionally run `pytest -v` once beforehand and keep the terminal output.

If the home page is the database setup panel, stop and fix Atlas before the demo. Do not demonstrate with an empty error page and call it the shop.

## 1. Product and Agile frame (1 minute)

Say that ShopEase is a four-sprint shopping application: identity and home page, catalog, cart and orders, then automated tests. Point at `docs/user_stories.md` only if someone asks for the backlog. Seventeen shopper stories are written there. Taiga is filled from those documents separately.

## 2. Home page (1 minute)

Show the announcement bar, search, category menu, cart count, and Login / Register. Scroll through categories, featured products, best sellers, offers, and the footer. Resize the window or use the phone-width device mode and open the menu so the responsive layout is visible.

## 3. Registration and login (2 minutes)

1. Choose Register.
2. Submit the empty form and show the validation messages.
3. Register with your name, a new email, and a password such as `DemoPass1`.
4. Show the success message on the login page.
5. Register again with the same email and show the duplicate message.
6. Log in with a wrong password and show “Invalid email or password.”
7. Log in correctly. Point out that the header now shows your name and Logout.
8. Mention that the password in MongoDB is a hash. Do not open the database user screen if the password would be visible. You can show the `password_hash` field in Compass if you are comfortable hiding the connection string.

## 4. Catalog (2 minutes)

1. Open Shop.
2. Search for `NovaPhone`.
3. Clear the search and choose Electronics.
4. Set a maximum price and apply it.
5. Change the sort to price, low to high.
6. Open a product. Show the MRP, the selling price, stock, quantity selector, and related products.

## 5. Cart (2 minutes)

1. Add the product.
2. Show the image, unit price, subtotal, and total.
3. Increase the quantity and show the total change.
4. Decrease it again.
5. Say that the total is recalculated in Flask from the product price and discount. The page does not send a total field.
6. If you have time, try a quantity above stock in the browser tools or by editing the number and choosing Update. The app should cap it and explain the stock limit.

## 6. Checkout and orders (3 minutes)

1. Choose Proceed to Checkout.
2. Submit with empty fields after clearing the name, and show the required-field messages.
3. Enter a real-looking address, leave **Cash on Delivery** selected, and place the order.
4. On the confirmation page, read the order ID, status, items, total, and delivery address.
5. Open My Orders and show the same order.
6. Log out. The header returns to Login and Register.

Say clearly that no payment gateway is connected. Cash on delivery is the demonstration payment method.

## 7. Tests and repository (1 minute)

Show `tests/` and, if you already ran them, the pytest summary. If you have not run them on this machine, say that instead of implying they passed.

Show `.gitignore` and say that `.env` and `venv/` are not part of the GitHub push.

## If something fails

| What you see | What to do |
| --- | --- |
| Database setup page | Check `MONGO_URI`, the database user's password, and the Atlas IP allowlist. Run `python seed_products.py` again. |
| No products | Run `python seed_products.py` from the `OnlineShopping` folder. |
| Broken photos | The cards should fall back to the ShopEase placeholder. Check your network if you want the Unsplash photos. |
| Checkout says the session is no longer valid | Go back to checkout and submit once. Refreshing the checkout page issues a new token so an old form cannot be posted twice. |
| Selenium skips | Install Google Chrome and confirm Atlas from this same `.env`. Then run `pytest -v`. |

## Suggested accounts

Create the account during the demo so the reviewer sees the write to the database. A spare account you made earlier is useful only if the network is slow. Do not reuse the `selenium+...@shopease.test` addresses; the test suite deletes those.
