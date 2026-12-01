import logging
import os
import secrets
import sqlite3
from contextlib import closing
from dotenv import load_dotenv
import ast
from datetime import date
from pathlib import Path

from pydantic import ValidationError
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, Security
from fastapi.security import APIKeyHeader
from app.contratos import ListaRecetas, Receta, RecetaNueva, RecetaParcial

BASE_DATOS_RECETAS = (
    Path(__file__).resolve().parent / "data" / "recetas.db"
)

logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="API de Recetas", version="1.0")
load_dotenv()
API_KEY = os.environ.get("API_KEY")  # secreto: lo inyecta la plataforma

if not API_KEY:
    raise RuntimeError("Falta configurar la variable de entorno API_KEY")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def verificar_api_key(api_key: str | None = Security(api_key_header)):
    if api_key is None or not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(
            status_code=401,
            detail="API key ausente o inválida",
        )
@app.get("/health")
def health():
    return {"status": "ok"}


def _iterar_filas_recetas():
    if not BASE_DATOS_RECETAS.is_file():
        logger.error("No se encuentra la base de datos: %s", BASE_DATOS_RECETAS)
        raise HTTPException(
            status_code=500,
            detail="No se encuentra la base de datos de recetas",
        )

    try:
        with closing(
            sqlite3.connect(f"{BASE_DATOS_RECETAS.as_uri()}?mode=ro", uri=True)
        ) as connection:
            connection.row_factory = sqlite3.Row
            filas = connection.execute(
                """
                SELECT
                    CAST(Id AS TEXT) AS Id,
                    nombre,
                    CAST(tiempo AS TEXT) AS tiempo,
                    elaboracion,
                    descripcion AS "descripción",
                    ingredientes,
                    creacion
                FROM recetas
                """
            )
            for fila in filas:
                yield dict(fila)
    except sqlite3.Error as error:
        logger.exception("Error leyendo la base de datos de recetas")
        raise HTTPException(
            status_code=500,
            detail="No se pudieron cargar las recetas",
        ) from error


def _parsear_fila_receta(fila: dict[str, str | None]) -> Receta:
    try:
        return Receta(
            Id=int(fila["Id"]),
            nombre=fila["nombre"],
            tiempo=int(fila["tiempo"]),
            elaboracion=ast.literal_eval(fila["elaboracion"]),
            descripcion=fila["descripción"],
            ingredientes=ast.literal_eval(fila["ingredientes"]),
            creacion=fila["creacion"],
        )
    except (
        KeyError,
        ValueError,
        TypeError,
        SyntaxError,
        ValidationError,
    ) as error:
        logger.exception("Error leyendo o validando una receta")
        raise HTTPException(
            status_code=500,
            detail="No se pudieron cargar las recetas",
        ) from error


@app.get("/v1/recetas", response_model=ListaRecetas, dependencies=[Depends(verificar_api_key)],)
def listar_recetas(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    nombre: str | None = Query(default=None, min_length=1, max_length=200),
):
    termino = nombre.strip().casefold() if nombre is not None else None
    if nombre is not None and not termino:
        raise HTTPException(
            status_code=422,
            detail="El parámetro nombre no puede estar vacío",
        )

    resultados: list[Receta] = []
    total = 0

    for fila in _iterar_filas_recetas():
        if termino is not None and termino not in (fila.get("nombre") or "").casefold():
            continue

        total += 1
        if total <= offset or total > offset + limit:
            continue

        resultados.append(_parsear_fila_receta(fila))

    return ListaRecetas(total=total, resultados=resultados)


@app.get("/v1/recetas/{receta_id}",response_model=Receta,dependencies=[Depends(verificar_api_key)],)
def obtener_receta_por_id(receta_id: int) -> Receta:
    for fila in _iterar_filas_recetas():
        if (fila.get("Id") or "").strip() == str(receta_id):
            return _parsear_fila_receta(fila)

    raise HTTPException(
        status_code=404,
        detail=f"No se encontró la receta con id {receta_id}",
    )


