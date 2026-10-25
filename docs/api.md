# ChoreTurn API Contract

## POST /api/households

Creates a household.

Request:
```json
{
  "name": "My Apartment",
  "members": ["Asad", "Aziz", "John"],
  "chores": ["Kitchen", "Bathroom", "Trash"]
}
```

Success: `201 Created`

Failure: `400 Bad Request` for missing name, fewer than two members/chores, or duplicates.

## GET /api/households/{id}

Returns household, members, chores, current week, and assignments.

Failure: `404 Not Found`.

## GET /api/households/{id}/assignments

Returns current assignments.

Failure: `404 Not Found`.

## POST /api/households/{id}/rotate

Advances to the next week and creates the next assignments.

Failure: `404 Not Found`.

## POST /api/assignments/{id}/complete

Marks an assignment completed.

Failure: `404 Not Found`.
