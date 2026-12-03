"""Cria banco SQLite com chaves e importa os sete arquivos JSONL.

O cadastro de comodidades é normalizado para hotel_amenities. Os demais
campos de origem são mantidos para preservar os dados usados nos notebooks.
"""

from pathlib import Path
import sqlite3

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "dados"
DB_PATH = ROOT / "banco" / "hoteis.db"
DATE_COLUMNS = {
    "date",
    "week_start",
    "review_date",
    "stay_date",
}
TABLES = [
    "hotels",
    "room_types",
    "daily_market",
    "weekly_performance",
    "rate_decisions",
    "review_scenarios",
    "reviews",
]


def load_tables():
    """Lê tabelas JSONL e normaliza as datas para o formato ISO."""
    data = {}
    for name in TABLES:
        path = DATA_DIR / f"{name}.jsonl"
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo de dados obrigatório ausente: {path}")
        frame = pd.read_json(path, lines=True)
        for column in DATE_COLUMNS.intersection(frame.columns):
            frame[column] = pd.to_datetime(frame[column], errors="raise").dt.strftime("%Y-%m-%d")
        data[name] = frame
    return data


def sqlite_type(series):
    """Converte o tipo Pandas em um tipo SQLite compatível."""
    if pd.api.types.is_bool_dtype(series) or pd.api.types.is_integer_dtype(series):
        return "INTEGER"
    if pd.api.types.is_numeric_dtype(series):
        return "REAL"
    return "TEXT"


def create_table_sql(name, frame):
    """Monta o DDL conservando as colunas da origem e aplicando chaves."""
    columns = frame.drop(columns=["amenities"], errors="ignore").columns
    required_columns = {
        "hotels": {"hotel_id"},
        "room_types": {"room_type_id", "hotel_id"},
        "daily_market": {"hotel_id", "date"},
        "weekly_performance": {"hotel_id", "week_start"},
        "rate_decisions": {"decision_id", "hotel_id", "week_start"},
        "review_scenarios": {"scenario_id"},
        "reviews": {"review_id", "hotel_id", "week_start", "scenario_id", "rating"},
    }
    definitions = [
        f'"{column}" {sqlite_type(frame[column])}'
        + (" NOT NULL" if column in required_columns[name] else "")
        for column in columns
    ]

    if name == "hotels":
        definitions.extend(['PRIMARY KEY ("hotel_id")'])
    elif name == "room_types":
        definitions.extend([
            'PRIMARY KEY ("room_type_id")',
            'FOREIGN KEY ("hotel_id") REFERENCES hotels("hotel_id")',
        ])
    elif name == "daily_market":
        definitions.extend([
            'PRIMARY KEY ("hotel_id", "date")',
            'FOREIGN KEY ("hotel_id") REFERENCES hotels("hotel_id")',
        ])
    elif name == "weekly_performance":
        definitions.extend([
            'PRIMARY KEY ("hotel_id", "week_start")',
            'FOREIGN KEY ("hotel_id") REFERENCES hotels("hotel_id")',
        ])
    elif name == "rate_decisions":
        definitions.extend([
            'PRIMARY KEY ("decision_id")',
            'UNIQUE ("hotel_id", "week_start")',
            'FOREIGN KEY ("hotel_id") REFERENCES hotels("hotel_id")',
            'FOREIGN KEY ("hotel_id", "week_start") '
            'REFERENCES weekly_performance("hotel_id", "week_start")',
        ])
    elif name == "review_scenarios":
        definitions.extend(['PRIMARY KEY ("scenario_id")'])
    elif name == "reviews":
        definitions.extend([
            'PRIMARY KEY ("review_id")',
            'CHECK ("rating" BETWEEN 1 AND 5)',
            'FOREIGN KEY ("hotel_id") REFERENCES hotels("hotel_id")',
            'FOREIGN KEY ("scenario_id") REFERENCES review_scenarios("scenario_id")',
            'FOREIGN KEY ("hotel_id", "week_start") '
            'REFERENCES weekly_performance("hotel_id", "week_start")',
        ])

    return f'CREATE TABLE "{name}" ({", ".join(definitions)})'


def main():
    """Recria o banco derivado, importa dados e valida as relações."""
    tables = load_tables()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        for name in TABLES:
            connection.execute(create_table_sql(name, tables[name]))

        # Parents must be inserted before their child records.
        insert_order = [
            "hotels",
            "review_scenarios",
            "room_types",
            "daily_market",
            "weekly_performance",
            "rate_decisions",
            "reviews",
        ]
        for name in insert_order:
            frame = tables[name].drop(columns=["amenities"], errors="ignore")
            frame.to_sql(name, connection, if_exists="append", index=False)

        amenities = [
            {"hotel_id": row.hotel_id, "amenity": amenity}
            for row in tables["hotels"].itertuples()
            for amenity in row.amenities
        ]
        connection.execute(
            """CREATE TABLE hotel_amenities (
                hotel_id TEXT NOT NULL REFERENCES hotels(hotel_id),
                amenity TEXT NOT NULL,
                PRIMARY KEY (hotel_id, amenity)
            )"""
        )
        pd.DataFrame(amenities).to_sql(
            "hotel_amenities", connection, if_exists="append", index=False
        )

        connection.commit()
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        foreign_key_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
        print(f"Banco criado: {DB_PATH}")
        print(f"Integridade: {integrity}")
        print(f"Erros de chave estrangeira: {len(foreign_key_errors)}")
        if integrity != "ok" or foreign_key_errors:
            raise sqlite3.DatabaseError(
                f"Validação do banco falhou: {integrity}; {foreign_key_errors[:5]}"
            )
    finally:
        connection.close()


if __name__ == "__main__":
    main()
