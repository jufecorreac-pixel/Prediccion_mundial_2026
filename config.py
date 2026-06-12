import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "wc2026.db"
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY", "")
API_FOOTBALL_BASE = "https://v3.football.api-sports.io"
WC2026_LEAGUE_ID = 1  # API-Football league ID for FIFA World Cup

# Modelo
POISSON_MAX_GOALS = 7
MODEL_VERSION = "1.0"
MIN_H2H_MATCHES = 3
