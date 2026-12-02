# models.py
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, model_validator


TextoNoVacio = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]

NombreReceta = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]


class Receta(BaseModel):
    Id: int = Field(gt=0)
    nombre: NombreReceta
    tiempo: int = Field(ge=0)
    creacion: datetime
    elaboracion: list[TextoNoVacio] = Field(min_length=1)
    ingredientes: list[TextoNoVacio] = Field(min_length=1)
    Cocina: TextoNoVacio


class RecetaNueva(BaseModel):
    nombre: NombreReceta
    tiempo: int = Field(ge=0)
    elaboracion: list[TextoNoVacio] = Field(min_length=1)
    ingredientes: list[TextoNoVacio] = Field(min_length=1)
    Cocina: TextoNoVacio


class RecetaParcial(BaseModel):
    nombre: NombreReceta | None = None
    tiempo: int | None = Field(default=None, ge=0)
    elaboracion: list[TextoNoVacio] | None = Field(default=None, min_length=1)
    ingredientes: list[TextoNoVacio] | None = Field(default=None, min_length=1)
    Cocina: TextoNoVacio | None = None

    @model_validator(mode="after")
    def comprobar_cambios(self):
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")

        if any(getattr(self, campo) is None for campo in self.model_fields_set):
            raise ValueError("Los campos enviados no pueden ser null.")

        return self


class ListaRecetas(BaseModel):
    total: int = Field(ge=0)
    resultados: list[Receta]