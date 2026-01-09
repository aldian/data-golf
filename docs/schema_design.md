# DataGolf Database Schema Design

## Overview

This document defines the database schema for storing DataGolf API data. The schema is designed to support:
- Historical data analysis
- Time-series tracking (rankings, predictions over time)
- Efficient querying for analytics
- Data integrity and referential consistency

## Database Choice

**PostgreSQL** is recommended for:
- Excellent JSON support for flexible fields
- Advanced indexing capabilities
- Time-series data handling
- Strong data integrity constraints
- Scalability for large datasets

## Entity Relationship Diagram

```mermaid
erDiagram
    PLAYERS ||--o{ ROUNDS : plays
    PLAYERS ||--o{ RANKINGS : has
    PLAYERS ||--o{ PREDICTIONS : has
    PLAYERS ||--o{ PLAYER_SKILLS : has
    PLAYERS ||--o{ DFS_DATA : has
    
    TOURNAMENTS ||--o{ ROUNDS : contains
    TOURNAMENTS ||--o{ PREDICTIONS : for
    TOURNAMENTS ||--o{ ODDS : has
    TOURNAMENTS ||--o{ DFS_DATA : has
    TOURNAMENTS }o--|| COURSES : "played at"
    
    ROUNDS ||--|| STROKES_GAINED : has
    ROUNDS ||--|| TRADITIONAL_STATS : has
    
    TOURNAMENTS ||--o{ MATCHUP_ODDS : has
    
    PLAYERS {
        int dg_id PK
        string player_name
        string country
        string country_code
        boolean amateur
        timestamp created_at
        timestamp updated_at
    }
    
    COURSES {
        int course_id PK
        string course_name
        string location
        float latitude
        float longitude
        int par
        timestamp created_at
        timestamp updated_at
    }
    
    TOURNAMENTS {
        int event_id PK
        string event_name
        int calendar_year
        string tour
        int course_id FK
        date start_date
        date end_date
        timestamp created_at
        timestamp updated_at
    }
    
    ROUNDS {
        bigint id PK
        int dg_id FK
        int event_id FK
        int round_num
        int course_num
        int round_score
        int total_score
        string finish_position
        timestamp tee_time
        timestamp created_at
    }
    
    STROKES_GAINED {
        bigint round_id PK_FK
        float sg_ott
        float sg_app
        float sg_arg
        float sg_putt
        float sg_total
        float sg_bs
        timestamp created_at
    }
    
    TRADITIONAL_STATS {
        bigint round_id PK_FK
        float driving_dist
        float driving_acc
        float gir
        float scrambling
        int putts_per_round
        timestamp created_at
    }
    
    RANKINGS {
        bigint id PK
        int dg_id FK
        int dg_rank
        float dg_skill_estimate
        int owgr_rank
        string primary_tour
        date ranking_date
        timestamp created_at
    }
    
    PREDICTIONS {
        bigint id PK
        int dg_id FK
        int event_id FK
        string prediction_type
        float win_prob
        float top_5_prob
        float top_10_prob
        float top_20_prob
        float make_cut_prob
        float baseline_history_fit
        timestamp prediction_time
        timestamp created_at
    }
    
    PLAYER_SKILLS {
        bigint id PK
        int dg_id FK
        int event_id FK
        float sg_ott
        float sg_app
        float sg_arg
        float sg_putt
        float sg_total
        date skill_date
        timestamp created_at
    }
    
    ODDS {
        bigint id PK
        int event_id FK
        int dg_id FK
        string market_type
        string sportsbook
        float opening_odds
        float closing_odds
        string odds_format
        timestamp odds_timestamp
        timestamp created_at
    }
    
    MATCHUP_ODDS {
        bigint id PK
        int event_id FK
        string matchup_id
        string matchup_type
        jsonb players
        string sportsbook
        jsonb opening_odds
        jsonb closing_odds
        int round_num
        timestamp odds_timestamp
        timestamp created_at
    }
    
    DFS_DATA {
        bigint id PK
        int dg_id FK
        int event_id FK
        int dk_salary
        float dk_points
        float dk_ownership
        int fd_salary
        float fd_points
        float fd_ownership
        string finish_position
        timestamp created_at
    }
```

## Table Definitions

### Core Entities

#### `players`
Stores player master data.

```sql
CREATE TABLE players (
    dg_id INTEGER PRIMARY KEY,
    player_name VARCHAR(255) NOT NULL,
    country VARCHAR(100),
    country_code VARCHAR(3),
    amateur BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_players_name ON players(player_name);
CREATE INDEX idx_players_country ON players(country);
```

