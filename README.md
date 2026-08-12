# DevTrack

A minimal Django backend API for tracking engineering issues.

## How to Run

1. Create and activate a virtual environment.
2. Install Django:

```bash
pip install django
```

3. Start the server:

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`.

## Endpoints

- `POST /api/reporters/` creates a new reporter.
- `GET /api/reporters/` returns all reporters.
- `GET /api/reporters/?id=1` returns one reporter by ID.
- `POST /api/issues/` creates a new issue and returns a priority-based message.
- `GET /api/issues/` returns all issues.
- `GET /api/issues/?id=1` returns one issue by ID.
- `GET /api/issues/?status=open` returns issues filtered by status.

## Example Requests And Responses

### Create Reporter

Request:

```json
{
  "id": 1,
  "name": "Alice Doe",
  "email": "alice@example.com",
  "team": "backend"
}
```

Success response:

```json
{
  "id": 1,
  "name": "Alice Doe",
  "email": "alice@example.com",
  "team": "backend"
}
```

Failure response:

```json
{
  "error": "Invalid email"
}
```

### Create Issue

Request:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

Success response:

```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "message": "[URGENT] Login button not working on mobile - needs immediate attention"
}
```

Validation failure response:

```json
{
  "error": "Title cannot be empty"
}
```

Failed create requests are also saved in `issues.json` with the submitted fields plus an `error` key. Example stored record:

```json
{
  "id": 2,
  "title": "",
  "description": "Missing title",
  "status": "open",
  "priority": "high",
  "reporter_id": 1,
  "error": "Title cannot be empty"
}
```

Not found response:

```json
{
  "error": "Issue not found"
}
```

## Design Decision

The data is stored in `reporters.json` and `issues.json` instead of a database so the API stays aligned with the assignment requirement and is easy to test directly in Postman.

## Postman Evidence

Add screenshots of at least:

- one successful API request
- one failed API request
