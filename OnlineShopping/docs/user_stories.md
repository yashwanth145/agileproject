# ShopEase user stories

Seventeen stories cover the shopper journey. Points are relative effort for this coursework team. Acceptance criteria are the checks used in a sprint review.

## Sprint 1 — Authentication and UI

### US-01 View the ShopEase home page

**As a** visitor, **I want** a clear home page, **so that** I can understand what the shop sells and where to go next.

- Priority: High
- Points: 3
- Sprint: 1

Acceptance criteria:

- The page shows the ShopEase name, a search box, and links for Home, Shop, Categories, My Orders, and Cart.
- Logged-out visitors see Login and Register. Logged-in customers see their name and Logout.
- The page shows a hero, category tiles, featured products, best sellers, offers, and a footer.
- Links in the header and footer open a real page or a real section on the home page.

### US-02 Register an account

**As a** new customer, **I want** to register with my name, email, and password, **so that** I can shop with my own account.

- Priority: High
- Points: 5
- Sprint: 1

Acceptance criteria:

- The form asks for full name, email, password, and confirm password.
- Invalid names, emails, weak passwords, and mismatched passwords stay on the form with a specific message.
- A valid registration stores `name`, `email`, `password_hash`, and `created_at` in `users`.
- The stored password is a Werkzeug hash, not the typed password.
- The customer sees “Registration successful. Please log in.”

### US-03 Reject a duplicate email

**As a** customer, **I want** a second registration with my email to be rejected, **so that** I do not end up with two accounts.

- Priority: High
- Points: 2
- Sprint: 1

Acceptance criteria:

- The `users.email` index is unique.
- Submitting a registered email shows “An account with this email already exists.”
- No second user document is created.

### US-04 Log in

**As a** customer, **I want** to log in with email and password, **so that** the shop knows the cart and orders belong to me.

- Priority: High
- Points: 3
- Sprint: 1

Acceptance criteria:

- A correct email and password start a session and show the customer name.
- “Keep me logged in on this device” makes the session permanent for 7 days.
- Without that box, the session cookie ends when the browser session ends.
- The session stores the user id, name, and email. It does not store the password.

### US-05 Reject an invalid login

**As a** customer, **I want** a clear message when login fails, **so that** I know to try again without being told which field was wrong.

- Priority: High
- Points: 2
- Sprint: 1

Acceptance criteria:

- A wrong password shows “Invalid email or password.”
- An unknown email shows the same message.
- The customer stays signed out.

### US-06 Log out

**As a** customer, **I want** to log out, **so that** the next person on this browser cannot use my account.

- Priority: Medium
- Points: 2
- Sprint: 1

Acceptance criteria:

- Logout is a POST form with a CSRF token.
- After logout, the session is empty and the header shows Login and Register.
- The page says “You have been logged out.”

## Sprint 2 — Product catalog

### US-07 Browse the catalog

**As a** shopper, **I want** products in a responsive grid, **so that** I can compare them quickly.

- Priority: High
- Points: 5
- Sprint: 2

Acceptance criteria:

- `/products` lists products from MongoDB, nine per page, with pager controls when needed.
- Each card shows an image, name, category, selling price, MRP when discounted, stock, rating, Add to Cart, and View Details.
- A missing image is replaced by the local placeholder.
- An empty catalog tells the shopper to run the seed script.

### US-08 Search products

**As a** shopper, **I want** to search by name or description, **so that** I can jump to a product I already have in mind.

- Priority: High
- Points: 3
- Sprint: 2

Acceptance criteria:

- The header search and the shop search both use `/search` or the shop form and the `q` parameter.
- A search for `NovaPhone` returns NovaPhone X1 and does not return unrelated products.
- The search text is escaped before it is used in a database query.

### US-09 Filter by category and price

**As a** shopper, **I want** to narrow the catalog, **so that** I only see products I might buy.

- Priority: High
- Points: 5
- Sprint: 2

Acceptance criteria:

- Category links limit results to Electronics, Fashion, Home Appliances, Accessories, or Sports and Fitness.
- Minimum and maximum price apply to the selling price.
- Filters can be combined with search and sorting.
- Clear returns the full catalog.

