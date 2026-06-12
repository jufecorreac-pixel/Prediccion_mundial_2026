"""
Script maestro de inicialización.
Ejecutar UNA VEZ después de configurar la API key y descargar el CSV de Kaggle.

Pasos:
  1. Crea todas las tablas SQLite
  2. Inserta equipos y fixtures del Mundial 2026
  3. Carga datos históricos desde CSV (data/raw/results.csv)
  4. Calcula H2H y forma reciente desde datos históricos
  5. (Opcional) Actualiza forma reciente con API-Football si hay key configurada

Uso:
  python scripts/init_db.py
  python scripts/init_db.py --skip-api      (omite llamadas a API)
  python scripts/init_db.py --skip-csv      (omite carga de CSV)
"""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from data.database import create_tables, get_connection
from data.seed_wc2026 import seed_teams, seed_fixtures, TEAMS
from data.fetch_historical import load_historical_csv
from models.stats_engine import compute_all_h2h, compute_all_form


def clear_derived_tables():
    """Vacía las cachés derivadas para que no queden datos de fixtures viejos."""
    with get_connection() as conn:
        conn.execute("DELETE FROM h2h_stats")
        conn.execute("DELETE FROM team_form")
        conn.execute("DELETE FROM predictions")
    print("[DB] Cachés derivadas (h2h_stats, team_form, predictions) vaciadas.")


def main():
    parser = argparse.ArgumentParser(description="Inicializar base de datos del Mundial 2026")
    parser.add_argument("--skip-api", action="store_true", help="Omitir actualización de API")
    parser.add_argument("--skip-csv", action="store_true", help="Omitir carga del CSV histórico")
    args = parser.parse_args()

    print("=" * 60)
    print("  INICIALIZACIÓN - Predicción Mundial 2026")
    print("=" * 60)

    print("\n[1/5] Creando tablas SQLite...")
    create_tables()

    print("\n[2/5] Insertando equipos y fixtures del Mundial 2026...")
    seed_teams()
    seed_fixtures()

    if not args.skip_csv:
        print("\n[3/5] Cargando datos históricos desde CSV...")
        n = load_historical_csv()
        if n == 0:
            print("  ADVERTENCIA: Sin datos históricos. El modelo usará solo datos del seed.")
    else:
        print("\n[3/5] Omitiendo carga de CSV (--skip-csv).")

    print("\n[4/5] Calculando estadísticas H2H y forma reciente...")
    clear_derived_tables()
    compute_all_h2h()
    compute_all_form()

    if not args.skip_api:
        from config import API_FOOTBALL_KEY
        if API_FOOTBALL_KEY and API_FOOTBALL_KEY != "your_api_key_here":
            print("\n[5/5] Actualizando forma reciente con API-Football...")
            from data.fetch_api import update_all_teams_form
            all_teams = [t[0] for t in TEAMS]
            update_all_teams_form(all_teams)
        else:
            print("\n[5/5] API key no configurada. Omitiendo actualización de API.")
            print("  -> Edita .env y agrega: API_FOOTBALL_KEY=tu_clave")
    else:
        print("\n[5/5] Omitiendo API (--skip-api).")

    print("\n" + "=" * 60)
    print("  INICIALIZACIÓN COMPLETA")
    print("  Ahora ejecuta: python scripts/run_predictions.py")
    print("  Y luego:       streamlit run app/main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
