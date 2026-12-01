## APIS y servicios d datos
### Entrega de proyecto final de módulo
**Autor:** Iván Vite Rodríguez

## Dataset de origen

La información del dataset de recetas está descrita en [INFO DATASET ELEGIDO.md](<./INFO DATASET ELEGIDO.md>). Sus datos se volcaron a la base de datos SQLite `data/recetas.db`.

## Endpoints

La ruta `/v1/recetas` admite `GET` para listar y buscar recetas y `POST` para crear una receta. La ruta `/v1/recetas/{receta_id}` admite `GET` para consultar, `PATCH` para actualizar y `DELETE` para eliminar una receta. Cada combinación de ruta y método es una operación distinta.

- `GET /health`: comprueba que la API está disponible; no requiere autenticación.
- `GET /v1/recetas`: lista recetas paginadas. Acepta `limit`, `offset` y `nombre`. El parámetro `nombre` busca coincidencias parciales sin distinguir mayúsculas y minúsculas.
- `GET /v1/recetas?nombre=<texto>&limit=10&offset=0`: ejemplo de búsqueda por una parte del nombre.
- `POST /v1/recetas`: crea una receta. La API asigna el ID y la fecha de creación.
- `GET /v1/recetas/{receta_id}`: devuelve una receta por su ID; responde `404` si no existe.
- `PATCH /v1/recetas/{receta_id}`: actualiza uno o varios campos de una receta existente. Responde `404` si no existe.
- `DELETE /v1/recetas/{receta_id}`: elimina la receta indicada; responde `204` si se elimina y `404` si no existe.

Los endpoints de recetas requieren la cabecera `X-API-Key`.

El cuerpo de `POST /v1/recetas` debe incluir `nombre`, `tiempo`, `elaboracion`, `descripcion` e `ingredientes`. Por ejemplo:

```json
{
  "nombre": "Tortitas",
  "tiempo": 20,
  "elaboracion": ["Mezcla los ingredientes.", "Cocina en una sartén."],
  "descripcion": "Tortitas sencillas.",
  "ingredientes": ["harina", "leche", "huevo"]
}
```

El cuerpo de `PATCH /v1/recetas/{receta_id}` puede incluir solo los campos que se desean modificar. Por ejemplo:

```json
{
  "nombre": "Tortitas de avena",
  "tiempo": 25
}
```