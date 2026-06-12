"""
Datos fijos del Mundial 2026: grupos, equipos, fixtures y estadísticas base.
Fuentes: sorteo oficial FIFA (5-dic-2025, Washington D.C.), calendario oficial
verificado con FIFA.com / ESPN / Al Jazeera (11-jun-2026).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from data.database import get_connection

# 48 equipos clasificados con datos de referencia
# (ranking FIFA aprox. nov-2025, Elo estimado, valor de mercado en millones EUR)
TEAMS = [
    # name, country_code, confederation, fifa_ranking, elo_rating, market_value_m, avg_age, wc_appearances
    # Grupo A
    ("México",               "MEX", "CONCACAF", 14,  1842, 300,  26.8, 17),
    ("Sudáfrica",            "RSA", "CAF",      59,  1670, 60,   26.5, 4),
    ("Corea del Sur",        "KOR", "AFC",      22,  1810, 250,  27.0, 11),
    ("Chequia",              "CZE", "UEFA",     42,  1720, 250,  26.5, 9),
    # Grupo B
    ("Canadá",               "CAN", "CONCACAF", 28,  1730, 180,  26.2, 3),
    ("Bosnia y Herzegovina", "BIH", "UEFA",     70,  1640, 120,  27.5, 1),
    ("Catar",                "QAT", "AFC",      52,  1680, 70,   27.0, 2),
    ("Suiza",                "SUI", "UEFA",     17,  1835, 350,  28.5, 12),
    # Grupo C
    ("Brasil",               "BRA", "CONMEBOL", 5,   1980, 950,  27.1, 22),
    ("Marruecos",            "MAR", "CAF",      11,  1860, 250,  26.5, 6),
    ("Haití",                "HAI", "CONCACAF", 84,  1560, 25,   26.8, 1),
    ("Escocia",              "SCO", "UEFA",     38,  1735, 200,  27.2, 8),
    # Grupo D
    ("Estados Unidos",       "USA", "CONCACAF", 15,  1850, 350,  25.5, 11),
    ("Paraguay",             "PAR", "CONMEBOL", 39,  1700, 100,  26.0, 8),
    ("Australia",            "AUS", "AFC",      26,  1795, 180,  27.5, 6),
    ("Turquía",              "TUR", "UEFA",     26,  1750, 280,  26.2, 2),
    # Grupo E
    ("Alemania",             "GER", "UEFA",     9,   1925, 800,  26.5, 20),
    ("Curazao",              "CUW", "CONCACAF", 82,  1570, 20,   27.5, 0),
    ("Costa de Marfil",      "CIV", "CAF",      42,  1705, 130,  26.5, 3),
    ("Ecuador",              "ECU", "CONMEBOL", 23,  1790, 150,  25.5, 4),
    # Grupo F
    ("Países Bajos",         "NED", "UEFA",     7,   1934, 700,  27.3, 11),
    ("Japón",                "JPN", "AFC",      18,  1846, 280,  26.0, 7),
    ("Suecia",               "SWE", "UEFA",     40,  1760, 280,  27.5, 12),
    ("Túnez",                "TUN", "CAF",      43,  1700, 70,   27.0, 6),
    # Grupo G
    ("Bélgica",              "BEL", "UEFA",     8,   1921, 650,  30.1, 14),
    ("Egipto",               "EGY", "CAF",      32,  1748, 120,  28.2, 3),
    ("Irán",                 "IRN", "AFC",      21,  1798, 80,   27.8, 6),
    ("Nueva Zelanda",        "NZL", "OFC",      86,  1580, 50,   27.8, 2),
    # Grupo H
    ("España",               "ESP", "UEFA",     1,   2008, 1050, 25.9, 16),
    ("Cabo Verde",           "CPV", "CAF",      68,  1620, 30,   27.5, 0),
    ("Arabia Saudita",       "KSA", "AFC",      60,  1670, 90,   26.5, 6),
    ("Uruguay",              "URU", "CONMEBOL", 16,  1883, 350,  27.2, 14),
    # Grupo I
    ("Francia",              "FRA", "UEFA",     3,   2044, 1100, 26.8, 16),
    ("Senegal",              "SEN", "CAF",      19,  1805, 200,  26.8, 4),
    ("Irak",                 "IRQ", "AFC",      57,  1650, 40,   26.5, 1),
    ("Noruega",              "NOR", "UEFA",     29,  1780, 350,  25.8, 3),
    # Grupo J
    ("Argentina",            "ARG", "CONMEBOL", 2,   2072, 900,  27.5, 18),
    ("Argelia",              "ALG", "CAF",      35,  1742, 120,  27.5, 4),
    ("Austria",              "AUT", "UEFA",     24,  1790, 300,  26.8, 7),
    ("Jordania",             "JOR", "AFC",      64,  1630, 30,   27.0, 0),
    # Grupo K
    ("Portugal",             "POR", "UEFA",     6,   1963, 800,  28.0, 8),
    ("RD Congo",             "COD", "CAF",      56,  1660, 80,   26.8, 1),
    ("Uzbekistán",           "UZB", "AFC",      55,  1665, 50,   26.0, 0),
    ("Colombia",             "COL", "CONMEBOL", 13,  1878, 350,  27.0, 7),
    # Grupo L
    ("Inglaterra",           "ENG", "UEFA",     4,   1985, 1200, 26.2, 16),
    ("Croacia",              "CRO", "UEFA",     10,  1901, 280,  29.5, 7),
    ("Ghana",                "GHA", "CAF",      73,  1680, 120,  26.0, 5),
    ("Panamá",               "PAN", "CONCACAF", 30,  1640, 50,   27.5, 2),
]

# Grupos oficiales del Mundial 2026 (sorteo 5-dic-2025, Kennedy Center, Washington D.C.)
GROUPS = {
    "A": ["México", "Sudáfrica", "Corea del Sur", "Chequia"],
    "B": ["Canadá", "Bosnia y Herzegovina", "Catar", "Suiza"],
    "C": ["Brasil", "Marruecos", "Haití", "Escocia"],
    "D": ["Estados Unidos", "Paraguay", "Australia", "Turquía"],
    "E": ["Alemania", "Curazao", "Costa de Marfil", "Ecuador"],
    "F": ["Países Bajos", "Japón", "Suecia", "Túnez"],
    "G": ["Bélgica", "Egipto", "Irán", "Nueva Zelanda"],
    "H": ["España", "Cabo Verde", "Arabia Saudita", "Uruguay"],
    "I": ["Francia", "Senegal", "Irak", "Noruega"],
    "J": ["Argentina", "Argelia", "Austria", "Jordania"],
    "K": ["Portugal", "RD Congo", "Uzbekistán", "Colombia"],
    "L": ["Inglaterra", "Croacia", "Ghana", "Panamá"],
}

# Calendario oficial de la fase de grupos (72 partidos)
# J1: 11-17 jun | J2: 18-23 jun | J3: 24-27 jun (finales simultáneas por bloque)
# Format: (group, matchday, team_a, team_b, date, venue, city)
FIXTURES = [
    # Grupo A
    ("A", 1, "México",               "Sudáfrica",      "2026-06-11", "Estadio Azteca",          "Ciudad de México"),
    ("A", 1, "Corea del Sur",        "Chequia",        "2026-06-11", "Estadio Akron",           "Guadalajara"),
    ("A", 2, "Chequia",              "Sudáfrica",      "2026-06-18", "Mercedes-Benz Stadium",   "Atlanta"),
    ("A", 2, "México",               "Corea del Sur",  "2026-06-18", "Estadio Akron",           "Guadalajara"),
    ("A", 3, "Chequia",              "México",         "2026-06-24", "Estadio Azteca",          "Ciudad de México"),
    ("A", 3, "Sudáfrica",            "Corea del Sur",  "2026-06-24", "Estadio BBVA",            "Monterrey"),

    # Grupo B
    ("B", 1, "Canadá",               "Bosnia y Herzegovina", "2026-06-12", "BMO Field",         "Toronto"),
    ("B", 1, "Catar",                "Suiza",          "2026-06-13", "Levi's Stadium",          "San Francisco"),
    ("B", 2, "Suiza",                "Bosnia y Herzegovina", "2026-06-18", "SoFi Stadium",      "Los Angeles"),
    ("B", 2, "Canadá",               "Catar",          "2026-06-18", "BC Place",                "Vancouver"),
    ("B", 3, "Suiza",                "Canadá",         "2026-06-24", "BC Place",                "Vancouver"),
    ("B", 3, "Bosnia y Herzegovina", "Catar",          "2026-06-24", "Lumen Field",             "Seattle"),

    # Grupo C
    ("C", 1, "Brasil",               "Marruecos",      "2026-06-13", "MetLife Stadium",         "New York"),
    ("C", 1, "Haití",                "Escocia",        "2026-06-13", "Gillette Stadium",        "Boston"),
    ("C", 2, "Escocia",              "Marruecos",      "2026-06-19", "Gillette Stadium",        "Boston"),
    ("C", 2, "Brasil",               "Haití",          "2026-06-19", "Lincoln Financial Field", "Filadelfia"),
    ("C", 3, "Escocia",              "Brasil",         "2026-06-24", "Hard Rock Stadium",       "Miami"),
    ("C", 3, "Marruecos",            "Haití",          "2026-06-24", "Mercedes-Benz Stadium",   "Atlanta"),

    # Grupo D
    ("D", 1, "Estados Unidos",       "Paraguay",       "2026-06-12", "SoFi Stadium",            "Los Angeles"),
    ("D", 1, "Australia",            "Turquía",        "2026-06-13", "BC Place",                "Vancouver"),
    ("D", 2, "Estados Unidos",       "Australia",      "2026-06-19", "Lumen Field",             "Seattle"),
    ("D", 2, "Turquía",              "Paraguay",       "2026-06-19", "Levi's Stadium",          "San Francisco"),
    ("D", 3, "Turquía",              "Estados Unidos", "2026-06-25", "SoFi Stadium",            "Los Angeles"),
    ("D", 3, "Paraguay",             "Australia",      "2026-06-25", "Levi's Stadium",          "San Francisco"),

    # Grupo E
    ("E", 1, "Alemania",             "Curazao",        "2026-06-14", "NRG Stadium",             "Houston"),
    ("E", 1, "Costa de Marfil",      "Ecuador",        "2026-06-14", "Lincoln Financial Field", "Filadelfia"),
    ("E", 2, "Alemania",             "Costa de Marfil","2026-06-20", "BMO Field",               "Toronto"),
    ("E", 2, "Ecuador",              "Curazao",        "2026-06-20", "Arrowhead Stadium",       "Kansas City"),
    ("E", 3, "Ecuador",              "Alemania",       "2026-06-25", "MetLife Stadium",         "New York"),
    ("E", 3, "Curazao",              "Costa de Marfil","2026-06-25", "Lincoln Financial Field", "Filadelfia"),

    # Grupo F
    ("F", 1, "Países Bajos",         "Japón",          "2026-06-14", "AT&T Stadium",            "Dallas"),
    ("F", 1, "Suecia",               "Túnez",          "2026-06-14", "Estadio BBVA",            "Monterrey"),
    ("F", 2, "Países Bajos",         "Suecia",         "2026-06-20", "NRG Stadium",             "Houston"),
    ("F", 2, "Túnez",                "Japón",          "2026-06-20", "Estadio BBVA",            "Monterrey"),
    ("F", 3, "Japón",                "Suecia",         "2026-06-25", "AT&T Stadium",            "Dallas"),
    ("F", 3, "Túnez",                "Países Bajos",   "2026-06-25", "Arrowhead Stadium",       "Kansas City"),

    # Grupo G
    ("G", 1, "Bélgica",              "Egipto",         "2026-06-15", "BC Place",                "Vancouver"),
    ("G", 1, "Irán",                 "Nueva Zelanda",  "2026-06-15", "SoFi Stadium",            "Los Angeles"),
    ("G", 2, "Bélgica",              "Irán",           "2026-06-21", "SoFi Stadium",            "Los Angeles"),
    ("G", 2, "Nueva Zelanda",        "Egipto",         "2026-06-21", "BC Place",                "Vancouver"),
    ("G", 3, "Egipto",               "Irán",           "2026-06-26", "Lumen Field",             "Seattle"),
    ("G", 3, "Nueva Zelanda",        "Bélgica",        "2026-06-26", "BC Place",                "Vancouver"),

    # Grupo H
    ("H", 1, "España",               "Cabo Verde",     "2026-06-15", "Mercedes-Benz Stadium",   "Atlanta"),
    ("H", 1, "Arabia Saudita",       "Uruguay",        "2026-06-15", "Hard Rock Stadium",       "Miami"),
    ("H", 2, "España",               "Arabia Saudita", "2026-06-21", "Mercedes-Benz Stadium",   "Atlanta"),
    ("H", 2, "Uruguay",              "Cabo Verde",     "2026-06-21", "Hard Rock Stadium",       "Miami"),
    ("H", 3, "Cabo Verde",           "Arabia Saudita", "2026-06-26", "NRG Stadium",             "Houston"),
    ("H", 3, "Uruguay",              "España",         "2026-06-26", "Estadio Akron",           "Guadalajara"),

    # Grupo I
    ("I", 1, "Francia",              "Senegal",        "2026-06-16", "MetLife Stadium",         "New York"),
    ("I", 1, "Irak",                 "Noruega",        "2026-06-16", "Gillette Stadium",        "Boston"),
    ("I", 2, "Francia",              "Irak",           "2026-06-22", "Lincoln Financial Field", "Filadelfia"),
    ("I", 2, "Noruega",              "Senegal",        "2026-06-22", "MetLife Stadium",         "New York"),
    ("I", 3, "Noruega",              "Francia",        "2026-06-26", "Gillette Stadium",        "Boston"),
    ("I", 3, "Senegal",              "Irak",           "2026-06-26", "BMO Field",               "Toronto"),

    # Grupo J
    ("J", 1, "Argentina",            "Argelia",        "2026-06-16", "Arrowhead Stadium",       "Kansas City"),
    ("J", 1, "Austria",              "Jordania",       "2026-06-16", "Levi's Stadium",          "San Francisco"),
    ("J", 2, "Argentina",            "Austria",        "2026-06-22", "AT&T Stadium",            "Dallas"),
    ("J", 2, "Jordania",             "Argelia",        "2026-06-22", "Levi's Stadium",          "San Francisco"),
    ("J", 3, "Argelia",              "Austria",        "2026-06-27", "Arrowhead Stadium",       "Kansas City"),
    ("J", 3, "Jordania",             "Argentina",      "2026-06-27", "AT&T Stadium",            "Dallas"),

    # Grupo K
    ("K", 1, "Portugal",             "RD Congo",       "2026-06-17", "NRG Stadium",             "Houston"),
    ("K", 1, "Uzbekistán",           "Colombia",       "2026-06-17", "Estadio Azteca",          "Ciudad de México"),
    ("K", 2, "Portugal",             "Uzbekistán",     "2026-06-23", "NRG Stadium",             "Houston"),
    ("K", 2, "Colombia",             "RD Congo",       "2026-06-23", "Estadio Akron",           "Guadalajara"),
    ("K", 3, "Colombia",             "Portugal",       "2026-06-27", "Hard Rock Stadium",       "Miami"),
    ("K", 3, "RD Congo",             "Uzbekistán",     "2026-06-27", "Mercedes-Benz Stadium",   "Atlanta"),

    # Grupo L
    ("L", 1, "Inglaterra",           "Croacia",        "2026-06-17", "AT&T Stadium",            "Dallas"),
    ("L", 1, "Ghana",                "Panamá",         "2026-06-17", "BMO Field",               "Toronto"),
    ("L", 2, "Inglaterra",           "Ghana",          "2026-06-23", "Gillette Stadium",        "Boston"),
    ("L", 2, "Panamá",               "Croacia",        "2026-06-23", "BMO Field",               "Toronto"),
    ("L", 3, "Panamá",               "Inglaterra",     "2026-06-27", "MetLife Stadium",         "New York"),
    ("L", 3, "Croacia",              "Ghana",          "2026-06-27", "Lincoln Financial Field", "Filadelfia"),
]


def seed_teams():
    with get_connection() as conn:
        conn.execute("DELETE FROM teams")
        conn.executemany(
            """INSERT INTO teams
               (name, country_code, confederation, fifa_ranking, elo_rating,
                market_value_m, avg_age, wc_appearances)
               VALUES (?,?,?,?,?,?,?,?)""",
            TEAMS
        )
    print(f"[SEED] {len(TEAMS)} equipos insertados.")


def seed_fixtures():
    with get_connection() as conn:
        conn.execute("DELETE FROM wc2026_fixtures")
        conn.executemany(
            """INSERT INTO wc2026_fixtures
               (group_name, match_day, team_a, team_b, match_date, venue, city)
               VALUES (?,?,?,?,?,?,?)""",
            FIXTURES
        )
    print(f"[SEED] {len(FIXTURES)} fixtures insertados.")


if __name__ == "__main__":
    seed_teams()
    seed_fixtures()
