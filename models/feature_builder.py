"""
Constructor de feature vectors para el modelo predictivo.
Consolida todas las variables del análisis para un partido dado.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from models.stats_engine import get_h2h_cached, get_form, get_team_info, get_wc_history


def build_features(team_a: str, team_b: str) -> dict:
    """
    Construye el vector de features para un partido.
    Devuelve un diccionario con todas las variables del modelo.
    """
    info_a = get_team_info(team_a)
    info_b = get_team_info(team_b)
    form_a = get_form(team_a)
    form_b = get_form(team_b)
    h2h = get_h2h_cached(team_a, team_b)
    wc_a = get_wc_history(team_a)
    wc_b = get_wc_history(team_b)

    # --- Rankings y fortaleza ---
    rank_a = info_a.get("fifa_ranking", 50) or 50
    rank_b = info_b.get("fifa_ranking", 50) or 50
    elo_a = info_a.get("elo_rating", 1750) or 1750
    elo_b = info_b.get("elo_rating", 1750) or 1750
    mv_a = info_a.get("market_value_m", 150) or 150
    mv_b = info_b.get("market_value_m", 150) or 150

    # --- H2H ---
    total_h2h = h2h.get("total_matches", 0) or 1
    h2h_win_rate_a = h2h.get("wins_a", 0) / total_h2h
    h2h_win_rate_b = h2h.get("wins_b", 0) / total_h2h
    h2h_draw_rate = h2h.get("draws", 0) / total_h2h
    h2h_goals_diff = (h2h.get("goals_a", 0) - h2h.get("goals_b", 0)) / total_h2h

    # --- Forma reciente ---
    total_5a = max(form_a.get("last5_w", 0) + form_a.get("last5_d", 0) + form_a.get("last5_l", 0), 1)
    total_5b = max(form_b.get("last5_w", 0) + form_b.get("last5_d", 0) + form_b.get("last5_l", 0), 1)

    form5_win_pct_a = form_a.get("last5_w", 0) / total_5a
    form5_win_pct_b = form_b.get("last5_w", 0) / total_5b
    form5_gf_a = form_a.get("last5_gf", 1.2)
    form5_ga_a = form_a.get("last5_ga", 1.2)
    form5_gf_b = form_b.get("last5_gf", 1.2)
    form5_ga_b = form_b.get("last5_ga", 1.2)
    cs_rate_a = form_a.get("clean_sheets_5", 0) / total_5a
    cs_rate_b = form_b.get("clean_sheets_5", 0) / total_5b
    win_pct_10_a = form_a.get("win_pct_10", 0.33)
    win_pct_10_b = form_b.get("win_pct_10", 0.33)

    # --- Historial en Mundiales ---
    wc_win_pct_a = wc_a.get("wc_win_pct", 0.33)
    wc_win_pct_b = wc_b.get("wc_win_pct", 0.33)
    wc_exp_a = min(wc_a.get("wc_matches", 0) / 30, 1.0)
    wc_exp_b = min(wc_b.get("wc_matches", 0) / 30, 1.0)

    # --- Contexto ---
    same_confederation = 1 if info_a.get("confederation") == info_b.get("confederation") else 0

    return {
        # Fortaleza absoluta
        "fifa_ranking_a": rank_a,
        "fifa_ranking_b": rank_b,
        "fifa_ranking_diff": rank_b - rank_a,  # positivo = A tiene mejor ranking
        "elo_a": elo_a,
        "elo_b": elo_b,
        "elo_diff": elo_a - elo_b,
        "market_value_a": mv_a,
        "market_value_b": mv_b,
        "market_value_ratio": mv_a / mv_b if mv_b > 0 else 1.0,

        # H2H
        "h2h_total": total_h2h,
        "h2h_win_rate_a": h2h_win_rate_a,
        "h2h_win_rate_b": h2h_win_rate_b,
        "h2h_draw_rate": h2h_draw_rate,
        "h2h_goals_diff": h2h_goals_diff,

        # Forma reciente (últimos 5)
        "form5_win_pct_a": form5_win_pct_a,
        "form5_win_pct_b": form5_win_pct_b,
        "form5_gf_a": form5_gf_a,
        "form5_ga_a": form5_ga_a,
        "form5_gf_b": form5_gf_b,
        "form5_ga_b": form5_ga_b,
        "cs_rate_a": cs_rate_a,
        "cs_rate_b": cs_rate_b,

        # Forma últimos 10
        "win_pct_10_a": win_pct_10_a,
        "win_pct_10_b": win_pct_10_b,

        # Historial Mundiales
        "wc_win_pct_a": wc_win_pct_a,
        "wc_win_pct_b": wc_win_pct_b,
        "wc_experience_a": wc_exp_a,
        "wc_experience_b": wc_exp_b,

        # Contexto
        "same_confederation": same_confederation,

        # Fortaleza compuesta (ataque/defensa para modelo Poisson)
        "attack_strength_a": form5_gf_a,
        "defense_weakness_a": form5_ga_a,
        "attack_strength_b": form5_gf_b,
        "defense_weakness_b": form5_ga_b,
    }


def feature_vector_list(features: dict) -> list[float]:
    """Convierte el diccionario de features en una lista para sklearn."""
    FEATURE_ORDER = [
        "fifa_ranking_diff", "elo_diff", "market_value_ratio",
        "h2h_win_rate_a", "h2h_win_rate_b", "h2h_draw_rate", "h2h_goals_diff",
        "form5_win_pct_a", "form5_win_pct_b",
        "form5_gf_a", "form5_ga_a", "form5_gf_b", "form5_ga_b",
        "cs_rate_a", "cs_rate_b",
        "win_pct_10_a", "win_pct_10_b",
        "wc_win_pct_a", "wc_win_pct_b",
        "wc_experience_a", "wc_experience_b",
        "same_confederation",
    ]
    return [features.get(k, 0.0) for k in FEATURE_ORDER]


FEATURE_NAMES = [
    "Dif. Ranking FIFA", "Dif. Elo", "Ratio Valor Mercado",
    "% Victorias H2H A", "% Victorias H2H B", "% Empates H2H", "Dif. Goles H2H",
    "% Vict. últ.5 A", "% Vict. últ.5 B",
    "GF/partido últ.5 A", "GC/partido últ.5 A", "GF/partido últ.5 B", "GC/partido últ.5 B",
    "Tasa portería 0 A", "Tasa portería 0 B",
    "% Vict. últ.10 A", "% Vict. últ.10 B",
    "% Vict. Mundiales A", "% Vict. Mundiales B",
    "Exp. Mundial A", "Exp. Mundial B",
    "Mismo continente",
]
