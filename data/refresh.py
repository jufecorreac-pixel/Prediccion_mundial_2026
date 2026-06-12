"""
Actualiza la forma reciente desde API-Football y regenera predicciones.
Ejecutar antes de cada jornada del grupo.

Uso:
  python data/refresh.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from data.seed_wc2026 import TEAMS
from data.fetch_api import update_all_teams_form
from models.stats_engine import compute_all_form
from models.predictor import predict_all_fixtures, save_prediction
from config import API_FOOTBALL_KEY


def main():
    all_teams = [t[0] for t in TEAMS]

    if API_FOOTBALL_KEY and API_FOOTBALL_KEY != "your_api_key_here":
        print("[REFRESH] Actualizando forma reciente desde API-Football...")
        update_all_teams_form(all_teams)
    else:
        print("[REFRESH] Sin API key — recalculando forma desde datos históricos...")
        compute_all_form()

    print("[REFRESH] Regenerando predicciones...")
    preds = predict_all_fixtures()
    for p in preds:
        save_prediction(p)

    print(f"[REFRESH] {len(preds)} predicciones actualizadas.")


if __name__ == "__main__":
    main()
