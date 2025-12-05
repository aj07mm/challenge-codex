# AI Development Quiz App Backend

This project is a backend RESTful API for an AI Development Quiz App, built with FastAPI and SQLite.

## Features

- Manage quizzes with rich text questions and multiple choice options
- Track user quiz attempts and scores
- Provide contextual performance feedback
- Asynchronously send mock email notifications on quiz completion
- Retrieve user progress and aggregate statistics
- Seed data with two sample quiz categories

## Tech Stack

- Python 3
- FastAPI
- SQLAlchemy ORM
- SQLite

## Setup Instructions

1. **Install dependencies** (ensure you have Python 3.7+):

```bash
pip install fastapi uvicorn sqlalchemy pydantic
```

2. **Initialize and seed the database:**

```bash
python init_db.py
```

3. **Run the API server:**

```bash
uvicorn main:app --reload
```

4. The API documentation is available at:

```
http://localhost:8000/docs
```

## API Endpoints

- `GET /api/quizzes` - List all quizzes (summary)
- `GET /api/quizzes/{quiz_id}` - Get full quiz details (no correct answers)
- `POST /api/quizzes` - Create a new quiz
- `POST /api/attempts/start?quiz_id={quiz_id}` - Start a quiz attempt
- `POST /api/attempts/{attempt_id}/submit` - Submit quiz answers
- `GET /api/users/{user_id}/attempts` - List all attempts by user
- `GET /api/attempts/{attempt_id}` - Get detailed attempt results
- `GET /api/users/{user_id}/stats` - Get aggregate statistics for user

## Example Requests

Starting an attempt:

```bash
curl -X POST "http://localhost:8000/api/attempts/start?quiz_id=1" -H "Content-Type: application/json" -d '{"name":"Jane Doe","email":"jane.doe@example.com"}'
```

Submitting answers:

```bash
curl -X POST "http://localhost:8000/api/attempts/1/submit" -H "Content-Type: application/json" -d '{"user":{"name":"Jane Doe","email":"jane.doe@example.com"},"answers":[{"question_id":1,"selected_option_id":2},{"question_id":2,"selected_option_id":7},{"question_id":3,"selected_option_id":11},{"question_id":4,"selected_option_id":14},{"question_id":5,"selected_option_id":18}]}'
```

## Testing

Run unit tests with:

```bash
pytest tests/
```

## Notes

- The email notification is mocked asynchronously with BackgroundTasks and prints a log instead of sending real emails.
- The project uses SQLite for ease of setup; for production, consider other databases.

## License

This project is provided as-is without warranty.
