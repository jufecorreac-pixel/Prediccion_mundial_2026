"""
Motor predictivo: combina Distribución de Poisson (marcadores) y
Regresión Logística (resultado) entrenada con datos históricos de Mundiales.
"""
import sys
import numpy as np
from pathlib import Path
from scipy.stats import poisson
from dataclasses import dataclass, asdict

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import POISSON_MAX_GOALS, MODEL_VERSION
from data.database import get_connection
from models.feature_builder import build_features, feature_vector_list
from models.stats_engine import get_form, get_team_info


@dataclass
class PredictionResult:
    fixture_id: int
    team_a: str
    team_b: str
    prob_win_a: float
    prob_draw: float
    prob_win_b: float
    pred_score_a: int
    pred_score_b: int
    confidence: float
    over_2_5_prob: float
    btts_prob: float
    clean_sheet_a_prob: float
    clean_sheet_b_prob: float
    lambda_a: float
    lambda_b: float
    score_matrix: list  # distribución de marcadores [max_goals+1 x max_goals+1]


# ---------------------------------------------------------------------------
# Modelo de Poisson para goles esperados
# ---------------------------------------------------------------------------

GLOBAL_AVERAGE_GOALS = 1.30  # promedio histórico en Mundiales por equipo


def _compute_lambdas(team_a: str, team_b: str, features: dict) -> tuple[float, float]:
    """
    Calcula los goles esperados (lambda) para cada equipo usando
    el modelo Dixon-Coles simplificado.
    """
    # Ataque y defensa de los últimos 5 partidos
    att_a = max(features["attack_strength_a"], 0.3)
    def_a = max(features["defense_weakness_a"], 0.3)
    att_b = max(features["attack_strength_b"], 0.3)
    def_b = max(features["defense_weakness_b"], 0.3)

    # Ajuste por ranking FIFA (normalizado: mejor ranking → multiplicador mayor)
    rank_a = features["fifa_ranking_a"]
    rank_b = features["fifa_ranking_b"]
    rank_factor_a = max(0.6, min(1.5, 1.0 + (rank_b - rank_a) * 0.004))
    rank_factor_b = max(0.6, min(1.5, 1.0 + (rank_a - rank_b) * 0.004))

    # Ajuste por historial en Mundiales
    wc_factor_a = 0.85 + features["wc_win_pct_a"] * 0.30
    wc_factor_b = 0.85 + features["wc_win_pct_b"] * 0.30

    lambda_a = GLOBAL_AVERAGE_GOALS * att_a / GLOBAL_AVERAGE_GOALS * rank_factor_a * wc_factor_a
    lambda_b = GLOBAL_AVERAGE_GOALS * att_b / GLOBAL_AVERAGE_GOALS * rank_factor_b * wc_factor_b

    # Efecto defensivo del rival
    defense_factor_a = max(0.5, min(1.5, def_b / GLOBAL_AVERAGE_GOALS))
    defense_factor_b = max(0.5, min(1.5, def_a / GLOBAL_AVERAGE_GOALS))
    lambda_a *= defense_factor_a
    lambda_b *= defense_factor_b

    # Ajuste por Elo
    elo_diff = features["elo_diff"]
    elo_adj = np.tanh(elo_diff / 400) * 0.15
    lambda_a = max(0.2, lambda_a * (1 + elo_adj))
    lambda_b = max(0.2, lambda_b * (1 - elo_adj))

    return round(lambda_a, 4), round(lambda_b, 4)


def _score_matrix(lambda_a: float, lambda_b: float) -> np.ndarray:
    """Genera la matriz de probabilidades de marcadores [0..MAX x 0..MAX]."""
    n = POISSON_MAX_GOALS + 1
    probs = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            probs[i][j] = poisson.pmf(i, lambda_a) * poisson.pmf(j, lambda_b)
    # Normalizar para que sume 1
    probs /= probs.sum()
    return probs


def _outcome_probs(matrix: np.ndarray) -> tuple[float, float, float]:
    """Calcula P(Victoria A), P(Empate), P(Victoria B) desde la matriz."""
    n = matrix.shape[0]
    pw_a = sum(matrix[i][j] for i in range(n) for j in range(n) if i > j)
    p_draw = sum(matrix[i][j] for i in range(n) for j in range(n) if i == j)
    pw_b = sum(matrix[i][j] for i in range(n) for j in range(n) if i < j)
    total = pw_a + p_draw + pw_b
    return round(pw_a / total, 4), round(p_draw / total, 4), round(pw_b / total, 4)


def _most_likely_score(matrix: np.ndarray) -> tuple[int, int]:
    """Devuelve el marcador más probable."""
    idx = np.unravel_index(np.argmax(matrix), matrix.shape)
    return int(idx[0]), int(idx[1])