### US-10 Sort the catalog

**As a** shopper, **I want** to sort by newest, popularity, or price, **so that** I can choose how to scan the list.

- Priority: Medium
- Points: 3
- Sprint: 2

Acceptance criteria:

- Newest uses `created_at`.
- Popularity uses the stored popularity count.
- Price low-to-high and high-to-low use the selling price.
- The sort remains in the URL so a page can be shared.

### US-11 View product details

**As a** shopper, **I want** one product page, **so that** I can read the description and choose a quantity.

- Priority: High
- Points: 5
- Sprint: 2

Acceptance criteria:

- `/product/<id>` shows the image, name, selling price, MRP when discounted, description, category, stock, and SKU.
- The quantity control cannot be set below 1 or above stock in the browser, and the server checks it again.
- Related products from the same category are shown.
- An unknown id returns 404.

## Sprint 3 — Cart and orders

### US-12 Add a product to the cart

**As a** customer, **I want** to add a product, **so that** I can buy it later in the visit.

- Priority: High
- Points: 5
- Sprint: 3

Acceptance criteria:

- Add to Cart requires a signed-in customer. Otherwise the customer is sent to login.
- The item is stored in `carts` under that user's id.
- Adding the same product again increases the quantity.
- The quantity cannot pass the current stock.
- Out-of-stock products cannot be added.

### US-13 Update or remove cart items

**As a** customer, **I want** to change quantities or remove a line, **so that** the cart matches what I mean to buy.

- Priority: High
- Points: 5
- Sprint: 3

Acceptance criteria:

- Increase, decrease, a typed quantity, and remove all work.
- Decrease is unavailable at quantity 1. Remove is the way to delete the line.
- A quantity above stock is reduced to stock and explained with a message.
- The cart page shows the product image, unit price, line subtotal, and an empty state.

### US-14 See a trustworthy total

**As a** customer, **I want** the cart total to come from the catalog prices, **so that** the amount cannot be edited in the browser.

- Priority: High
- Points: 3
- Sprint: 3

Acceptance criteria:

- Unit prices are read from the product document when the cart is displayed and again when the order is placed.
- The total is the sum of line subtotals after discount.
- The cart and checkout pages do not accept a posted total.

### US-15 Check out with cash on delivery

**As a** customer, **I want** to enter a delivery address and place an order without a card, **so that** I can finish the demonstration.

- Priority: High
- Points: 5
- Sprint: 3

Acceptance criteria:

- Checkout asks for customer name, contact number, address, city, state, and postal code.
- Cash on Delivery is labelled as the demonstration payment option.
- Invalid fields are explained and the order is not created.
- Stock is checked and reduced only if the whole order is saved.
- Submitting the same checkout token twice does not create a second order.
- The order stores the user id, items, total, address, payment method, date, and status.

### US-16 Receive an order confirmation

**As a** customer, **I want** a confirmation with an order ID, **so that** I can prove the order was placed.

- Priority: High
- Points: 3
- Sprint: 3

Acceptance criteria:

- The confirmation shows a unique order ID beginning with `SE`.
- It repeats the items, quantities, total, payment method, and delivery address.
- It links to My Orders and back to the shop.
- The status shown for a new cash-on-delivery order is Confirmed.

### US-17 Review my own orders

**As a** customer, **I want** a list of my orders, **so that** I can see what I bought and where it is going.

- Priority: High
- Points: 5
- Sprint: 3

Acceptance criteria:

- `/my-orders` lists only orders whose `user_id` is the signed-in customer.
- Each row shows the order ID, date, products, quantities, total, address, payment method, and status.
- Opening another customer's order id returns 404.
- A customer with no orders sees an empty state rather than an error.

## Sprint 4 tasks

These are engineering tasks, not extra shopper stories.

| ID | Task | Points |
| --- | --- | --- |
| T-18 | Selenium coverage for authentication, catalog, cart, and orders | 8 |
| T-19 | Responsive pass on the header, catalog, cart, and checkout | 3 |
| T-20 | Record the test steps and the demonstration script | 2 |
