# ChoreTurn Architecture v1

## User task

A student creates a household, views the current chore assignment, completes the chore, and advances the household to the next weekly rotation.

## Structure

```text
+------------------------+
| Browser / ChoreTurn UI |
+-----------+------------+
            |
            | HTTP/JSON
            v
+------------------------+
| Flask API              |
| Household routes       |
| Assignment routes      |
+-----------+------------+
            |
            v
+------------------------+
| Domain logic           |
| Rotation algorithm     |
| Completion rules       |
+-----------+------------+
            |
            v
+------------------------+
| SQLite                 |
| Households             |
| Members                |
| Chores                 |
| Assignments            |
+------------------------+
```

## Responsibility

Browser: displays forms, assignments, reminders, completion state.

API: validates requests, calls domain operations, returns JSON.

Domain logic: contains the chore rotation rule in one place.

SQLite: persists household, member, chore, and assignment data.

## Dependency legend

An arrow means "uses/calls".

## Design decision D1

Decision: keep rotation logic in the backend/domain layer instead of calculating it in browser JavaScript.

Option A: frontend calculates assignments.

Option B: backend/domain logic calculates assignments.

Chosen: Option B.

Quality attribute: maintainability and consistency.

Benefit: one authoritative implementation of the rotation rule; easier automated testing.

Cost: the browser depends on the API for assignment state.

Reconsider if: the application becomes offline-first.

## Scope boundary

Expense splitting is outside the first version.
