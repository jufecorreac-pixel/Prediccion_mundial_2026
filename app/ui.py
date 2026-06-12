"""
Utilidades visuales compartidas: banderas, CSS global tema Mundial 2026,
tarjetas de partido y componentes HTML reutilizables.
"""
import streamlit as st

# Paleta Mundial 2026 (3 anfitriones)
GREEN = "#0aa14e"   # México — victorias equipo A
RED = "#d52b1e"     # Canadá — victorias equipo B
BLUE = "#0e4c92"    # EUA — encabezados y acentos
DRAW = "#8a93a5"    # neutro empate
DARK = "#16213e"

FLAGS = {
    "México": "🇲🇽", "Sudáfrica": "🇿🇦", "Corea del Sur": "🇰🇷", "Chequia": "🇨🇿",
    "Canadá": "🇨🇦", "Bosnia y Herzegovina": "🇧🇦", "Catar": "🇶🇦", "Suiza": "🇨🇭",
    "Brasil": "🇧🇷", "Marruecos": "🇲🇦", "Haití": "🇭🇹", "Escocia": "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
    "Estados Unidos": "🇺🇸", "Paraguay": "🇵🇾", "Australia": "🇦🇺", "Turquía": "🇹🇷",
    "Alemania": "🇩🇪", "Curazao": "🇨🇼", "Costa de Marfil": "🇨🇮", "Ecuador": "🇪🇨",
    "Países Bajos": "🇳🇱", "Japón": "🇯🇵", "Suecia": "🇸🇪", "Túnez": "🇹🇳",
    "Bélgica": "🇧🇪", "Egipto": "🇪🇬", "Irán": "🇮🇷", "Nueva Zelanda": "🇳🇿",
    "España": "🇪🇸", "Cabo Verde": "🇨🇻", "Arabia Saudita": "🇸🇦", "Uruguay": "🇺🇾",
    "Francia": "🇫🇷", "Senegal": "🇸🇳", "Irak": "🇮🇶", "Noruega": "🇳🇴",
    "Argentina": "🇦🇷", "Argelia": "🇩🇿", "Austria": "🇦🇹", "Jordania": "🇯🇴",
    "Portugal": "🇵🇹", "RD Congo": "🇨🇩", "Uzbekistán": "🇺🇿", "Colombia": "🇨🇴",
    "Inglaterra": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "Croacia": "🇭🇷", "Ghana": "🇬🇭", "Panamá": "🇵🇦",
}


def flag(team: str, html: bool = True) -> str:
    """Devuelve la bandera del equipo. Con html=True envuelta en span con el font polyfill."""
    emoji = FLAGS.get(team, "🏳️")
    if html:
        return f'<span class="flag">{emoji}</span>'
    return emoji


