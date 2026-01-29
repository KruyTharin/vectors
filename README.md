# Vectors Learning Project

A FastAPI project for learning vector embeddings, semantic search, and CRUD operations with Qdrant.

## Features

- **FastAPI** - Modern, fast web framework for building APIs
- **FastEmbed** - Lightweight library for generating text embeddings
- **Qdrant** - Vector database for similarity search
- **CRUD Examples** - Users and Items endpoints with dependencies

## Prerequisites

- Python 3.12+
- Qdrant running locally on port 6333 (or update `.env` with your Qdrant host)

## Setup

### 1. Clone and Navigate

```bash
cd /path/to/vectors
```

### 2. Create Virtual Environment and Install Dependencies

```bash
make install
```

This will:

- Create a Python virtual environment in `venv/`
- Install all required packages from `requirements.txt`

### 3. Download the Embedding Model

**Important**: If you're behind a corporate network with SSL filtering, you need to download the model on a different network (home WiFi, mobile hotspot, etc.).

```bash
venv/bin/python3 download_model.py
```

This downloads the `BAAI/bge-small-en-v1.5` model (~67MB) and caches it locally. You only need to do this once.

### 4. Configure Environment Variables

Create a `.env` file (already included):

```bash
QDRANT_HOST=http://localhost:6333
QDRANT_API_KEY=your_api_key_here  # Optional for local development
```

### 5. Run the Development Server

```bash
make dev
```

The API will be available at: `http://127.0.0.1:8001`

## API Documentation

Once the server is running, visit the interactive API docs:

**Swagger UI**: `http://127.0.0.1:8001/docs?token=jessica`

_(Note: `?token=jessica` is required due to the global dependency in the app)_

## Available Endpoints

### Vector Embeddings

- **GET** `/vectors/` - Check if FastEmbed is ready
- **GET** `/vectors/health` - Check Qdrant connection status
- **POST** `/vectors/embed` - Generate embeddings for text

Example request:

```json
{
  "text": ["Hello world", "FastAPI is awesome"]
}
```

Example response:

```json
{
  "model": "BAAI/bge-small-en-v1.5",
  "embeddings": [
    [0.123, -0.456, ...],  // 384-dimensional vector
    [0.234, -0.567, ...]
  ],
  "count": 2
}
```

### Users CRUD

- **GET** `/users/` - List all users
- **GET** `/users/{user_id}` - Get a specific user
- **POST** `/users/` - Create a new user
- **PUT** `/users/{user_id}` - Update a user
- **DELETE** `/users/{user_id}` - Delete a user

### Items CRUD (with authentication)

- **GET** `/items/` - List all items (requires `X-Token` header)
- **GET** `/items/{item_id}` - Get a specific item
- **PUT** `/items/{item_id}` - Update an item

### Admin (Internal)

- **POST** `/admin/` - Admin endpoint (requires `X-Token` header)

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── dependencies.py      # Shared dependencies
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── vectors.py       # Vector embedding endpoints
│   │   ├── users.py         # User CRUD
│   │   └── items.py         # Item CRUD
│   └── internal/
│       ├── __init__.py
│       └── admin.py         # Admin routes
├── download_model.py        # Helper script to download FastEmbed model
├── Makefile                 # Build commands
├── requirements.txt         # Python dependencies
├── pyproject.toml          # Project metadata
└── README.md               # This file
```

## Makefile Commands

```bash
make help      # Show available commands
make venv      # Create virtual environment
make install   # Install dependencies
make dev       # Run development server
make freeze    # Update requirements.txt
make clean     # Remove venv and cache files
```

## Troubleshooting

### SSL Certificate Errors

If you get SSL errors when downloading the model, you're likely behind a corporate proxy. Run `download_model.py` on a different network (home WiFi, mobile hotspot).

### Port Already in Use

If port 8001 is busy, kill the process:

```bash
fuser -k 8001/tcp
```

### Qdrant Connection Failed

Make sure Qdrant is running on `localhost:6333` or update your `.env` file with the correct host.

## Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [FastEmbed GitHub](https://github.com/qdrant/fastembed)
- [Qdrant Documentation](https://qdrant.tech/documentation/)

## License

This is a learning project. Feel free to use and modify as needed.
