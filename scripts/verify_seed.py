"""Verificación rápida de los datos semilla oficiales."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from data.database import get_connection

with get_connection() as conn:
    print("--- Grupo A, Jornada 1 ---")
    for r in conn.execute(
        "SELECT match_date, team_a, team_b, venue, city "
        "FROM wc2026_fixtures WHERE group_name='A' AND match_day=1"
    ):
        print(" ", dict(r))

    n = conn.execute(
        "SELECT COUNT(*) FROM historical_matches "
        "WHERE team_a='Sudáfrica' OR team_b='Sudáfrica'"
    ).fetchone()[0]
    print(f"\nPartidos históricos de Sudáfrica: {n}")

    print("\n--- H2H México vs Sudáfrica (últimos 5) ---")
    for r in conn.execute(
        "SELECT match_date, team_a, team_b, score_a, score_b, tournament "
        "FROM historical_matches "
        "WHERE (team_a='México' AND team_b='Sudáfrica') "
        "   OR (team_a='Sudáfrica' AND team_b='México') "
        "ORDER BY match_date DESC LIMIT 5"
    ):
        print(" ", dict(r))

    total_fix = conn.execute("SELECT COUNT(*) FROM wc2026_fixtures").fetchone()[0]
    total_teams = conn.execute("SELECT COUNT(*) FROM teams").fetchone()[0]
    print(f"\nTotal fixtures: {total_fix} | Total equipos: {total_teams}")

    # Verificar que todos los equipos de los fixtures existen en teams
    orphans = conn.execute(
        "SELECT DISTINCT t FROM ("
        "  SELECT team_a AS t FROM wc2026_fixtures "
        "  UNION SELECT team_b FROM wc2026_fixtures"
        ") WHERE t NOT IN (SELECT name FROM teams)"
    ).fetchall()
    if orphans:
        print("EQUIPOS HUÉRFANOS (en fixtures pero no en teams):", [o[0] for o in orphans])
    else:
        print("OK: todos los equipos de los fixtures existen en la tabla teams.")