def inject_css():
    """CSS global: polyfill de banderas para Windows + estilos de tarjetas y tema."""
    st.markdown(
        f"""
        <style>
        /* Polyfill: banderas emoji en Windows (Chrome/Edge no las renderizan nativo) */
        @font-face {{
            font-family: "Twemoji Country Flags";
            unicode-range: U+1F1E6-1F1FF, U+1F3F4, U+E0062-E0063, U+E0065, U+E0067,
                           U+E006C, U+E006E, U+E0073-E0074, U+E0077, U+E007F;
            src: url('https://cdn.jsdelivr.net/npm/country-flag-emoji-polyfill@0.1/dist/TwemojiCountryFlags.woff2') format('woff2');
        }}
        .flag {{
            font-family: "Twemoji Country Flags", "Segoe UI Emoji", sans-serif;
        }}

        /* Hero con gradiente tricolor */
        .wc-hero {{
            background: linear-gradient(120deg, {GREEN} 0%, {BLUE} 50%, {RED} 100%);
            border-radius: 14px;
            padding: 28px 32px;
            margin-bottom: 18px;
            color: white;
        }}
        .wc-hero h1 {{
            margin: 0;
            font-size: 2rem;
            color: white;
        }}
        .wc-hero p {{
            margin: 6px 0 0 0;
            opacity: 0.92;
            font-size: 1.02rem;
        }}

        /* Tarjeta de partido */
        .match-card {{
            border: 1px solid #e3e8ef;
            border-radius: 12px;
            padding: 16px 18px 12px 18px;
            margin-bottom: 12px;
            background: white;
            box-shadow: 0 1px 4px rgba(22, 33, 62, 0.07);
            transition: box-shadow 0.15s ease;
        }}
        .match-card:hover {{
            box-shadow: 0 4px 14px rgba(22, 33, 62, 0.14);
        }}
        .match-teams {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
        }}
        .match-team {{
            flex: 1;
            font-weight: 600;
            font-size: 1.02rem;
            color: {DARK};
        }}
        .match-team .flag {{ font-size: 1.4rem; }}
        .match-team.right {{ text-align: right; }}
        .score-badge {{
            background: {DARK};
            color: white;
            font-weight: 700;
            font-size: 1.15rem;
            border-radius: 9px;
            padding: 5px 14px;
            white-space: nowrap;
        }}
        .match-meta {{
            color: #6b7486;
            font-size: 0.82rem;
            margin-top: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        /* Barra de probabilidades apilada */
        .prob-bar {{
            display: flex;
            height: 22px;
            border-radius: 6px;
            overflow: hidden;
            margin-top: 10px;
            font-size: 0.74rem;
            font-weight: 700;
            color: white;
        }}
        .prob-bar > div {{
            display: flex;
            align-items: center;
            justify-content: center;
            white-space: nowrap;
            overflow: hidden;
        }}
        .prob-a {{ background: {GREEN}; }}
        .prob-e {{ background: {DRAW}; }}
        .prob-b {{ background: {RED}; }}

        /* Badge de confianza */
        .conf-badge {{
            border-radius: 20px;
            padding: 2px 10px;
            font-size: 0.75rem;
            font-weight: 700;
            color: white;
        }}
        .conf-high {{ background: {GREEN}; }}
        .conf-mid {{ background: #e8a200; }}
        .conf-low {{ background: {DRAW}; }}

        /* Tarjetas de métricas resumen */
        .stat-card {{
            background: linear-gradient(150deg, #f4f8fc 0%, #eef2f8 100%);
            border: 1px solid #e3e8ef;
            border-radius: 12px;
            padding: 14px 16px;
            text-align: center;
        }}
        .stat-card .v {{
            font-size: 1.5rem;
            font-weight: 800;
            color: {BLUE};
        }}
        .stat-card .l {{
            font-size: 0.8rem;
            color: #6b7486;
            margin-top: 2px;
        }}

        /* Header de partido en vista detalle */
        .detail-header {{
            background: linear-gradient(120deg, rgba(10,161,78,0.10) 0%, rgba(14,76,146,0.10) 50%, rgba(213,43,30,0.10) 100%);
            border: 1px solid #e3e8ef;
            border-radius: 14px;
            padding: 22px 26px;
            margin-bottom: 16px;
        }}
        .detail-teams {{
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .detail-team {{
            flex: 1;
            text-align: center;
        }}
        .detail-team .flag {{ font-size: 3rem; display: block; }}
        .detail-team .name {{
            font-size: 1.25rem;
            font-weight: 800;
            color: {DARK};
            margin-top: 4px;
        }}
        .detail-team .sub {{
            font-size: 0.8rem;
            color: #6b7486;
        }}
        .detail-vs {{
            font-size: 1.3rem;
            font-weight: 800;
            color: {BLUE};
            padding: 0 18px;
        }}
        .detail-meta {{
            text-align: center;
            color: #6b7486;
            font-size: 0.88rem;
            margin-top: 12px;
        }}

        /* Etiqueta de jornada */
        .jornada-label {{
            font-size: 0.85rem;
            font-weight: 700;
            color: {BLUE};
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin: 14px 0 6px 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str = ""):
    st.markdown(
        f'<div class="wc-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def conf_badge(conf: float) -> str:
    cls = "conf-high" if conf >= 40 else ("conf-mid" if conf >= 20 else "conf-low")
    return f'<span class="conf-badge {cls}">{conf:.0f}% conf.</span>'


def prob_stacked_bar(pa: float, pe: float, pb: float) -> str:
    """Barra apilada tricolor. Recibe probabilidades 0-1."""
    pa_pct, pe_pct, pb_pct = pa * 100, pe * 100, pb * 100
    seg_a = f'<div class="prob-a" style="width:{pa_pct}%">{pa_pct:.0f}%</div>' if pa_pct >= 8 else f'<div class="prob-a" style="width:{pa_pct}%"></div>'
    seg_e = f'<div class="prob-e" style="width:{pe_pct}%">{pe_pct:.0f}%</div>' if pe_pct >= 8 else f'<div class="prob-e" style="width:{pe_pct}%"></div>'
    seg_b = f'<div class="prob-b" style="width:{pb_pct}%">{pb_pct:.0f}%</div>' if pb_pct >= 8 else f'<div class="prob-b" style="width:{pb_pct}%"></div>'
    return f'<div class="prob-bar">{seg_a}{seg_e}{seg_b}</div>'


def match_card(row) -> str:
    """
    Tarjeta HTML de un partido. `row` es un dict/Series con:
    Equipo A, Equipo B, Fecha, Sede, Ciudad, prob_win_a, prob_draw, prob_win_b,
    pred_score_a, pred_score_b, Confianza.
    """
    team_a, team_b = row["Equipo A"], row["Equipo B"]
    has_pred = row["prob_win_a"] > 0 or row["prob_draw"] > 0

    if has_pred and row["pred_score_a"] >= 0:
        score = f"{int(row['pred_score_a'])} - {int(row['pred_score_b'])}"
    else:
        score = "vs"

    bar = prob_stacked_bar(row["prob_win_a"], row["prob_draw"], row["prob_win_b"]) if has_pred else ""
    conf = conf_badge(row["Confianza"]) if has_pred else ""

    return f"""
    <div class="match-card">
      <div class="match-teams">
        <div class="match-team">{flag(team_a)} {team_a}</div>
        <div class="score-badge">{score}</div>
        <div class="match-team right">{team_b} {flag(team_b)}</div>
      </div>
      {bar}
      <div class="match-meta">
        <span>📅 {row.get('Fecha', '')} · 🏟️ {row.get('Sede', '')} ({row.get('Ciudad', '')})</span>
        {conf}
      </div>
    </div>
    """


def stat_card(value: str, label: str) -> str:
    return f'<div class="stat-card"><div class="v">{value}</div><div class="l">{label}</div></div>'
