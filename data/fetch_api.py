"""
Cliente para API-Football (v3) via RapidAPI.
Obtiene forma reciente de los últimos 10 partidos por equipo y rankings.
Tier gratuito: 100 requests/día.
"""
import sys
import time
import json
import requests
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import API_FOOTBALL_KEY, API_FOOTBALL_BASE
from data.database import get_connection

HEADERS = {
    "x-rapidapi-host": "v3.football.api-sports.io",
    "x-rapidapi-key": API_FOOTBALL_KEY,
}

# IDs de equipos en API-Football para las 48 selecciones del Mundial 2026
# (IDs oficiales de API-Football)
TEAM_API_IDS = {
    "Argentina":       26,
    "Francia":         2,
    "España":          9,
    "Inglaterra":      10,
    "Brasil":          6,
    "Portugal":        27,
    "Bélgica":         1,
    "Países Bajos":    5,
    "Alemania":        25,
    "Italia":          3,
    "Colombia":        31,
    "Estados Unidos":  11,
    "México":          16,
    "Croacia":         3819,
    "Uruguay":         7,
    "Japón":           42,
    "Marruecos":       52,
    "Senegal":         66,
    "Ecuador":         130,
    "Canadá":          108,
    "Corea del Sur":   48,
    "Australia":       25,
    "Irán":            44,
    "Arabia Saudita":  36,
    "Ghana":           57,
    "Nigeria":         54,
    "Camerún":         28,
    "Egipto":          56,
    "Costa de Marfil": 39,
    "Suiza":           15,
    "Austria":         775,
    "Dinamarca":       21,
    "Polonia":         24,
    "Suecia":          23,
    "Turquía":         777,
    "Serbia":          776,
    "Ucrania":         772,
    "Rumania":         774,
    "Hungría":         769,
    "Eslovaquia":      773,
    "Costa Rica":      104,
    "Panamá":          78,
    "Honduras":        106,
    "Venezuela":       39,
    "Paraguay":        34,
    "Bolivia":         135,
    "Nueva Zelanda":   144,
    "Argelia":         64,
    "Chile":           7,
    "Kenia":           59,
}


def _get(endpoint: str, params: dict = None) -> dict | None:
    if not API_FOOTBALL_KEY or API_FOOTBALL_KEY == "your_api_key_here":
        print("[API] API key no configurada. Omitiendo llamada a API.")
        return None
    url = f"{API_FOOTBALL_BASE}{endpoint}"
    try:
        resp = requests.get(url, headers=HEADERS, params=params or {}, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if data.get("errors"):
            print(f"[API] Error en {endpoint}: {data['errors']}")
            return None
        return data
    except requests.RequestException as e:
        print(f"[API] Request falló {endpoint}: {e}")
        return None


def fetch_team_last_matches(team_name: str, n: int = 10) -> list[dict]:
    api_id = TEAM_API_IDS.get(team_name)
    if not api_id:
        return []
    data = _get("/fixtures", {"team": api_id, "last": n, "status": "FT"})
    if not data:
        return []
    return data.get("response", [])


def _parse_form_from_api(fixtures: list[dict], team_name: str, n: int) -> dict:
    w = d = l = gf = ga = cs = 0
    for fix in fixtures[:n]:
        teams = fix.get("teams", {})
        goals = fix.get("goals", {})
        home_name = teams.get("home", {}).get("name", "")
        away_name = teams.get("away", {}).get("name", "")
        home_goals = goals.get("home", 0) or 0
        away_goals = goals.get("away", 0) or 0

        # Normalizar nombre del equipo para comparar
        is_home = home_name == team_name or TEAM_API_IDS.get(team_name) == teams.get("home", {}).get("id")

        if is_home:
            my_goals, opp_goals = home_goals, away_goals
        else:
            my_goals, opp_goals = away_goals, home_goals

        gf += my_goals
        ga += opp_goals
        if opp_goals == 0:
            cs += 1
        if my_goals > opp_goals:
            w += 1
        elif my_goals == opp_goals:
            d += 1
        else:
            l += 1

    total = w + d + l
    win_pct = w / total if total > 0 else 0
    return {
        "w": w, "d": d, "l": l,
        "gf": round(gf / n, 2) if n > 0 else 0,
        "ga": round(ga / n, 2) if n > 0 else 0,
        "cs": cs,
        "win_pct": round(win_pct, 3),
    }


def update_team_form(team_name: str):
    fixtures = fetch_team_last_matches(team_name, n=10)
    if not fixtures:
        return

    f5 = _parse_form_from_api(fixtures, team_name, 5)
    f10 = _parse_form_from_api(fixtures, team_name, 10)

    with get_connection() as conn:
        conn.execute(
            """INSERT INTO team_form
               (team, last5_w, last5_d, last5_l, last5_gf, last5_ga,
                last10_w, last10_d, last10_l, last10_gf, last10_ga,
                clean_sheets_5, win_pct_10)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(team) DO UPDATE SET
                 last5_w=excluded.last5_w, last5_d=excluded.last5_d,
                 last5_l=excluded.last5_l, last5_gf=excluded.last5_gf,
                 last5_ga=excluded.last5_ga, last10_w=excluded.last10_w,
                 last10_d=excluded.last10_d, last10_l=excluded.last10_l,
                 last10_gf=excluded.last10_gf, last10_ga=excluded.last10_ga,
                 clean_sheets_5=excluded.clean_sheets_5,
                 win_pct_10=excluded.win_pct_10""",
            (team_name, f5["w"], f5["d"], f5["l"], f5["gf"], f5["ga"],
             f10["w"], f10["d"], f10["l"], f10["gf"], f10["ga"],
             f5["cs"], f10["win_pct"])
        )
    print(f"[API] Forma actualizada: {team_name} | W5={f5['w']} D5={f5['d']} L5={f5['l']}")


def update_all_teams_form(teams: list[str], delay: float = 1.2):
    """Actualiza la forma reciente de todos los equipos. Respeta rate limit."""
    for i, team in enumerate(teams):
        print(f"[API] ({i+1}/{len(teams)}) {team}")
        update_team_form(team)
        time.sleep(delay)
    print("[API] Forma de todos los equipos actualizada.")


# NOTA: TEAM_API_IDS está desactualizado tras el sorteo oficial (faltan los
# equipos nuevos: Sudáfrica, Chequia, Catar, etc.). Corregir cuando se
# implemente la fase de integración con la API.

if __name__ == "__main__":
    from data.seed_wc2026 import TEAMS
    all_team_names = [t[0] for t in TEAMS]
    update_all_teams_form(all_team_names)
