import csv
import sqlite3
import tempfile
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
source_file = project_dir / "data" / "RAW_recipes.csv"
database_file = project_dir / "data" / "recetas.db"

columns = {
    "id": "Id",
    "name": "nombre",
    "minutes": "tiempo",
    "submitted": "creacion",
    "steps": "elaboracion",
    "description": "descripcion",
    "ingredients": "ingredientes",
}

if database_file.exists():
    print(f"Ya existe; no se sobrescribirá: {database_file}")
    raise SystemExit(0)

with source_file.open("r", encoding="utf-8", newline="") as source:
    reader = csv.DictReader(source)
    missing = set(columns) - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"Faltan columnas en el CSV de origen: {', '.join(sorted(missing))}")

    with tempfile.TemporaryDirectory(dir=source_file.parent) as temp_dir:
        temporary_database = Path(temp_dir) / database_file.name
        with sqlite3.connect(temporary_database) as connection:
            connection.execute(
                """
                CREATE TABLE recetas (
                    Id INTEGER PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    tiempo INTEGER NOT NULL,
                    creacion TEXT NOT NULL,
                    elaboracion TEXT NOT NULL,
                    descripcion TEXT,
                    ingredientes TEXT NOT NULL
                )
                """
            )
            insert_sql = (
                f"INSERT INTO recetas ({', '.join(columns.values())}) "
                f"VALUES ({', '.join('?' for _ in columns)})"
            )
            connection.executemany(
                insert_sql,
                (
                    (
                        int(row["id"]),
                        row["name"],
                        int(row["minutes"]),
                        row["submitted"],
                        row["steps"],
                        row["description"],
                        row["ingredients"],
                    )
                    for row in reader
                ),
            )
        temporary_database.replace(database_file)

print(f"Base de datos generada: {database_file}")