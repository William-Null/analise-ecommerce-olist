"""ETL: lê os CSVs brutos da Olist, trata os dados e gera tabelas prontas
para o Power BI e para carga no PostgreSQL em data/processed.

Tabelas geradas (modelo estrela):
    f_pedidos   - um registro por pedido (fato principal)
    f_itens     - um registro por item vendido
    d_produtos  - produtos com categoria em português
    d_clientes  - clientes (estado e cidade)
    d_vendedores
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
OUT = RAIZ / "data" / "processed"

# Janela com meses completos; 2016 e o fim de 2018 têm poucos pedidos
INICIO, FIM = "2017-01-01", "2018-08-31"
STATUS_INVALIDOS = {"canceled", "unavailable"}


def ler(nome: str, datas: list[str] | None = None) -> pd.DataFrame:
    return pd.read_csv(RAW / nome, parse_dates=datas, encoding="utf-8-sig")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    pedidos = ler(
        "olist_orders_dataset.csv",
        [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    )
    itens = ler("olist_order_items_dataset.csv", ["shipping_limit_date"])
    avaliacoes = ler("olist_order_reviews_dataset.csv", ["review_creation_date"])
    produtos = ler("olist_products_dataset.csv")
    clientes = ler("olist_customers_dataset.csv")
    vendedores = ler("olist_sellers_dataset.csv")

    # --- Pedidos: filtro de período e status ---------------------------------
    pedidos = pedidos[
        pedidos["order_purchase_timestamp"].between(INICIO, f"{FIM} 23:59:59")
        & ~pedidos["order_status"].isin(STATUS_INVALIDOS)
    ].copy()

    # --- Avaliação: um pedido pode ter mais de uma; fica a mais recente ------
    avaliacoes = (
        avaliacoes.sort_values("review_creation_date")
        .drop_duplicates("order_id", keep="last")[["order_id", "review_score"]]
    )

    # --- Valores por pedido a partir dos itens -------------------------------
    valores = itens.groupby("order_id").agg(
        qtd_itens=("order_item_id", "count"),
        valor_produtos=("price", "sum"),
        valor_frete=("freight_value", "sum"),
    )

    f_pedidos = (
        pedidos.merge(clientes[["customer_id", "customer_unique_id", "customer_state"]], on="customer_id")
        .merge(valores, on="order_id", how="inner")
        .merge(avaliacoes, on="order_id", how="left")
    )

    entregue = f_pedidos["order_delivered_customer_date"].notna()
    f_pedidos["dias_entrega"] = (
        f_pedidos["order_delivered_customer_date"] - f_pedidos["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    f_pedidos["dias_atraso"] = (
        f_pedidos["order_delivered_customer_date"].dt.normalize()
        - f_pedidos["order_estimated_delivery_date"].dt.normalize()
    ).dt.days
    f_pedidos["entregue"] = entregue
    f_pedidos["atrasado"] = entregue & (f_pedidos["dias_atraso"] > 0)

    f_pedidos = f_pedidos.rename(
        columns={
            "order_id": "pedido_id",
            "customer_unique_id": "cliente_id",
            "customer_state": "uf_cliente",
            "order_status": "status",
            "order_purchase_timestamp": "data_compra",
            "order_delivered_customer_date": "data_entrega",
            "order_estimated_delivery_date": "data_prevista",
            "review_score": "nota_avaliacao",
        }
    )[
        [
            "pedido_id", "cliente_id", "uf_cliente", "status", "data_compra",
            "data_entrega", "data_prevista", "entregue", "atrasado", "dias_entrega",
            "dias_atraso", "qtd_itens", "valor_produtos", "valor_frete", "nota_avaliacao",
        ]
    ]

    # --- Itens ---------------------------------------------------------------
    f_itens = itens[itens["order_id"].isin(f_pedidos["pedido_id"])].merge(
        f_pedidos[["pedido_id", "data_compra"]], left_on="order_id", right_on="pedido_id"
    )
    f_itens = f_itens.rename(
        columns={
            "order_item_id": "item",
            "product_id": "produto_id",
            "seller_id": "vendedor_id",
            "price": "preco",
            "freight_value": "frete",
        }
    )[["pedido_id", "item", "produto_id", "vendedor_id", "data_compra", "preco", "frete"]]

    # --- Dimensões -----------------------------------------------------------
    d_produtos = produtos.rename(
        columns={"product_id": "produto_id", "product_category_name": "categoria"}
    )[["produto_id", "categoria"]]
    d_produtos["categoria"] = (
        d_produtos["categoria"].fillna("sem_categoria").str.replace("_", " ").str.capitalize()
    )

    d_clientes = (
        clientes.drop_duplicates("customer_unique_id")
        .rename(columns={"customer_unique_id": "cliente_id", "customer_city": "cidade", "customer_state": "uf"})
        [["cliente_id", "cidade", "uf"]]
    )
    d_vendedores = vendedores.rename(
        columns={"seller_id": "vendedor_id", "seller_city": "cidade", "seller_state": "uf"}
    )[["vendedor_id", "cidade", "uf"]]

    # --- Gravação ------------------------------------------------------------
    tabelas = {
        "f_pedidos": f_pedidos,
        "f_itens": f_itens,
        "d_produtos": d_produtos,
        "d_clientes": d_clientes,
        "d_vendedores": d_vendedores,
    }
    for nome, df in tabelas.items():
        df.to_csv(OUT / f"{nome}.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
        print(f"{nome:<13} {len(df):>8,} linhas")
    print(f"pronto: tabelas em {OUT}")


if __name__ == "__main__":
    main()
