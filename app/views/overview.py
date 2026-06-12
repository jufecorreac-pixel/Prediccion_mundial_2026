"""
Vista general: tarjetas por grupo con tema Mundial 2026 + tabla densa comparativa.
"""
import sys
from datetime import date
import pandas as pd
import streamlit as st
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))
from data.database import get_connection
from app.ui import hero, match_card, stat_card, flag


def _load_data() -> pd.DataFrame:
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT
                 f.id AS fixture_id,
                 f.group_name AS "Grupo",
                 f.match_day AS "Jornada",
                 f.match_date AS "Fecha",
                 f.team_a AS "Equipo A",
                 f.team_b AS "Equipo B",
                 f.venue AS "Sede",
                 f.city AS "Ciudad",
                 COALESCE(p.prob_win_a, 0) AS prob_win_a,
                 COALESCE(p.prob_draw, 0) AS prob_draw,
                 COALESCE(p.prob_win_b, 0) AS prob_win_b,
                 COALESCE(p.pred_score_a, -1) AS pred_score_a,
                 COALESCE(p.pred_score_b, -1) AS pred_score_b,
                 COALESCE(p.confidence, 0) AS "Confianza",
                 COALESCE(p.over_2_5_prob, 0) AS over_2_5,
                 COALESCE(p.btts_prob, 0) AS btts
               FROM wc2026_fixtures f
               LEFT JOIN predictions p ON p.fixture_id = f.id
               ORDER BY f.group_name, f.match_day, f.match_date"""
        ).fetchall()
    return pd.DataFrame([dict(r) for r in rows])


def _build_display_df(df: pd.DataFrame) -> pd.DataFrame:
    display = df.copy()

    def pred_label(row):
        if row["prob_win_a"] == 0 and row["prob_draw"] == 0:
            return "Sin datos"
        if row["prob_win_a"] >= row["prob_win_b"] and row["prob_win_a"] >= row["prob_draw"]:
            return f"Victoria {row['Equipo A']}"
        elif row["prob_win_b"] >= row["prob_win_a"] and row["prob_win_b"] >= row["prob_draw"]:
            return f"Victoria {row['Equipo B']}"
        return "Empate"

    display["Predicción"] = display.apply(pred_label, axis=1)
    display["Marcador"] = display.apply(
        lambda r: f"{int(r['pred_score_a'])}-{int(r['pred_score_b'])}"
        if r["pred_score_a"] >= 0 else "—", axis=1
    )
    display["P(A) %"] = (display["prob_win_a"] * 100).round(1)
    display["Empate %"] = (display["prob_draw"] * 100).round(1)
    display["P(B) %"] = (display["prob_win_b"] * 100).round(1)
    display["Confianza"] = display["Confianza"].round(1)
    # Banderas en los nombres para la tabla densa
    display["Equipo A"] = display["Equipo A"].apply(lambda t: f"{flag(t, html=False)} {t}")
    display["Equipo B"] = display["Equipo B"].apply(lambda t: f"{flag(t, html=False)} {t}")
    return display


def _render_cards(matches: pd.DataFrame, on_select, key_prefix: str, show_jornadas: bool = True):
    """Renderiza una lista de partidos como tarjetas con botón de detalle."""
    current_jornada = None
    for _, row in matches.iterrows():
        if show_jornadas and row["Jornada"] != current_jornada:
            current_jornada = row["Jornada"]
            st.markdown(
                f'<div class="jornada-label">Jornada {current_jornada}</div>',
                unsafe_allow_html=True,
            )
        col_card, col_btn = st.columns([6, 1])
        with col_card:
            st.markdown(match_card(row), unsafe_allow_html=True)
        with col_btn:
            if on_select and st.button(
                "Ver →", key=f"{key_prefix}_{row['fixture_id']}",
                use_container_width=True,
            ):
                on_select(int(row["fixture_id"]))


def render(on_select=None):
    df = _load_data()
    if df.empty:
        st.warning("No hay datos. Ejecuta primero: `python scripts/init_db.py` y `python scripts/run_predictions.py`")
        return

    has_predictions = df["prob_win_a"].sum() > 0

    hero(
        "⚽ Copa Mundial FIFA 2026",
        "Fase de grupos · 48 selecciones · 72 partidos · Predicciones con modelo Poisson + datos históricos",
    )

    # Métricas resumen
    if has_predictions:
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(stat_card("72", "Partidos"), unsafe_allow_html=True)
        c2.markdown(stat_card(f"{df['Confianza'].mean():.0f}%", "Confianza promedio"), unsafe_allow_html=True)
        over = (df["over_2_5"] > 0.5).sum()
        c3.markdown(stat_card(f"{over}", "Partidos Over 2.5"), unsafe_allow_html=True)
        btts = (df["btts"] > 0.5).sum()
        c4.markdown(stat_card(f"{btts}", "Partidos BTTS"), unsafe_allow_html=True)
        st.markdown("")

    # Pestañas: Hoy | Todos | A-L
    groups = sorted(df["Grupo"].unique().tolist())
    tabs = st.tabs(["⭐ Hoy", "📋 Todos"] + [f"Grupo {g}" for g in groups])

    # --- Pestaña HOY ---
    with tabs[0]:
        today = date.today().isoformat()
        today_matches = df[df["Fecha"] == today]
        if today_matches.empty:
            upcoming = df[df["Fecha"] > today]
            if upcoming.empty:
                st.info("La fase de grupos ha terminado.")
            else:
                next_date = upcoming["Fecha"].min()
                st.info(f"No hay partidos hoy. Próxima fecha: {next_date}")
                _render_cards(
                    upcoming[upcoming["Fecha"] == next_date], on_select,
                    "next", show_jornadas=False,
                )
        else:
            st.markdown(f"#### Partidos de hoy · {today}")
            _render_cards(today_matches, on_select, "today", show_jornadas=False)

    # --- Pestaña TODOS (tabla densa) ---
    with tabs[1]:
        display = _build_display_df(df)
        cols_show = ["Grupo", "Jornada", "Fecha", "Equipo A", "Equipo B"]
        if has_predictions:
            cols_show += ["Predicción", "Marcador", "P(A) %", "Empate %", "P(B) %", "Confianza"]
        st.dataframe(
            display[cols_show],
            use_container_width=True,
            hide_index=True,
            height=600,
            column_config={
                "Confianza": st.column_config.ProgressColumn(
                    "Confianza %", min_value=0, max_value=100, format="%.1f"
                ),
            },
        )
        csv_data = display[cols_show].to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Descargar tabla como CSV",
            csv_data,
            "predicciones_mundial_2026.csv",
            "text/csv",
        )

    # --- Pestañas por grupo ---
    for i, group in enumerate(groups):
        with tabs[i + 2]:
            group_df = df[df["Grupo"] == group].sort_values(["Jornada", "Fecha"])
            teams = sorted(set(group_df["Equipo A"]) | set(group_df["Equipo B"]))
            st.markdown(
                "##### " + " · ".join(f"{flag(t, html=False)} {t}" for t in teams)
            )
            _render_cards(group_df, on_select, f"g{group}")