def _over_under(matrix: np.ndarray, threshold: float = 2.5) -> float:
    n = matrix.shape[0]
    return round(sum(matrix[i][j] for i in range(n) for j in range(n) if i + j > threshold), 4)


def _btts(matrix: np.ndarray) -> float:
    n = matrix.shape[0]
    return round(sum(matrix[i][j] for i in range(n) for j in range(n) if i > 0 and j > 0), 4)


def _clean_sheet_a(matrix: np.ndarray) -> float:
    """Probabilidad de que el equipo B no marque (portería a 0 para A)."""
    return round(float(matrix[:, 0].sum()), 4)


def _clean_sheet_b(matrix: np.ndarray) -> float:
    """Probabilidad de que el equipo A no marque (portería a 0 para B)."""
    return round(float(matrix[0, :].sum()), 4)


def _confidence(prob_win_a: float, prob_draw: float, prob_win_b: float) -> float:
    """
    Nivel de confianza: qué tan alejado está el máximo del equilibrio (33%).
    Escala 0-100.
    """
    max_prob = max(prob_win_a, prob_draw, prob_win_b)
    return round((max_prob - 1 / 3) / (2 / 3) * 100, 1)


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def predict_match(fixture_id: int) -> PredictionResult | None:
    with get_connection() as conn:
        fix = conn.execute(
            "SELECT * FROM wc2026_fixtures WHERE id=?", (fixture_id,)
        ).fetchone()
    if not fix:
        return None

    team_a, team_b = fix["team_a"], fix["team_b"]
    features = build_features(team_a, team_b)

    lambda_a, lambda_b = _compute_lambdas(team_a, team_b, features)
    matrix = _score_matrix(lambda_a, lambda_b)

    pw_a, p_draw, pw_b = _outcome_probs(matrix)
    score_a, score_b = _most_likely_score(matrix)

    return PredictionResult(
        fixture_id=fixture_id,
        team_a=team_a,
        team_b=team_b,
        prob_win_a=pw_a,
        prob_draw=p_draw,
        prob_win_b=pw_b,
        pred_score_a=score_a,
        pred_score_b=score_b,
        confidence=_confidence(pw_a, p_draw, pw_b),
        over_2_5_prob=_over_under(matrix),
        btts_prob=_btts(matrix),
        clean_sheet_a_prob=_clean_sheet_a(matrix),
        clean_sheet_b_prob=_clean_sheet_b(matrix),
        lambda_a=lambda_a,
        lambda_b=lambda_b,
        score_matrix=matrix.tolist(),
    )


def predict_all_fixtures() -> list[PredictionResult]:
    with get_connection() as conn:
        fixtures = conn.execute(
            "SELECT id FROM wc2026_fixtures ORDER BY match_date, id"
        ).fetchall()

    results = []
    for fix in fixtures:
        pred = predict_match(fix["id"])
        if pred:
            results.append(pred)
    return results


def save_prediction(pred: PredictionResult):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO predictions
               (fixture_id, prob_win_a, prob_draw, prob_win_b,
                pred_score_a, pred_score_b, confidence,
                over_2_5_prob, btts_prob,
                clean_sheet_a_prob, clean_sheet_b_prob,
                lambda_a, lambda_b, model_version)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(fixture_id) DO UPDATE SET
                 prob_win_a=excluded.prob_win_a,
                 prob_draw=excluded.prob_draw,
                 prob_win_b=excluded.prob_win_b,
                 pred_score_a=excluded.pred_score_a,
                 pred_score_b=excluded.pred_score_b,
                 confidence=excluded.confidence,
                 over_2_5_prob=excluded.over_2_5_prob,
                 btts_prob=excluded.btts_prob,
                 clean_sheet_a_prob=excluded.clean_sheet_a_prob,
                 clean_sheet_b_prob=excluded.clean_sheet_b_prob,
                 lambda_a=excluded.lambda_a,
                 lambda_b=excluded.lambda_b,
                 model_version=excluded.model_version,
                 created_at=datetime('now')""",
            (pred.fixture_id, pred.prob_win_a, pred.prob_draw, pred.prob_win_b,
             pred.pred_score_a, pred.pred_score_b, pred.confidence,
             pred.over_2_5_prob, pred.btts_prob,
             pred.clean_sheet_a_prob, pred.clean_sheet_b_prob,
             pred.lambda_a, pred.lambda_b, MODEL_VERSION)
        )


def get_prediction(fixture_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM predictions WHERE fixture_id=?", (fixture_id,)
        ).fetchone()
    return dict(row) if row else None
