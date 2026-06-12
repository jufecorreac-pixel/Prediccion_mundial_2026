"""
Vista detallada de un partido: H2H completo, forma reciente, distribución de marcadores,
indicadores complementarios y explicación del modelo. Tema Mundial 2026.
"""
import sys
import json
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))
from data.database import get_connection
from models.stats_engine import (
    get_h2h_cached, get_form, get_team_info,
    get_wc_history, get_recent_match_details
)
from models.predictor import predict_match, get_prediction
from models.feature_builder import build_features, FEATURE_NAMES, feature_vector_list
from app.ui import flag, prob_stacked_bar, GREEN, RED, BLUE, DRAW, DARK


def _prob_bar(label: str, value: float, color: str = BLUE):
    pct = value * 100
    st.markdown(
        f"""
        <div style="margin-bottom:8px">
          <div style="display:flex;justify-content:space-between">
            <span>{label}</span><span><b>{pct:.1f}%</b></span>
          </div>
          <div style="background:#eef1f6;border-radius:4px;height:12px">
            <div style="width:{pct}%;background:{color};border-radius:4px;height:12px"></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render(fixture_id: int, on_back=None):
    with get_connection() as conn:
        fix = conn.execute(
            "SELECT * FROM wc2026_fixtures WHERE id=?", (fixture_id,)
        ).fetchone()
    if not fix:
        st.error("Partido no encontrado.")
        return

    fix = dict(fix)
    team_a = fix["team_a"]
    team_b = fix["team_b"]

    if on_back:
        if st.button("← Volver a la tabla general"):
            on_back()
            return

    info_a = get_team_info(team_a)
    info_b = get_team_info(team_b)

    # === HEADER ===
    st.markdown(
        f"""
        <div class="detail-header">
          <div style="text-align:center;font-weight:700;color:{BLUE};margin-bottom:8px">
            GRUPO {fix['group_name']} · JORNADA {fix['match_day']}
          </div>
          <div class="detail-teams">
            <div class="detail-team">
              {flag(team_a)}
              <div class="name">{team_a}</div>
              <div class="sub">FIFA #{info_a.get('fifa_ranking', '?')} · Elo {info_a.get('elo_rating', 0):.0f}</div>
            </div>
            <div class="detail-vs">VS</div>
            <div class="detail-team">
              {flag(team_b)}
              <div class="name">{team_b}</div>
              <div class="sub">FIFA #{info_b.get('fifa_ranking', '?')} · Elo {info_b.get('elo_rating', 0):.0f}</div>
            </div>
          </div>
          <div class="detail-meta">
            📅 {fix.get('match_date', '')} · 🏟️ {fix.get('venue', '—')} · 📍 {fix.get('city', '—')}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Cargar predicción
    pred_db = get_prediction(fixture_id)
    if not pred_db:
        with st.spinner("Calculando predicción..."):
            pred = predict_match(fixture_id)
            from models.predictor import save_prediction
            if pred:
                save_prediction(pred)
                pred_db = get_prediction(fixture_id)

    # === PESTAÑAS ===
    tab_pred, tab_h2h, tab_form, tab_model = st.tabs(
        ["📊 Predicción", "🤝 Historial H2H", "📈 Forma reciente", "🔬 Variables del modelo"]
    )

    with tab_pred:
        _render_prediction_tab(pred_db, team_a, team_b)

    with tab_h2h:
        _render_h2h_tab(team_a, team_b)

    with tab_form:
        _render_form_tab(team_a, team_b)

    with tab_model:
        _render_model_tab(pred_db, team_a, team_b)


# ---------------------------------------------------------------------------
# Pestaña: Predicción
# ---------------------------------------------------------------------------

def _render_prediction_tab(pred_db, team_a, team_b):
    if not pred_db:
        st.info("Sin predicción disponible. Ejecuta `python scripts/run_predictions.py`.")
        return

    # Marcador predicho centrado
    st.markdown(
        f"""
        <div style="text-align:center;margin:10px 0 4px 0">
          <span style="font-size:0.85rem;color:#6b7486;text-transform:uppercase;letter-spacing:0.05em">
            Marcador más probable
          </span><br>
          <span style="background:{DARK};color:white;font-size:2rem;font-weight:800;
                       border-radius:12px;padding:6px 26px;display:inline-block;margin-top:6px">
            {pred_db['pred_score_a']} - {pred_db['pred_score_b']}
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Barra apilada grande
    col_l, col_r = st.columns(2)
    col_l.markdown(
        f"<div style='font-weight:600'>{flag(team_a)} {team_a}</div>",
        unsafe_allow_html=True,
    )
    col_r.markdown(
        f"<div style='font-weight:600;text-align:right'>{team_b} {flag(team_b)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        prob_stacked_bar(pred_db["prob_win_a"], pred_db["prob_draw"], pred_db["prob_win_b"]),
        unsafe_allow_html=True,
    )
    st.caption(
        f"🟢 Victoria {team_a}: {pred_db['prob_win_a']*100:.1f}% · "
        f"⚪ Empate: {pred_db['prob_draw']*100:.1f}% · "
        f"🔴 Victoria {team_b}: {pred_db['prob_win_b']*100:.1f}% · "
        f"Confianza del modelo: {pred_db['confidence']:.1f}%"
    )

    st.markdown("---")

    # Indicadores complementarios
    st.markdown("#### Indicadores complementarios")
    col_ind1, col_ind2 = st.columns(2)
    with col_ind1:
        _prob_bar("Over 2.5 goles", pred_db["over_2_5_prob"], BLUE)
        _prob_bar(f"Portería a 0 ({team_a})", pred_db["clean_sheet_a_prob"], GREEN)
    with col_ind2:
        _prob_bar("Ambos equipos anotan", pred_db["btts_prob"], "#e8a200")
        _prob_bar(f"Portería a 0 ({team_b})", pred_db["clean_sheet_b_prob"], RED)

    st.markdown("---")

    # Heatmap de marcadores
    st.markdown("#### Distribución de marcadores")
    _render_score_heatmap(
        pred_db.get("lambda_a", 1.2), pred_db.get("lambda_b", 1.0),
        team_a, team_b,
        (pred_db["pred_score_a"], pred_db["pred_score_b"]),
    )


def _render_score_heatmap(lambda_a, lambda_b, team_a, team_b, best_score):
    from scipy.stats import poisson
    n = 6
    matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            matrix[i][j] = poisson.pmf(i, lambda_a) * poisson.pmf(j, lambda_b)
    matrix = matrix / matrix.sum() * 100

    text = [[f"{matrix[i][j]:.1f}%" for j in range(n)] for i in range(n)]
    # Resaltar el marcador más probable
    bi, bj = best_score
    if 0 <= bi < n and 0 <= bj < n:
        text[bi][bj] = f"⭐ {matrix[bi][bj]:.1f}%"

    fig = go.Figure(go.Heatmap(
        z=matrix,
        x=[str(j) for j in range(n)],
        y=[str(i) for i in range(n)],
        colorscale=[[0, "#ffffff"], [0.5, "#9fd8b8"], [1, GREEN]],
        text=text,
        texttemplate="%{text}",
        hovertemplate=f"{team_a}: %{{y}} — {team_b}: %{{x}}<br>Prob: %{{z:.1f}}%<extra></extra>",
        showscale=False,
    ))
    fig.update_layout(
        xaxis_title=f"Goles {team_b}",
        yaxis_title=f"Goles {team_a}",
        height=380,
        margin=dict(t=10, b=40, l=60, r=10),
    )
    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------------------------
# Pestaña: H2H
# ---------------------------------------------------------------------------

def _render_h2h_tab(team_a, team_b):
    h2h = get_h2h_cached(team_a, team_b)
    total = h2h.get("total_matches", 0)
    if total == 0:
        st.info("Sin enfrentamientos históricos registrados entre estos equipos.")
        return

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total partidos", total)
    c2.metric(f"Victorias {flag(team_a, html=False)}", h2h.get("wins_a", 0))
    c3.metric("Empates", h2h.get("draws", 0))
    c4.metric(f"Victorias {flag(team_b, html=False)}", h2h.get("wins_b", 0))
    c5.metric("Dif. goles", h2h.get("goals_a", 0) - h2h.get("goals_b", 0))

    last5 = json.loads(h2h.get("last5_results", "[]"))
    if last5:
        st.markdown(f"**Últimos 5 enfrentamientos** (perspectiva de {team_a}):")
        st.write(" | ".join(last5))

    fig = go.Figure(go.Pie(
        labels=[f"Victoria {team_a}", "Empate", f"Victoria {team_b}"],
        values=[h2h.get("wins_a", 0), h2h.get("draws", 0), h2h.get("wins_b", 0)],
        hole=0.45,
        marker_colors=[GREEN, DRAW, RED],
    ))
    fig.update_layout(height=300, margin=dict(t=10, b=10, l=10, r=10), showlegend=True)
    st.plotly_chart(fig, use_container_width=True)

    # Historial en Mundiales
    st.markdown("#### Historial en Copas del Mundo")
    wc_a = get_wc_history(team_a)
    wc_b = get_wc_history(team_b)
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"**{flag(team_a, html=False)} {team_a}**")
        st.caption(
            f"{wc_a['wc_matches']} partidos · {wc_a['wc_wins']}V-{wc_a['wc_draws']}E-{wc_a['wc_losses']}D · "
            f"GF:{wc_a['wc_gf']} GC:{wc_a['wc_ga']} · % vict: {wc_a['wc_win_pct']*100:.1f}%"
        )
    with col_b:
        st.markdown(f"**{flag(team_b, html=False)} {team_b}**")
        st.caption(
            f"{wc_b['wc_matches']} partidos · {wc_b['wc_wins']}V-{wc_b['wc_draws']}E-{wc_b['wc_losses']}D · "
            f"GF:{wc_b['wc_gf']} GC:{wc_b['wc_ga']} · % vict: {wc_b['wc_win_pct']*100:.1f}%"
        )


# ---------------------------------------------------------------------------
# Pestaña: Forma reciente
# ---------------------------------------------------------------------------

def _render_form_tab(team_a, team_b):
    col_a, col_b = st.columns(2)

    for col, team in ((col_a, team_a), (col_b, team_b)):
        with col:
            st.markdown(f"**{flag(team, html=False)} {team}** — últimos 5 partidos")
            matches = get_recent_match_details(team, 5)
            if matches:
                for m in matches:
                    color = GREEN if m["result"] == "V" else ("#e8a200" if m["result"] == "E" else RED)
                    st.markdown(
                        f"<span style='background:{color};color:white;padding:2px 8px;"
                        f"border-radius:4px;font-weight:700'>{m['result']}</span> "
                        f"vs **{m['opponent']}** {m['my_score']}-{m['opp_score']} "
                        f"<span style='color:#6b7486;font-size:0.85rem'>{m.get('tournament','')[:30]}</span>",
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("Sin datos de forma reciente.")

            f = get_form(team)
            st.caption(
                f"Últ.5: G{f.get('last5_w',0)} E{f.get('last5_d',0)} P{f.get('last5_l',0)} · "
                f"GF/p: {f.get('last5_gf',0):.2f} · GC/p: {f.get('last5_ga',0):.2f}"
            )

    st.markdown("---")
    st.markdown("#### Comparativa de rendimiento")
    _render_radar_chart(team_a, team_b)


def _render_radar_chart(team_a, team_b):
    form_a = get_form(team_a)
    form_b = get_form(team_b)
    info_a = get_team_info(team_a)
    info_b = get_team_info(team_b)

    categories = [
        "% Victorias últ.5", "Goles a favor", "Solidez defensiva",
        "% Victorias últ.10", "Fuerza Elo", "Ranking FIFA",
    ]

    def norm_vals(form, info):
        total5 = max(form.get("last5_w", 0) + form.get("last5_d", 0) + form.get("last5_l", 0), 1)
        return [
            form.get("last5_w", 0) / total5,
            min(form.get("last5_gf", 0) / 3.0, 1.0),
            max(0, 1 - form.get("last5_ga", 1.5) / 3.0),
            form.get("win_pct_10", 0.33),
            min(info.get("elo_rating", 1750) / 2100, 1.0),
            max(0, 1 - (info.get("fifa_ranking", 50) - 1) / 100),
        ]

    vals_a = norm_vals(form_a, info_a)
    vals_b = norm_vals(form_b, info_b)

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals_a + [vals_a[0]], theta=categories + [categories[0]],
        fill="toself", name=team_a,
        line_color=GREEN, fillcolor="rgba(10,161,78,0.18)",
    ))
    fig.add_trace(go.Scatterpolar(
        r=vals_b + [vals_b[0]], theta=categories + [categories[0]],
        fill="toself", name=team_b,
        line_color=RED, fillcolor="rgba(213,43,30,0.15)",
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1], showticklabels=False)),
        height=400,
        margin=dict(t=30, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.12, x=0.25),
    )
    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------------------------
# Pestaña: Variables del modelo
# ---------------------------------------------------------------------------

def _render_model_tab(pred_db, team_a, team_b):
    st.markdown("#### Variables utilizadas por el modelo")
    features = build_features(team_a, team_b)
    fvec = feature_vector_list(features)
    feat_df = pd.DataFrame({
        "Variable": FEATURE_NAMES,
        "Valor": [round(v, 4) for v in fvec],
    })
    st.dataframe(feat_df, use_container_width=True, hide_index=True, height=480)

    if pred_db:
        st.caption(
            f"Goles esperados λ({team_a}) = {pred_db.get('lambda_a', 0):.3f} · "
            f"λ({team_b}) = {pred_db.get('lambda_b', 0):.3f} · "
            f"Modelo de distribución de Poisson v{pred_db.get('model_version', '1.0')}"
        )
