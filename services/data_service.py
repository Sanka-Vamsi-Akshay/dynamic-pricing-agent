import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename):
    """Load data from a JSON file."""
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_product(sku):
    """Retrieve internal product details using SKU."""
    products = load_json("products.json")

    sku = sku.strip().upper()

    for product in products:
        if product["sku"] == sku:
            return product

    raise ValueError(f"Product SKU '{sku}' not found.")


def fetch_competitors(sku):
    """Fetch competitor data from the mock retail feed."""
    competitors = load_json("competitors.json")

    sku = sku.strip().upper()

    if sku not in competitors:
        raise ValueError(
            f"Competitor data not found for SKU '{sku}'."
        )

    return competitors[sku]