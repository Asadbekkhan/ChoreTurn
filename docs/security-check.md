# Security and Privacy Check — Midterm

## Project-specific risk

The prototype currently has no authentication or authorization. Anyone who can reach the running service and guess or obtain a household/assignment ID may be able to read household names, roommate names, chore assignments, or mark assignments complete. This is the primary security risk for the current implementation.

## Response and scope boundary

- Use fictional names and chores for the midterm demonstration; do not enter real addresses, contact details, student numbers, or other sensitive information.
- Keep the prototype bound to localhost for the class demo; do not expose it to a public network or deploy it for real household data.
- Before a real deployment, add user authentication and household-level authorization to every read and write route, and test that users cannot access another household's records.
- The current version minimizes collected data and does not require an external service.

## Checks recorded in the repository

- API input validation rejects a missing household name, fewer than two members/chores, and duplicate member/chore names (automated tests are included; execution must be confirmed at submission time).
- API SQL statements use parameter placeholders rather than string-concatenating user values.
- The browser's assignment names are passed through `escapeHtml` before insertion into the assignment card markup.
- API routes scope household queries by the requested household ID. A cross-household isolation test has been added, but the test suite must be run in an environment with the dependencies installed before claiming it passed.
- `.env`, the local database, virtual environments, and Python caches are listed in `.gitignore`. A repository-wide secret scan remains a manual pre-submission check.

## Evidence to capture before submission

1. Run `pytest -q` and save the terminal output. Record the actual pass/fail count.
2. Run a secret scan (`git grep -n -I -E "API_KEY|PASSWORD|SECRET|TOKEN"`) and review every match. Do not treat variable names or documentation examples as proof of a leaked credential; investigate each result.
3. Verify `.env` and `choreturn.db` are ignored by Git.
4. Demonstrate that an unknown household and assignment return HTTP 404, and that two households do not receive each other's member lists.
5. Capture the running UI for setup, rotation, completion, and the reminder state.

Do not claim a check passed until it has actually been executed and observed. The current prototype is suitable for a local academic demo only, not for handling real household data.
