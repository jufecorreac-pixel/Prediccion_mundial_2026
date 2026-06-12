import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import DB_PATH

DDL = """
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    country_code TEXT,
    confederation TEXT,
    fifa_ranking INTEGER,
    elo_rating REAL,
    market_value_m REAL,
    avg_age REAL,
    wc_appearances INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS wc2026_fixtures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_name TEXT NOT NULL,
    match_day INTEGER NOT NULL,
    team_a TEXT NOT NULL,
    team_b TEXT NOT NULL,
    match_date TEXT,
    venue TEXT,
    city TEXT,
    result_a INTEGER,
    result_b INTEGER
);

CREATE TABLE IF NOT EXISTS historical_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    match_date TEXT,
    team_a TEXT NOT NULL,
    team_b TEXT NOT NULL,
    score_a INTEGER,
    score_b INTEGER,
    tournament TEXT,
    city TEXT,
    country TEXT,
    neutral INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS team_form (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team TEXT NOT NULL UNIQUE,
    last5_w INTEGER DEFAULT 0,
    last5_d INTEGER DEFAULT 0,
    last5_l INTEGER DEFAULT 0,
    last5_gf REAL DEFAULT 0,
    last5_ga REAL DEFAULT 0,
    last10_w INTEGER DEFAULT 0,
    last10_d INTEGER DEFAULT 0,
    last10_l INTEGER DEFAULT 0,
    last10_gf REAL DEFAULT 0,
    last10_ga REAL DEFAULT 0,
    clean_sheets_5 INTEGER DEFAULT 0,
    win_pct_10 REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS h2h_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_a TEXT NOT NULL,
    team_b TEXT NOT NULL,
    total_matches INTEGER DEFAULT 0,
    wins_a INTEGER DEFAULT 0,
    wins_b INTEGER DEFAULT 0,
    draws INTEGER DEFAULT 0,
    goals_a INTEGER DEFAULT 0,
    goals_b INTEGER DEFAULT 0,
    last5_results TEXT,
    UNIQUE(team_a, team_b)
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fixture_id INTEGER NOT NULL,
    prob_win_a REAL,
    prob_draw REAL,
    prob_win_b REAL,
    pred_score_a INTEGER,
    pred_score_b INTEGER,
    confidence REAL,
    over_2_5_prob REAL,
    btts_prob REAL,
    clean_sheet_a_prob REAL,
    clean_sheet_b_prob REAL,
    lambda_a REAL,
    lambda_b REAL,
    model_version TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    UNIQUE(fixture_id)
);
"""


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    with get_connection() as conn:
        conn.executescript(DDL)
    print(f"[DB] Tablas creadas en {DB_PATH}")
