"""Baixa os CSVs públicos da Olist para data/raw.

Fonte: repositório oficial da Olist (licença MIT)
https://github.com/olist/work-at-olist-data
"""
from pathlib import Path
from urllib.request import urlretrieve

BASE_URL = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
ARQUIVOS = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for nome in ARQUIVOS:
        destino = RAW / nome
        if destino.exists():
            print(f"já existe: {nome}")
            continue
        print(f"baixando: {nome}")
        urlretrieve(BASE_URL + nome, destino)
    print(f"pronto: arquivos em {RAW}")


if __name__ == "__main__":
    main()
