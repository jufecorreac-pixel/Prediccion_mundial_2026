"""
Carga el CSV de resultados históricos de fútbol internacional (Kaggle).
Dataset: https://www.kaggle.com/datasets/martj42/international-football-results-from-1872-to-2023
Archivo esperado: data/raw/results.csv
Columnas: date, home_team, away_team, home_score, away_score, tournament, city, country, neutral
"""
import sys
import csv
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import RAW_DATA_DIR
from data.database import get_connection

CSV_PATH = RAW_DATA_DIR / "results.csv"

# Mapa de nombres para unificar el dataset de Kaggle con los nombres usados en el seed
NAME_MAP = {
    "United States":              "Estados Unidos",
    "South Korea":                "Corea del Sur",
    "Netherlands":                "Países Bajos",
    "Ivory Coast":                "Costa de Marfil",
    "Germany":                    "Alemania",
    "France":                     "Francia",
    "England":                    "Inglaterra",
    "Spain":                      "España",
    "Brazil":                     "Brasil",
    "Portugal":                   "Portugal",
    "Belgium":                    "Bélgica",
    "Japan":                      "Japón",
    "Morocco":                    "Marruecos",
    "Saudi Arabia":               "Arabia Saudita",
    "Switzerland":                "Suiza",
    "Denmark":                    "Dinamarca",
    "Poland":                     "Polonia",
    "Sweden":                     "Suecia",
    "Turkey":                     "Turquía",
    "Ukraine":                    "Ucrania",
    "Romania":                    "Rumania",
    "Slovakia":                   "Eslovaquia",
    "New Zealand":                "Nueva Zelanda",
    "Algeria":                    "Argelia",
    "Costa Rica":                 "Costa Rica",
    "Hungary":                    "Hungría",
    "Canada":                     "Canadá",
    "Panama":                     "Panamá",
    "Honduras":                   "Honduras",
    "Venezuela":                  "Venezuela",
    "Paraguay":                   "Paraguay",
    "Bolivia":                    "Bolivia",
    "Serbia":                     "Serbia",
    "Croatia":                    "Croacia",
    "Austria":                    "Austria",
    "Colombia":                   "Colombia",
    "Ecuador":                    "Ecuador",
    "Uruguay":                    "Uruguay",
    "Argentina":                  "Argentina",
    "Mexico":                     "México",
    "Senegal":                    "Senegal",
    "Ghana":                      "Ghana",
    "Nigeria":                    "Nigeria",
    "Cameroon":                   "Camerún",
    "Egypt":                      "Egipto",
    "Iran":                       "Irán",
    "Australia":                  "Australia",
    "Chile":                      "Chile",
    "Kenya":                      "Kenia",
    "Italy":                      "Italia",
    "Germany DR":                 "Alemania",
    "Germany FR":                 "Alemania",
    "Dutch East Indies":          None,
    "Korea Republic":             "Corea del Sur",
    "Slovak Republic":            "Eslovaquia",
    # Participantes WC2026 (nombres en español usados en el seed)
    "South Africa":               "Sudáfrica",
    "Czechia":                    "Chequia",
    "Czech Republic":             "Chequia",
    "Czechoslovakia":             "Chequia",
    "Bosnia and Herzegovina":     "Bosnia y Herzegovina",
    "Qatar":                      "Catar",
    "Haiti":                      "Haití",
    "Scotland":                   "Escocia",
    "Curaçao":                    "Curazao",
    "Curacao":                    "Curazao",
    "Tunisia":                    "Túnez",
    "Cape Verde":                 "Cabo Verde",
    "Iraq":                       "Irak",
    "Norway":                     "Noruega",
    "Jordan":                     "Jordania",
    "Uzbekistan":                 "Uzbekistán",
    "DR Congo":                   "RD Congo",
    "Congo DR":                   "RD Congo",
    "Zaire":                      "RD Congo",
    "Türkiye":                    "Turquía",
}

WC_TOURNAMENTS = {
    "FIFA World Cup",
    "FIFA World Cup qualification",
    "Copa América",
    "UEFA Euro",
    "Africa Cup of Nations",
    "AFC Asian Cup",
    "CONCACAF Gold Cup",
    "FIFA Confederations Cup",
    "UEFA Nations League",
}


def normalize_name(name: str) -> str:
    return NAME_MAP.get(name, name)


def load_historical_csv():
    if not CSV_PATH.exists():
        print(f"[HISTORICAL] Archivo no encontrado: {CSV_PATH}")
        print("  -> Descarga el CSV de Kaggle y colócalo en data/raw/results.csv")
        return 0

    rows = []
    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            team_a = normalize_name(row["home_team"])
            team_b = normalize_name(row["away_team"])
            if team_a is None or team_b is None:
                continue
            try:
                score_a = int(row["home_score"])
                score_b = int(row["away_score"])
            except (ValueError, KeyError):
                continue
            rows.append((
                row["date"],
                team_a,
                team_b,
                score_a,
                score_b,
                row.get("tournament", ""),
                row.get("city", ""),
                row.get("country", ""),
                1 if row.get("neutral", "FALSE").upper() == "TRUE" else 0,
            ))

    with get_connection() as conn:
        conn.execute("DELETE FROM historical_matches")
        conn.executemany(
            """INSERT INTO historical_matches
               (match_date, team_a, team_b, score_a, score_b, tournament, city, country, neutral)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            rows
        )
    print(f"[HISTORICAL] {len(rows):,} partidos cargados en historical_matches.")
    return len(rows)


if __name__ == "__main__":
    load_historical_csv()
