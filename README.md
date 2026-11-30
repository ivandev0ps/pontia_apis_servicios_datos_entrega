## APIS y servicios d datos
### Entrega de proyecto final de módulo
**Autor:** Iván Vite Rodríguez

## Base de datos local

La API lee las recetas desde `data/recetas.db`. Antes de iniciar la API, crea esa base a partir de `data/RAW_recipes.csv`:

```bash
uv run python codes/init_prep_recetas.py
```

El inicializador no sobrescribe la base si ya existe.

## Endpoints

- `GET /health`: comprueba que la API está disponible; no requiere autenticación.
- `GET /v1/recetas`: lista recetas paginadas. Acepta `limit`, `offset` y `nombre`. El parámetro `nombre` busca coincidencias parciales sin distinguir mayúsculas y minúsculas.
- `GET /v1/recetas?nombre=<texto>&limit=10&offset=0`: ejemplo de búsqueda por una parte del nombre.
- `GET /v1/recetas/{receta_id}`: devuelve una receta por su ID; responde `404` si no existe.
- `POST /v1/recetas`: crea una receta. La API asigna el ID y la fecha de creación.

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