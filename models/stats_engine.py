"""
Motor de estadísticas: calcula H2H, forma reciente e historial en Mundiales
a partir de los datos en historical_matches y los guarda en las tablas de caché.
"""
import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from data.database import get_connection


# ---------------------------------------------------------------------------
# H2H
# ---------------------------------------------------------------------------

def calculate_h2h(team_a: str, team_b: str) -> dict:
    """Devuelve estadísticas head-to-head entre dos equipos desde historical_matches."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT score_a, score_b, match_date, tournament
               FROM historical_matches
               WHERE (team_a=? AND team_b=?) OR (team_a=? AND team_b=?)
               ORDER BY match_date DESC""",
            (team_a, team_b, team_b, team_a)
        ).fetchall()

    total = len(rows)
    wins_a = wins_b = draws = goals_a = goals_b = 0
    last5 = []

    for row in rows:
        # Determinar si team_a fue local o visitante en este registro
        with get_connection() as conn:
            r = conn.execute(
                """SELECT team_a FROM historical_matches
                   WHERE match_date=? AND score_a=? AND score_b=?
                   AND ((team_a=? AND team_b=?) OR (team_a=? AND team_b=?))
                   LIMIT 1""",
                (row["match_date"], row["score_a"], row["score_b"],
                 team_a, team_b, team_b, team_a)
            ).fetchone()
            stored_team_a = r["team_a"] if r else team_a

        if stored_team_a == team_a:
            ga, gb = row["score_a"], row["score_b"]
        else:
            ga, gb = row["score_b"], row["score_a"]

        goals_a += ga
        goals_b += gb
        if ga > gb:
            wins_a += 1
            result = "W"
        elif gb > ga:
            wins_b += 1
            result = "L"
        else:
            draws += 1
            result = "D"

        if len(last5) < 5:
            last5.append(f"{ga}-{gb}({result})")

    return {
        "total_matches": total,
        "wins_a": wins_a,
        "wins_b": wins_b,
        "draws": draws,
        "goals_a": goals_a,
        "goals_b": goals_b,
        "last5_results": json.dumps(last5),
    }


def get_h2h_cached(team_a: str, team_b: str) -> dict:
    """Devuelve H2H desde caché. Siempre usa el orden canónico (a < b)."""
    ta, tb = (team_a, team_b) if team_a < team_b else (team_b, team_a)
    swapped = ta != team_a

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM h2h_stats WHERE team_a=? AND team_b=?", (ta, tb)
        ).fetchone()

    if not row:
        return {"total_matches": 0, "wins_a": 0, "wins_b": 0, "draws": 0,
                "goals_a": 0, "goals_b": 0, "last5_results": "[]"}

    d = dict(row)
    if swapped:
        d["wins_a"], d["wins_b"] = d["wins_b"], d["wins_a"]
        d["goals_a"], d["goals_b"] = d["goals_b"], d["goals_a"]
    return d


def compute_all_h2h():
    """Precalcula H2H para todos los pares en los fixtures del Mundial 2026."""
    with get_connection() as conn:
        fixtures = conn.execute(
            "SELECT DISTINCT team_a, team_b FROM wc2026_fixtures"
        ).fetchall()

    count = 0
    for fix in fixtures:
        ta, tb = fix["team_a"], fix["team_b"]
        canon_a, canon_b = (ta, tb) if ta < tb else (tb, ta)
        stats = calculate_h2h(canon_a, canon_b)

        with get_connection() as conn:
            conn.execute(
                """INSERT INTO h2h_stats
                   (team_a, team_b, total_matches, wins_a, wins_b, draws,
                    goals_a, goals_b, last5_results)
                   VALUES (?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(team_a, team_b) DO UPDATE SET
                     total_matches=excluded.total_matches,
                     wins_a=excluded.wins_a, wins_b=excluded.wins_b,
                     draws=excluded.draws, goals_a=excluded.goals_a,
                     goals_b=excluded.goals_b,
                     last5_results=excluded.last5_results""",
                (canon_a, canon_b, stats["total_matches"], stats["wins_a"],
                 stats["wins_b"], stats["draws"], stats["goals_a"],
                 stats["goals_b"], stats["last5_results"])
            )
        count += 1

    print(f"[STATS] H2H calculado para {count} pares de partidos.")


# ---------------------------------------------------------------------------
# Forma reciente (desde datos históricos)
# ---------------------------------------------------------------------------

