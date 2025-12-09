# CRE Data Platform

A FastAPI-based platform for ingesting, processing, and serving Commercial Real Estate (CRE) loan data.  
This project is designed to handle data from various sources, including local files, APIs, and message queues, and provides RESTful endpoints for interacting with lenders and loans.

## Features

- FastAPI backend for high-performance APIs
- SQLAlchemy ORM for database management
- Asynchronous data ingestion via `StreamIngestor`
- Modular ETL pipeline (Extract, Transform, Load)
- Environment-based configuration using Pydantic
- Health check and lifecycle event hooks
- Logging and metrics support

## Requirements

- Python 3.8+
- See [`app/requirements.txt`](app/requirements.txt) for dependencies:
  - fastapi
  - uvicorn
  - sqlalchemy
  - psycopg2-binary
  - pydantic
  - pydantic-settings
  - python-dotenv

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/cre-data-platform.git
   cd cre-data-platform
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r app/requirements.txt
   ```

4. **Configure environment variables**
   - Copy `.env.example` to `.env` and update values as needed.

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Access the API**
   - Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.
   - Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## Project Structure

```
app/
  api/            # API routers and endpoints
  core/           # Configuration and logging
  db/             # Database models and session
  etl/            # ETL pipeline and ingestion logic
  main.py         # Application entry point
  requirements.txt
```

## Usage

- **Ingest Data:** Use the `StreamIngestor` class in [`app/etl/ingest_stream.py`](app/etl/ingest_stream.py) to ingest data from files or APIs.
- **Database:** Models are defined in [`app/db/models.py`](app/db/models.py) and managed via SQLAlchemy.
- **API Endpoints:** Interact with lenders and loans via `/api/lenders`, `/api/loans`, etc.

## Development

- Use the provided `.env` file for configuration.
- Add new routers in `app/api/` and include them in `main.py`.
- Extend ETL logic in `app/etl/`.

## License

MIT License

---

*For questions or contributions, please open an issue or submit a pull request.*