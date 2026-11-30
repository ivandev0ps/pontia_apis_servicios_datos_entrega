# Dataset: Recipes

Este proyecto parte del conjunto **Recipes and Ratings** de [Practical Data Science (EECS 398)](https://practicaldsc.org/final-project/datasets/recipes-and-ratings/#getting-the-data), basado en datos publicados en Food.com. Para esta entrega se utiliza únicamente `RAW_recipes.csv`, una selección de recetas publicadas desde 2008. `RAW_interactions.csv` queda fuera del alcance de la API.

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

## Qué implica para una API

- La API trabaja con un único recurso: recetas. Cada registro se identifica mediante `id`.
- Campos como `nutrition` y `tags` pueden parecer listas, pero llegan en el CSV como texto que representa listas. Habrá que tenerlo en cuenta al diseñar respuestas y filtros.
- Los datos permiten consultar y filtrar recetas por campos como nombre, tiempo de preparación, número de pasos o información nutricional. La API no ofrecerá reseñas ni valoraciones porque `RAW_interactions.csv` no forma parte de esta entrega.

## Datos locales

La carpeta [`data/`](data/) contiene el archivo `RAW_recipes.csv` que se utilizará como fuente de datos local. No es necesario descargar `RAW_interactions.csv` para esta entrega.

## Fuente

- [Practical Data Science — Recipes and Ratings, “Getting the Data”](https://practicaldsc.org/final-project/datasets/recipes-and-ratings/#getting-the-data)