def calculate_form(team: str, n: int = 10) -> dict:
    """Calcula forma de los últimos n partidos de un equipo desde historical_matches."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT team_a, team_b, score_a, score_b FROM historical_matches
               WHERE team_a=? OR team_b=?
               ORDER BY match_date DESC LIMIT ?""",
            (team, team, n)
        ).fetchall()

    w = d = l = gf = ga = cs = 0
    for row in rows:
        if row["team_a"] == team:
            my_g, opp_g = row["score_a"], row["score_b"]
        else:
            my_g, opp_g = row["score_b"], row["score_a"]
        gf += my_g
        ga += opp_g
        if opp_g == 0:
            cs += 1
        if my_g > opp_g:
            w += 1
        elif my_g == opp_g:
            d += 1
        else:
            l += 1

    total = w + d + l
    return {
        "w": w, "d": d, "l": l,
        "gf_avg": round(gf / total, 2) if total > 0 else 1.0,
        "ga_avg": round(ga / total, 2) if total > 0 else 1.0,
        "clean_sheets": cs,
        "win_pct": round(w / total, 3) if total > 0 else 0.33,
    }


def compute_all_form():
    """Calcula y guarda la forma reciente de todos los equipos en los fixtures."""
    with get_connection() as conn:
        teams = conn.execute(
            """SELECT DISTINCT team_a AS t FROM wc2026_fixtures
               UNION SELECT DISTINCT team_b FROM wc2026_fixtures"""
        ).fetchall()

    count = 0
    for row in teams:
        team = row["t"]
        f5 = calculate_form(team, 5)
        f10 = calculate_form(team, 10)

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
                (team, f5["w"], f5["d"], f5["l"], f5["gf_avg"], f5["ga_avg"],
                 f10["w"], f10["d"], f10["l"], f10["gf_avg"], f10["ga_avg"],
                 f5["clean_sheets"], f10["win_pct"])
            )
        count += 1

    print(f"[STATS] Forma reciente calculada para {count} equipos.")


def get_form(team: str) -> dict:
    """Devuelve forma reciente desde caché."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM team_form WHERE team=?", (team,)
        ).fetchone()
    if not row:
        return {
            "last5_w": 0, "last5_d": 0, "last5_l": 0,
            "last5_gf": 1.2, "last5_ga": 1.2,
            "last10_w": 0, "last10_d": 0, "last10_l": 0,
            "last10_gf": 1.2, "last10_ga": 1.2,
            "clean_sheets_5": 1, "win_pct_10": 0.33,
        }
    return dict(row)


def get_team_info(team: str) -> dict:
    """Devuelve información del equipo desde la tabla teams."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM teams WHERE name=?", (team,)
        ).fetchone()
    if not row:
        return {
            "fifa_ranking": 50, "elo_rating": 1750,
            "market_value_m": 150, "avg_age": 27.0, "wc_appearances": 3,
            "confederation": "UEFA",
        }
    return dict(row)


def get_wc_history(team: str) -> dict:
    """Estadísticas del equipo en Copas del Mundo históricas."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT score_a, score_b, team_a, team_b FROM historical_matches
               WHERE tournament LIKE '%World Cup%'
               AND (team_a=? OR team_b=?)""",
            (team, team)
        ).fetchall()

    w = d = l = gf = ga = 0
    for row in rows:
        if row["team_a"] == team:
            mg, og = row["score_a"], row["score_b"]
        else:
            mg, og = row["score_b"], row["score_a"]
        gf += mg
        ga += og
        if mg > og:
            w += 1
        elif mg == og:
            d += 1
        else:
            l += 1

    total = w + d + l
    return {
        "wc_matches": total,
        "wc_wins": w,
        "wc_draws": d,
        "wc_losses": l,
        "wc_gf": gf,
        "wc_ga": ga,
        "wc_win_pct": round(w / total, 3) if total > 0 else 0.0,
    }


def get_recent_match_details(team: str, n: int = 5) -> list[dict]:
    """Devuelve los últimos n partidos de un equipo para mostrar en UI."""
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT match_date, team_a, team_b, score_a, score_b, tournament
               FROM historical_matches
               WHERE team_a=? OR team_b=?
               ORDER BY match_date DESC LIMIT ?""",
            (team, team, n)
        ).fetchall()
    result = []
    for row in rows:
        r = dict(row)
        if r["team_a"] == team:
            r["my_score"] = r["score_a"]
            r["opp_score"] = r["score_b"]
            r["opponent"] = r["team_b"]
        else:
            r["my_score"] = r["score_b"]
            r["opp_score"] = r["score_a"]
            r["opponent"] = r["team_a"]
        if r["my_score"] > r["opp_score"]:
            r["result"] = "V"
        elif r["my_score"] == r["opp_score"]:
            r["result"] = "E"
        else:
            r["result"] = "D"
        result.append(r)
    return result
