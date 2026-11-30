# TaskFlow API

## About
TaskFlow is a REST API designed to help teams organize, assign, and manage tasks.

## Tech Stack
- Python 3.14
- FastAPI
- Uvicorn
- uv

## Requirements
- Git
- Python 3.14
- uv

## Installation
Run the following commands in your terminal:

```bash
git clone <https://github.com/shaurma314/taskflow-api>
cd taskflow-api
uv sync
```

## Running the Application
```bash
uv run uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check API status |