#### `courses`
Stores golf course information.

```sql
CREATE TABLE courses (
    course_id INTEGER PRIMARY KEY,
    course_name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    par INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_courses_name ON courses(course_name);
CREATE INDEX idx_courses_location ON courses(location);
```

#### `tournaments`
Stores tournament/event information.

```sql
CREATE TABLE tournaments (
    event_id INTEGER PRIMARY KEY,
    event_name VARCHAR(255) NOT NULL,
    calendar_year INTEGER NOT NULL,
    tour VARCHAR(50) NOT NULL,
    course_id INTEGER REFERENCES courses(course_id),
    start_date DATE,
    end_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tournaments_year ON tournaments(calendar_year);
CREATE INDEX idx_tournaments_tour ON tournaments(tour);
CREATE INDEX idx_tournaments_dates ON tournaments(start_date, end_date);
```

### Performance Data

#### `rounds`
Stores round-level scoring data.

```sql
CREATE TABLE rounds (
    id BIGSERIAL PRIMARY KEY,
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    event_id INTEGER NOT NULL REFERENCES tournaments(event_id),
    round_num INTEGER NOT NULL CHECK (round_num BETWEEN 1 AND 4),
    course_num INTEGER,
    round_score INTEGER,
    total_score INTEGER,
    finish_position VARCHAR(20),
    tee_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(dg_id, event_id, round_num)
);

CREATE INDEX idx_rounds_player ON rounds(dg_id);
CREATE INDEX idx_rounds_event ON rounds(event_id);
CREATE INDEX idx_rounds_player_event ON rounds(dg_id, event_id);
```

#### `strokes_gained`
Stores strokes-gained statistics per round.

