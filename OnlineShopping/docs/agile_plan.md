# ShopEase Agile plan

ShopEase is delivered in four incremental sprints. Each sprint has a goal, a backlog slice, and a definition of done. The Taiga project is configured separately. These files are the source for that board. This repository does not call the Taiga API and does not claim that a Taiga project was updated.

## Roles

| Role | Responsibility in this project |
| --- | --- |
| Product owner | Orders the backlog and accepts a story only when the acceptance criteria pass |
| Scrum team | Designs, builds, and tests the Flask application |
| Scrum master | Keeps the sprint goal visible and records review notes |

For a college team, the same students can share these roles. The documents still name them so the board has a clear owner for each story.

## Way of working

- Stories are written as a shopper or visitor need, not as a technical task.
- Story points use the Fibonacci scale: 1, 2, 3, 5, 8.
- A story is one vertical slice that can be demonstrated.
- Work that supports the slice, such as an index or a template partial, stays inside the story. It is not a separate user story.
- Sprint 4 does not add shopper features. It proves the earlier stories and records the fixes found while testing.

## Definition of done

A story is done when all of the following are true:

1. The behaviour exists in the running Flask application, not only in a mock screen.
2. Data that must persist is read and written through MongoDB.
3. The page works on a laptop width and a phone width.
4. Server-side validation and the relevant security check are in place.
5. The acceptance criteria can be shown to another person without explaining hidden setup beyond `.env` and the seed script.
6. Automated coverage exists for the story, or the testing document explains why that check is still manual.

## Sprint goals

| Sprint | Goal | Story points |
| --- | --- | --- |
| 1 | A visitor can see the shop and create a secure session | 17 |
| 2 | A shopper can find a product and open its details | 21 |
| 3 | A customer can cart, check out with cash on delivery, and see only their orders | 26 |
| 4 | The flows above are covered by Selenium and the rough edges found in review are fixed | Testing tasks, 13 points |

The 17 user stories are listed in `user_stories.md`. Their order in the product backlog is in `product_backlog.md`. The sprint plan, review template, and implementation notes are in `sprint_plan.md`.

## Out of scope

- A real card payment gateway
- An admin catalog editor
- Email delivery for the newsletter form
- Native mobile apps
- Replacing Flask, MongoDB, or the server-rendered pages with another stack

The newsletter form validates an email address and confirms that the demonstration does not store it. That is intentional. It avoids collecting personal data the brief did not ask to persist.