@app.post("/v1/recetas", response_model=Receta, status_code=201, dependencies=[Depends(verificar_api_key)],
)
def crear_receta(receta: RecetaNueva) -> Receta:
    if not BASE_DATOS_RECETAS.is_file():
        logger.error("No se encuentra la base de datos: %s", BASE_DATOS_RECETAS)
        raise HTTPException(
            status_code=500,
            detail="No se encuentra la base de datos de recetas",
        )

    fecha_creacion = date.today()
    try:
        with closing(
            sqlite3.connect(f"{BASE_DATOS_RECETAS.as_uri()}?mode=rw", uri=True)
        ) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO recetas (
                        nombre, tiempo, creacion, elaboracion, descripcion, ingredientes
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        receta.nombre,
                        receta.tiempo,
                        fecha_creacion.isoformat(),
                        repr(receta.elaboracion),
                        receta.descripcion,
                        repr(receta.ingredientes),
                    ),
                )
                receta_id = cursor.lastrowid
    except sqlite3.Error as error:
        logger.exception("Error guardando la receta en la base de datos")
        raise HTTPException(
            status_code=500,
            detail="No se pudo guardar la receta",
        ) from error

    if receta_id is None:
        logger.error("SQLite no devolvió el ID de la receta insertada")
        raise HTTPException(
            status_code=500,
            detail="No se pudo obtener el ID de la receta creada",
        )

    return Receta(
        Id=receta_id,
        nombre=receta.nombre,
        tiempo=receta.tiempo,
        elaboracion=receta.elaboracion,
        descripcion=receta.descripcion,
        ingredientes=receta.ingredientes,
        creacion=fecha_creacion,
    )


@app.patch(
    "/v1/recetas/{receta_id}",
    response_model=Receta,
    dependencies=[Depends(verificar_api_key)],
)
def actualizar_receta(receta_id: int, cambios: RecetaParcial) -> Receta:
    if not BASE_DATOS_RECETAS.is_file():
        logger.error("No se encuentra la base de datos: %s", BASE_DATOS_RECETAS)
        raise HTTPException(
            status_code=500,
            detail="No se encuentra la base de datos de recetas",
        )

    columnas = {
        "nombre": "nombre",
        "tiempo": "tiempo",
        "elaboracion": "elaboracion",
        "descripcion": "descripcion",
        "ingredientes": "ingredientes",
    }
    valores = cambios.model_dump(exclude_unset=True)

    try:
        with closing(
            sqlite3.connect(f"{BASE_DATOS_RECETAS.as_uri()}?mode=rw", uri=True)
        ) as connection:
            connection.row_factory = sqlite3.Row

            existente = connection.execute(
                "SELECT 1 FROM recetas WHERE Id = ?",
                (receta_id,),
            ).fetchone()

            if existente is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"No se encontró la receta con id {receta_id}",
                )

            asignaciones = []
            parametros = []

            for campo, valor in valores.items():
                asignaciones.append(f"{columnas[campo]} = ?")

                if campo in ("elaboracion", "ingredientes"):
                    parametros.append(repr(valor))
                else:
                    parametros.append(valor)

            parametros.append(receta_id)

            with connection:
                connection.execute(
                    f"""
                    UPDATE recetas
                    SET {", ".join(asignaciones)}
                    WHERE Id = ?
                    """,
                    parametros,
                )

            fila = connection.execute(
                """
                SELECT
                    CAST(Id AS TEXT) AS Id,
                    nombre,
                    CAST(tiempo AS TEXT) AS tiempo,
                    elaboracion,
                    descripcion AS "descripción",
                    ingredientes,
                    creacion
                FROM recetas
                WHERE Id = ?
                """,
                (receta_id,),
            ).fetchone()
    except sqlite3.Error as error:
        logger.exception("Error actualizando la receta en la base de datos")
        raise HTTPException(
            status_code=500,
            detail="No se pudo actualizar la receta",
        ) from error

    if fila is None:
        raise HTTPException(
            status_code=404,
            detail=f"No se encontró la receta con id {receta_id}",
        )

    return _parsear_fila_receta(dict(fila))


@app.delete(
    "/v1/recetas/{receta_id}",
    status_code=204,
    response_class=Response,
    responses={404: {"description": "No se encontró la receta"}},
    dependencies=[Depends(verificar_api_key)],
)
def eliminar_receta(receta_id: int) -> Response:
    if not BASE_DATOS_RECETAS.is_file():
        logger.error("No se encuentra la base de datos: %s", BASE_DATOS_RECETAS)
        raise HTTPException(
            status_code=500,
            detail="No se encuentra la base de datos de recetas",
        )

    try:
        with closing(
            sqlite3.connect(f"{BASE_DATOS_RECETAS.as_uri()}?mode=rw", uri=True)
        ) as connection:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM recetas WHERE Id = ?",
                    (receta_id,),
                )
                if cursor.rowcount == 0:
                    raise HTTPException(
                        status_code=404,
                        detail=f"No se encontró la receta con id {receta_id}",
                    )
    except sqlite3.Error as error:
        logger.exception("Error eliminando la receta de la base de datos")
        raise HTTPException(
            status_code=500,
            detail="No se pudo eliminar la receta",
        ) from error

    return Response(status_code=204)