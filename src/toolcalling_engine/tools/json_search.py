
from toolcalling_engine.schemas.tools import JSONSearchArguments


PRODUCTS = [
    {"id": 1, "name": "Laptop", "category": "Electronics"},
    {"id": 2, "name": "Smartphone", "category": "Electronics"},
    {"id": 3, "name": "Headphones", "category": "Accessories"},
    {"id": 4, "name": "Keyboard", "category": "Accessories"},
    {"id": 5, "name": "Monitor", "category": "Electronics"},
]


def search_products(query: str) -> list[dict]:
    arguments = JSONSearchArguments(query=query)

    normalized_query = arguments.query.strip().lower()

    if not normalized_query:
        raise ValueError("Search query cannot be empty.")

    results = [
        product
        for product in PRODUCTS
        if normalized_query in product["name"].lower()
        or normalized_query in product["category"].lower()
    ]

    return results
