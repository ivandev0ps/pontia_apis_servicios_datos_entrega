import pandas as pd
import requests


def main() -> None:
    response = requests.get(
        "https://dummyjson.com/recipes",
        params={"limit": 5},
        headers={"User-Agent": "PontIA-RecipeExplorer/1.0"},
        timeout=20,
    )
    response.raise_for_status()

    recetas = pd.DataFrame(response.json()["recipes"])
    print(recetas.to_string(index=False))


if __name__ == "__main__":
    main()