```sql
CREATE TABLE strokes_gained (
    round_id BIGINT PRIMARY KEY REFERENCES rounds(id) ON DELETE CASCADE,
    sg_ott DECIMAL(5, 2),
    sg_app DECIMAL(5, 2),
    sg_arg DECIMAL(5, 2),
    sg_putt DECIMAL(5, 2),
    sg_total DECIMAL(5, 2),
    sg_bs DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### `traditional_stats`
Stores traditional golf statistics per round.

```sql
CREATE TABLE traditional_stats (
    round_id BIGINT PRIMARY KEY REFERENCES rounds(id) ON DELETE CASCADE,
    driving_dist DECIMAL(5, 1),
    driving_acc DECIMAL(5, 2),
    gir DECIMAL(5, 2),
    scrambling DECIMAL(5, 2),
    putts_per_round INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Predictions & Rankings

#### `rankings`
Stores DataGolf rankings over time.

```sql
CREATE TABLE rankings (
    id BIGSERIAL PRIMARY KEY,
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    dg_rank INTEGER NOT NULL,
    dg_skill_estimate DECIMAL(6, 3),
    owgr_rank INTEGER,
    primary_tour VARCHAR(50),
    ranking_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(dg_id, ranking_date)
);

CREATE INDEX idx_rankings_player ON rankings(dg_id);
CREATE INDEX idx_rankings_date ON rankings(ranking_date);
CREATE INDEX idx_rankings_rank ON rankings(dg_rank);
```

#### `predictions`
Stores pre-tournament and live predictions.

```sql
CREATE TABLE predictions (
    id BIGSERIAL PRIMARY KEY,
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    event_id INTEGER NOT NULL REFERENCES tournaments(event_id),
    prediction_type VARCHAR(20) NOT NULL CHECK (prediction_type IN ('pre_tournament', 'live')),
    win_prob DECIMAL(6, 4),
    top_5_prob DECIMAL(6, 4),
    top_10_prob DECIMAL(6, 4),
    top_20_prob DECIMAL(6, 4),
    make_cut_prob DECIMAL(6, 4),
    baseline_history_fit DECIMAL(6, 4),
    prediction_time TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(dg_id, event_id, prediction_type, prediction_time)
);

CREATE INDEX idx_predictions_player ON predictions(dg_id);
CREATE INDEX idx_predictions_event ON predictions(event_id);
CREATE INDEX idx_predictions_type ON predictions(prediction_type);
CREATE INDEX idx_predictions_time ON predictions(prediction_time);
```

#### `player_skills`
Stores player skill decompositions over time.

```sql
CREATE TABLE player_skills (
    id BIGSERIAL PRIMARY KEY,
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    event_id INTEGER REFERENCES tournaments(event_id),
    sg_ott DECIMAL(5, 2),
    sg_app DECIMAL(5, 2),
    sg_arg DECIMAL(5, 2),
    sg_putt DECIMAL(5, 2),
    sg_total DECIMAL(5, 2),
    skill_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(dg_id, event_id, skill_date)
);

CREATE INDEX idx_player_skills_player ON player_skills(dg_id);
CREATE INDEX idx_player_skills_date ON player_skills(skill_date);
```

### Betting & DFS Data

#### `odds`
Stores historical outright betting odds.

```sql
CREATE TABLE odds (
    id BIGSERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES tournaments(event_id),
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    market_type VARCHAR(20) NOT NULL,
    sportsbook VARCHAR(50) NOT NULL,
    opening_odds DECIMAL(8, 2),
    closing_odds DECIMAL(8, 2),
    odds_format VARCHAR(20),
    odds_timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_odds_event ON odds(event_id);
CREATE INDEX idx_odds_player ON odds(dg_id);
CREATE INDEX idx_odds_market ON odds(market_type);
CREATE INDEX idx_odds_sportsbook ON odds(sportsbook);
```

#### `matchup_odds`
Stores matchup and 3-ball betting odds.

```sql
CREATE TABLE matchup_odds (
    id BIGSERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES tournaments(event_id),
    matchup_id VARCHAR(100) NOT NULL,
    matchup_type VARCHAR(20) NOT NULL CHECK (matchup_type IN ('h2h', '3ball')),
    players JSONB NOT NULL,
    sportsbook VARCHAR(50) NOT NULL,
    opening_odds JSONB,
    closing_odds JSONB,
    round_num INTEGER,
    odds_timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_matchup_odds_event ON matchup_odds(event_id);
CREATE INDEX idx_matchup_odds_type ON matchup_odds(matchup_type);
CREATE INDEX idx_matchup_odds_players ON matchup_odds USING GIN (players);
```

#### `dfs_data`
Stores DFS (DraftKings, FanDuel) data.

```sql
CREATE TABLE dfs_data (
    id BIGSERIAL PRIMARY KEY,
    dg_id INTEGER NOT NULL REFERENCES players(dg_id),
    event_id INTEGER NOT NULL REFERENCES tournaments(event_id),
    dk_salary INTEGER,
    dk_points DECIMAL(6, 2),
    dk_ownership DECIMAL(5, 2),
    fd_salary INTEGER,
    fd_points DECIMAL(6, 2),
    fd_ownership DECIMAL(5, 2),
    finish_position VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(dg_id, event_id)
);

CREATE INDEX idx_dfs_data_player ON dfs_data(dg_id);
CREATE INDEX idx_dfs_data_event ON dfs_data(event_id);
```

## Data Integrity Rules

### Foreign Key Constraints
- All player references use `dg_id` from `players` table
- All tournament references use `event_id` from `tournaments` table
- All course references use `course_id` from `courses` table
- Strokes-gained and traditional stats reference `rounds` with CASCADE delete

### Unique Constraints
- One player per `dg_id`
- One round per player/event/round_num combination
- One ranking per player/date combination
- One DFS entry per player/event combination

### Check Constraints
- Round numbers must be 1-4
- Prediction types must be 'pre_tournament' or 'live'
- Matchup types must be 'h2h' or '3ball'

## Indexing Strategy

### Primary Indexes
- All primary keys have automatic indexes
- Foreign keys have explicit indexes for join performance

### Query Optimization Indexes
- Player name for search queries
- Tournament dates for time-range queries
- Rankings by date for time-series analysis
- Predictions by type and time for filtering

### Composite Indexes
- `(dg_id, event_id)` on rounds for player-tournament queries
- `(dg_id, ranking_date)` on rankings for player history

## Data Volume Estimates

Based on API data retrieved:
- **Players**: ~3,400 players
- **Tournaments**: ~38 events/year × multiple years
- **Rounds**: ~150 players × 4 rounds × 38 events/year = ~23,000 rounds/year
- **Rankings**: 500 players × weekly updates = ~26,000 records/year
- **Predictions**: Similar to rounds, multiple snapshots per tournament
- **Odds**: Variable, depends on sportsbooks and markets
- **DFS**: ~150 players × 38 events/year = ~5,700 records/year

**Total estimated size**: 100K-500K records/year depending on historical depth

## Migration Strategy

1. Create tables in dependency order (players, courses, tournaments first)
2. Add foreign key constraints after data load
3. Create indexes after initial data load for performance
4. Use Alembic for version control of schema changes

## Next Steps

1. Implement SQLAlchemy ORM models matching this schema
2. Create Alembic migration scripts
3. Build ETL loaders with upsert logic
4. Add data validation rules
5. Implement archival/partitioning strategy for old data
