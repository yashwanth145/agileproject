# ShopEase sprint plan

Each sprint is planned as a two-week college iteration. Dates are not filled in, so the team can drop the plan onto the real course calendar. The review template at the bottom is blank on purpose. Fill it after the team actually demonstrates the sprint. The improvement log further down records engineering decisions made while this codebase was built. It is not a pretend customer meeting and it is not a Taiga update.

## Sprint 1 — Authentication and UI

**Goal:** A visitor can recognise ShopEase and a customer can open and close a session.

**Capacity used:** 17 points. US-01 through US-06.

| Story | Work inside the sprint |
| --- | --- |
| US-01 | Base layout, navigation, hero, category tiles, featured, best sellers, offers, footer |
| US-02 | Register form, Werkzeug hash, `users` collection |
| US-03 | Unique email index and duplicate message |
| US-04 | Login, session cookie, remember-me |
| US-05 | Same failure message for unknown email and bad password |
| US-06 | CSRF-protected logout |

**Sprint backlog tasks**

- Create the Flask app, configuration, and MongoDB connection.
- Add `.env.example` and refuse to hard-code the connection string.
- Show a setup page when Atlas is not reachable.
- Hash passwords and regenerate the session on login.

**Demo at review:** register, fail a duplicate email, log in, log out, and scroll the home page.

## Sprint 2 — Product catalog

**Goal:** A shopper can find a product without creating an account.

**Capacity used:** 21 points. US-07 through US-11.

| Story | Work inside the sprint |
| --- | --- |
| US-07 | Product grid, stock and rating display, pagination |
| US-08 | Header search and shop search |
| US-09 | Category links and min/max selling price |
| US-10 | Newest, popularity, and price sorts |
| US-11 | Detail page, quantity selector, related products |

**Sprint backlog tasks**

- Seed 25 products idempotently by SKU.
- Add indexes for category, price, date, popularity, and text search.
- Escape search text before the regular expression.
- Provide a local image fallback.

**Demo at review:** seed the database, search for NovaPhone, filter Electronics under a price cap, sort by price, and open a product.

## Sprint 3 — Cart and orders

**Goal:** A signed-in customer can buy with cash on delivery and see only their own orders.

**Capacity used:** 26 points. US-12 through US-17.

| Story | Work inside the sprint |
| --- | --- |
| US-12 | Add to cart, merge quantities, block stock overages |
| US-13 | Increase, decrease, update, remove, empty state |
| US-14 | Recompute every total from product documents |
| US-15 | Checkout form, cash on delivery, stock update, one-time checkout token |
| US-16 | Confirmation page and `SE` order ID |
| US-17 | My Orders query restricted by `user_id` |

**Sprint backlog tasks**

- Require login for cart, checkout, and orders.
- Prefer a MongoDB transaction, and roll stock back if a standalone server cannot use one.
- Snapshot the name, image, unit price, and quantity onto the order.

**Demo at review:** add NovaPhone, change the quantity, check the total, place a cash-on-delivery order, and open it from My Orders in the same account only.

## Sprint 4 — Testing and improvements

**Goal:** The earlier stories can be repeated by Selenium, and the pages hold together on a narrow screen.

**Capacity used:** 13 points. T-18 through T-20.

| Task | Work inside the sprint |
| --- | --- |
| T-18 | `tests/test_auth.py`, `test_products.py`, `test_cart.py`, `test_orders.py` |
| T-19 | Header, catalog, cart, and checkout layouts at phone width |
| T-20 | Testing document and demonstration script |

**Sprint backlog tasks**

- Use explicit waits instead of fixed sleeps inside test assertions.
- Give each test its own `selenium+...@shopease.test` user.
- Delete those users, carts, and orders after the suite.
- Restore sample stock after the suite so the demo catalog is not emptied.

**Demo at review:** run `pytest -v` on a machine that has Chrome and a working `MONGO_URI`, then show one failing case only if it is real.

## Sprint review template

Copy this block once per sprint after the demonstration. Leave the answers blank until the review happens.

```text
Sprint:
Date:
Attendees:
Sprint goal:
Stories demonstrated:
Stories not finished:
What the reviewer saw working:
What the reviewer could not try:
Defects found:
Decisions:
Next sprint change:
```

## Improvement log from implementation

These notes were written while the application was built. They are the record of decisions and fixes, not minutes of a meeting that did not happen.

| Item | What changed | Why |
| --- | --- | --- |
| Database failures | The shop shows a setup page when `MONGO_URI` is missing or Atlas cannot be reached | A missing password should not dump a stack trace during a demo |
| Login privacy | Unknown email and wrong password share one message | The invalid-login story asks for that, while registration still reports a duplicate email |
| Session fixation | Login clears the old session before storing the user | A session created before login should not continue afterward |
| Money | Selling price is computed from MRP and discount on the server | The browser is not allowed to submit the amount it wants to pay |
| Stock | The order update matches `stock >= quantity` and restores stock if the order insert fails outside a transaction | A failed checkout must not silently reduce stock |
| Duplicate orders | The checkout form carries a one-time token stored uniquely on the order | A second submit of the same form is rejected |
| Images | Remote photos fall back to `placeholder.svg` | A blocked image host should not leave a broken card |
| Newsletter | The form validates the address and does not store it | The brief asked for the UI, not another personal-data collection |
| Tests | Selenium tests skip when Atlas or Chrome is missing | A skip is not reported as a pass |
| Responsive layout | Navigation collapses under 992px and the catalog becomes a single column on a narrow phone | The same templates are used for the laptop demo and a phone-width check |
