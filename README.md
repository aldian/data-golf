# DataGolf API Integration

Phase 1 data extraction and structuring for DataGolf API analytics project.

## Overview

This project extracts historical golf data from the DataGolf API across 6 main sections:
1. **General Use** - Player lists, schedules, field updates
2. **Model Predictions** - Rankings, predictions, skill ratings
3. **Betting Tools** - Live odds and matchups
4. **Historical Raw Data** - Round scoring and strokes-gained
5. **Historical Odds** - Archived betting lines
6. **Historical DFS** - Fantasy points and salaries

## Setup

### Prerequisites
- Python 3.9+
- PostgreSQL (or SQLite for local development)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd data_golf/git_repo
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API key and database credentials
```

5. Initialize the database:
```bash
python scripts/init_db.py
```

## Usage

### Test API Connection
```bash
python cli.py test-api --endpoint get-player-list
```

### Run Initial Data Load
```bash
python scripts/initial_load.py
```

### Run Incremental Update
```bash
python scripts/incremental_update.py
```

## Project Structure

```
.
├── src/
│   ├── api/              # API client and endpoints
│   ├── models/           # Database models
│   ├── etl/              # ETL pipeline
│   │   ├── extractors/   # Data extraction
│   │   ├── transformers/ # Data cleaning
│   │   └── loaders/      # Database loading
│   └── utils/            # Utilities
├── scripts/              # Executable scripts
├── tests/                # Test suite
├── docs/                 # Documentation
└── migrations/           # Database migrations
```

## Documentation

See the `docs/` directory for detailed documentation:
- [API Endpoints](docs/api_endpoints.md)
- [Schema Design](docs/schema_design.md)
- [ETL Process](docs/etl_process.md)

## License

Proprietary - DWNC Project
