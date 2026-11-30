# Origen del dataset

El conjunto **Recipes and Ratings** forma parte de los recursos de Practical Data Science (EECS 398) y está basado en datos publicados por Food.com.

Fuente: [Practical Data Science — Recipes and Ratings, “Getting the Data”](https://practicaldsc.org/final-project/datasets/recipes-and-ratings/#getting-the-data).

## Archivos y campos

### `RAW_recipes.csv` — recetas

Cada fila representa una receta.

| Campo | Descripción |
|---|---|
| `name` | Nombre de la receta. |
| `id` | Identificador de la receta. |
| `minutes` | Tiempo de preparación en minutos. |
| `contributor_id` | Identificador del usuario que envió la receta. |
| `submitted` | Fecha en la que se publicó la receta. |
| `tags` | Etiquetas de Food.com asociadas a la receta. |
| `nutrition` | Valores nutricionales ordenados como calorías, grasa total, azúcar, sodio, proteína, grasa saturada e hidratos de carbono. Salvo calorías, los valores se expresan como porcentaje del valor diario (PDV). |
| `n_steps` | Número de pasos de la receta. |
| `steps` | Texto con los pasos de preparación, en orden. |
| `description` | Descripción aportada por el usuario. |

El otro archivo del conjunto, `RAW_interactions.csv`, no se utiliza para el volcado.

## Columnas volcadas a SQLite

Para generar `data/recetas.db` se utilizan estas columnas de `RAW_recipes.csv`:

| Columna de origen | Columna en `recetas` |
|---|---|
| `id` | `Id` |
| `name` | `nombre` |
| `minutes` | `tiempo` |
| `submitted` | `creacion` |
| `steps` | `elaboracion` |
| `description` | `descripcion` |
| `ingredients` | `ingredientes` |
