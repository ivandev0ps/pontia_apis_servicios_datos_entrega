## APIS y servicios d datos
### Entrega de proyecto final de módulo
**Autor:** Iván Vite Rodríguez

## Dataset de origen

La API pública de recetas utilizada es [DummyJSON Recipes](https://dummyjson.com/docs/recipes).

## Endpoints

La ruta `/v1/recetas` admite `GET` para listar y buscar recetas y `POST` para crear una receta. La ruta `/v1/recetas/{receta_id}` admite `GET` para consultar, `PUT` para reemplazar, `PATCH` para actualizar parcialmente y `DELETE` para eliminar una receta. Cada combinación de ruta y método es una operación distinta.

- `GET /health`: comprueba que la API está disponible; no requiere autenticación.
- `GET /v1/recetas`: lista recetas paginadas. Acepta `limit`, `offset` y `nombre`. El parámetro `nombre` busca coincidencias parciales sin distinguir mayúsculas y minúsculas.
- `GET /v1/recetas?nombre=<texto>&limit=10&offset=0`: ejemplo de búsqueda por una parte del nombre.
- `POST /v1/recetas`: crea una receta. La API asigna el ID y la fecha y hora de creación; responde `409` si ya existe una receta duplicada.
- `GET /v1/recetas/{receta_id}`: devuelve una receta por su ID; responde `404` si no existe.
- `PUT /v1/recetas/{receta_id}`: reemplaza todos los campos editables de una receta existente. El ID va en la ruta y la fecha de creación se conserva; responde `404` si no existe y `409` si el reemplazo la duplica.
- `PATCH /v1/recetas/{receta_id}`: actualiza uno o varios campos de una receta existente. Responde `404` si no existe y `409` si la actualización la duplica.
- `DELETE /v1/recetas/{receta_id}`: elimina la receta indicada; responde `204` si se elimina y `404` si no existe.

Los endpoints de recetas requieren la cabecera `X-API-Key`.

`POST /v1/recetas` requiere los cinco campos editables: `nombre`, `tiempo`, `elaboracion`, `ingredientes` y `Cocina`. `Id` y `creacion` los asigna la API. Nombre y cocina no pueden estar vacíos; el tiempo debe ser un entero no negativo; elaboración e ingredientes deben contener al menos un elemento. Por ejemplo:

```json
{
  "nombre": "Tortitas",
  "tiempo": 20,
  "elaboracion": ["Mezcla los ingredientes.", "Cocina en una sartén."],
  "ingredientes": ["harina", "leche", "huevo"],
  "Cocina": "Española"
}
```

`PUT /v1/recetas/{receta_id}` requiere los mismos cinco campos que el POST y reemplaza todos sus valores editables. El ID se indica en la ruta; no se envía en el cuerpo. Por ejemplo, se puede usar el mismo JSON anterior con `PUT /v1/recetas/12`.

En cambio, `PATCH /v1/recetas/{receta_id}` permite enviar solo uno o varios de esos campos; los que se omitan no cambian. Se debe enviar al menos un campo. Por ejemplo:

```json
{
  "nombre": "Tortitas de avena",
  "tiempo": 25
}
```

Se considera duplicada una receta cuando coinciden exactamente su `nombre`, `elaboracion` e `ingredientes`, incluido el orden de las listas. `POST`, `PUT` y `PATCH` responden `409` si la operación crearía un duplicado; el tiempo y la cocina no forman parte de ese criterio.