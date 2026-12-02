import os
import sqlite3

import pytest
from fastapi import HTTPException

os.environ["API_KEY"] = "test-api-key"

import main
from app.contratos import RecetaNueva, RecetaParcial


@pytest.fixture
def database(tmp_path, monkeypatch):
    database_file = tmp_path / "recetas.db"
    with sqlite3.connect(database_file) as connection:
        connection.execute(
            """
            CREATE TABLE recetas (
                Id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                tiempo INTEGER NOT NULL CHECK (tiempo >= 0),
                creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                elaboracion TEXT NOT NULL,
                ingredientes TEXT NOT NULL,
                Cocina TEXT NOT NULL
            )
            """
        )
    monkeypatch.setattr(main, "BASE_DATOS_RECETAS", database_file)
    return database_file


def receta(
    nombre: str,
    elaboracion: list[str],
    ingredientes: list[str],
    cocina: str = "Española",
) -> RecetaNueva:
    return RecetaNueva(
        nombre=nombre,
        tiempo=15,
        elaboracion=elaboracion,
        ingredientes=ingredientes,
        Cocina=cocina,
    )


def test_post_rechaza_duplicado_por_nombre_elaboracion_e_ingredientes(database):
    main.crear_receta(
        receta(
            "Tortillas",
            ["Mezcla harina", "Fríe."],
            ["harina", "huevo"],
        )
    )

    with pytest.raises(HTTPException) as error:
        main.crear_receta(
            receta(
                "Tortillas",
                ["Mezcla harina", "Fríe."],
                ["harina", "huevo"],
                cocina="Mexicana",
            )
        )

    assert error.value.status_code == 409
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM recetas").fetchone()[0] == 1


def test_put_reemplaza_receta_existente_y_preserva_id_y_creacion(database):
    creada = main.crear_receta(
        receta("Tortillas", ["Mezcla."], ["harina", "huevo"])
    )

    reemplazada = main.reemplazar_receta(
        creada.Id,
        receta("Tortitas", ["Bate.", "Cocina."], ["avena", "leche"]),
    )

    assert reemplazada.Id == creada.Id
    assert reemplazada.creacion == creada.creacion
    assert reemplazada.nombre == "Tortitas"
    assert reemplazada.elaboracion == ["Bate.", "Cocina."]
    assert reemplazada.ingredientes == ["avena", "leche"]
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM recetas").fetchone()[0] == 1


def test_put_rechaza_duplicado_de_otra_receta_y_id_inexistente(database):
    original = main.crear_receta(
        receta("Tortillas", ["Mezcla."], ["harina", "huevo"])
    )
    otra = main.crear_receta(
        receta("Tortitas", ["Bate."], ["avena", "leche"])
    )

    with pytest.raises(HTTPException) as error:
        main.reemplazar_receta(
            otra.Id,
            receta("Tortillas", ["Mezcla."], ["harina", "huevo"], "Mexicana"),
        )
    assert error.value.status_code == 409

    with pytest.raises(HTTPException) as error:
        main.reemplazar_receta(
            999,
            receta("Nueva", ["Paso."], ["ingrediente"]),
        )
    assert error.value.status_code == 404

    actual = main.obtener_receta_por_id(otra.Id)
    assert actual.nombre == "Tortitas"
    assert original.Id != otra.Id
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM recetas").fetchone()[0] == 2


def test_patch_rechaza_actualizacion_que_crearia_duplicado(database):
    main.crear_receta(
        receta("Tortillas", ["Mezcla."], ["harina", "huevo"])
    )
    otra = main.crear_receta(
        receta("Tortitas", ["Bate."], ["avena", "leche"])
    )

    with pytest.raises(HTTPException) as error:
        main.actualizar_receta(
            otra.Id,
            RecetaParcial(
                nombre="Tortillas",
                elaboracion=["Mezcla."],
                ingredientes=["harina", "huevo"],
            ),
        )

    assert error.value.status_code == 409
    actual = main.obtener_receta_por_id(otra.Id)
    assert actual.nombre == "Tortitas"
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM recetas").fetchone()[0] == 2
