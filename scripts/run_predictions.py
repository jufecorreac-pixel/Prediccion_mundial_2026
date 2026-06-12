"""
Genera predicciones para todos los fixtures del Mundial 2026 y las guarda en SQLite.

Uso:
  python scripts/run_predictions.py
  python scripts/run_predictions.py --fixture 14    (solo un partido)
"""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from models.predictor import predict_match, predict_all_fixtures, save_prediction


def main():
    parser = argparse.ArgumentParser(description="Generar predicciones para los partidos del Mundial 2026")
    parser.add_argument("--fixture", type=int, help="ID de un fixture específico")
    args = parser.parse_args()

    if args.fixture:
        pred = predict_match(args.fixture)
        if not pred:
            print(f"[ERROR] Fixture ID {args.fixture} no encontrado.")
            return
        save_prediction(pred)
        print(f"\n  {pred.team_a} vs {pred.team_b}")
        print(f"  Victoria {pred.team_a}: {pred.prob_win_a*100:.1f}%")
        print(f"  Empate:                 {pred.prob_draw*100:.1f}%")
        print(f"  Victoria {pred.team_b}: {pred.prob_win_b*100:.1f}%")
        print(f"  Marcador más probable:  {pred.pred_score_a}-{pred.pred_score_b}")
        print(f"  Over 2.5:               {pred.over_2_5_prob*100:.1f}%")
        print(f"  Ambos anotan:           {pred.btts_prob*100:.1f}%")
        print(f"  Confianza:              {pred.confidence:.1f}%")
        return

    print("=" * 60)
    print("  Generando predicciones — 72 partidos fase de grupos")
    print("=" * 60)
    predictions = predict_all_fixtures()

    for pred in predictions:
        save_prediction(pred)

    print(f"\n[OK] {len(predictions)} predicciones generadas y guardadas.")

    # Resumen por grupo
    from data.database import get_connection
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT f.group_name, f.team_a, f.team_b, f.match_date,
                      p.prob_win_a, p.prob_draw, p.prob_win_b,
                      p.pred_score_a, p.pred_score_b, p.confidence
               FROM wc2026_fixtures f
               JOIN predictions p ON p.fixture_id = f.id
               ORDER BY f.group_name, f.match_day"""
        ).fetchall()

    current_group = None
    for row in rows:
        if row["group_name"] != current_group:
            current_group = row["group_name"]
            print(f"\n  GRUPO {current_group}")
            print(f"  {'Partido':<35} {'Pred':>4} {'PA%':>6} {'E%':>6} {'PB%':>6} {'Conf':>6}")
            print("  " + "-" * 65)
        partido = f"{row['team_a']} vs {row['team_b']}"
        if row["prob_win_a"] >= row["prob_win_b"] and row["prob_win_a"] >= row["prob_draw"]:
            pred_str = row["team_a"][:3].upper()
        elif row["prob_win_b"] >= row["prob_win_a"] and row["prob_win_b"] >= row["prob_draw"]:
            pred_str = row["team_b"][:3].upper()
        else:
            pred_str = "EMP"
        print(f"  {partido:<35} {pred_str:>4} "
              f"{row['prob_win_a']*100:>5.1f}% "
              f"{row['prob_draw']*100:>5.1f}% "
              f"{row['prob_win_b']*100:>5.1f}% "
              f"{row['confidence']:>5.1f}%")

    print("\n[LISTO] Ejecuta: streamlit run app/main.py")


if __name__ == "__main__":
    main()
