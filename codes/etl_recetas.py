import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

import pandas as pd
import requests


API_URL = "https://dummyjson.com/recipes"
PAGE_SIZE = 30
TIMEOUT_SECONDS = 20
USER_AGENT = "PontIA-RecipeETL/1.0"
DATABASE_FILE = Path(__file__).resolve().parent.parent / "data" / "recetas.db"
COLUMNAS_DESTINO = {
    "id": "Id",
    "name": "nombre",
    "prepTimeMinutes": "tiempo",
    "instructions": "elaboracion",
    "ingredients": "ingredientes",
    "cuisine": "Cocina",
}


def leer_recetas_api():
    recetas_origen: list[dict[str, Any]] = []
    total = 0
    skip = 0

    with requests.Session() as session:
        while True:
            try:
                response = session.get(
                    API_URL,
                    params={"limit": PAGE_SIZE, "skip": skip},
                    headers={"User-Agent": USER_AGENT},
                    timeout=TIMEOUT_SECONDS,
                )
                response.raise_for_status()
            except requests.exceptions.Timeout as error:
                raise TimeoutError(
                    f"Tiempo de espera agotado ({TIMEOUT_SECONDS}s) al leer recetas, "
                    f"skip={skip}."
                ) from error
            except requests.exceptions.ConnectionError as error:
                raise ConnectionError(
                    f"No se pudo conectar con DummyJSON al leer recetas, skip={skip}."
                ) from error
            except requests.exceptions.HTTPError as error:
                status_code = (
                    error.response.status_code
                    if error.response is not None
                    else "desconocido"
                )
                raise requests.exceptions.HTTPError(
                    f"DummyJSON respondió HTTP {status_code} al leer recetas, "
                    f"skip={skip}."
                ) from error

            try:
                payload = response.json()
            except requests.exceptions.JSONDecodeError as error:
                raise ValueError(
                    f"DummyJSON devolvió JSON inválido al leer recetas, skip={skip}."
                ) from error

            if not isinstance(payload, dict):
                raise ValueError("La respuesta de la API no es un objeto JSON.")

            pagina = payload.get("recipes")
            total_api = payload.get("total")
            if (
                not isinstance(pagina, list)
                or not isinstance(total_api, int)
                or isinstance(total_api, bool)
            ):
                raise ValueError("La respuesta no contiene 'recipes' y 'total' válidos.")
            if any(not isinstance(receta, dict) for receta in pagina):
                raise ValueError("La lista 'recipes' contiene elementos no válidos.")

            if skip == 0:
                total = total_api
            recetas_origen.extend(pagina)

            if len(recetas_origen) >= total:
                break
            if not pagina:
                raise ValueError(
                    "La API devolvió una página vacía antes de completar los datos."
                )

            skip += len(pagina)

    return recetas_origen


def transformar_recetas_dataframe(
    recetas_origen: list[dict[str, Any]],
) -> pd.DataFrame:
    dataframe_origen = pd.DataFrame.from_records(recetas_origen)
    columnas_faltantes = [
        columna for columna in COLUMNAS_DESTINO if columna not in dataframe_origen
    ]
    if columnas_faltantes:
        raise ValueError(
            "Faltan campos requeridos en las recetas de DummyJSON: "
            + ", ".join(columnas_faltantes)
        )

    return dataframe_origen.loc[:, list(COLUMNAS_DESTINO)].rename(
        columns=COLUMNAS_DESTINO
    )


def cargar_recetas_bd(
    dataframe: pd.DataFrame,
    database_file: Path = DATABASE_FILE,
) -> int:
    columnas_esperadas = list(COLUMNAS_DESTINO.values())
    if list(dataframe.columns) != columnas_esperadas:
        raise ValueError(
            "El DataFrame no tiene las columnas esperadas para la carga: "
            + ", ".join(columnas_esperadas)
        )
    if dataframe.empty:
        raise ValueError("El DataFrame está vacío; se cancela la carga para conservar la BD.")

    registros = dataframe.to_dict(orient="records")
    valores = []
    for numero, receta in enumerate(registros, start=1):
        if not isinstance(receta["elaboracion"], list) or not isinstance(
            receta["ingredientes"], list
        ):
            raise ValueError(
                f"Elaboración e ingredientes deben ser listas (receta {numero})."
            )
        valores.append(
            (
                receta["Id"],
                receta["nombre"],
                receta["tiempo"],
                json.dumps(receta["elaboracion"], ensure_ascii=False),
                json.dumps(receta["ingredientes"], ensure_ascii=False),
                receta["Cocina"],
            )
        )

    if not database_file.is_file():
        raise FileNotFoundError(f"No se encuentra la base de datos: {database_file}")

    try:
        database_uri = f"{database_file.resolve().as_uri()}?mode=rw"
        with closing(sqlite3.connect(database_uri, uri=True)) as connection:
            with connection:
                connection.execute("DELETE FROM recetas")
                connection.executemany(
                    """
                    INSERT INTO recetas (
                        Id, nombre, tiempo, elaboracion, ingredientes, Cocina
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    valores,
                )
    except sqlite3.Error as error:
        raise RuntimeError(
            f"No se pudo reemplazar el contenido de recetas en {database_file}."
        ) from error

    return len(valores)


def main():
    recetas_origen = leer_recetas_api()
    print(f"1. Extracción del API OK: {len(recetas_origen)} recetas leídas desde DummyJSON.")

    dataframe_temporal = transformar_recetas_dataframe(recetas_origen)
    print(f"\n2. Transformación terminada OK: DataFrame temporal con {len(dataframe_temporal)} filas.")
    recetas_cargadas = cargar_recetas_bd(dataframe_temporal)
    print(
        f"\n3. Carga en BD terminada OK: {recetas_cargadas} recetas cargadas; "
        "los datos anteriores se reemplazaron."
    )


if __name__ == "__main__":
    main()
