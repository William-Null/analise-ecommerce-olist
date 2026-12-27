-- Modelo estrela para os dados tratados pelo scripts/02_etl.py
-- Banco: PostgreSQL

CREATE SCHEMA IF NOT EXISTS olist;

CREATE TABLE IF NOT EXISTS olist.d_clientes (
    cliente_id   TEXT PRIMARY KEY,
    cidade       TEXT,
    uf           CHAR(2)
);

CREATE TABLE IF NOT EXISTS olist.d_vendedores (
    vendedor_id  TEXT PRIMARY KEY,
    cidade       TEXT,
    uf           CHAR(2)
);

CREATE TABLE IF NOT EXISTS olist.d_produtos (
    produto_id   TEXT PRIMARY KEY,
    categoria    TEXT
);

CREATE TABLE IF NOT EXISTS olist.f_pedidos (
    pedido_id       TEXT PRIMARY KEY,
    cliente_id      TEXT REFERENCES olist.d_clientes (cliente_id),
    uf_cliente      CHAR(2),
    status          TEXT,
    data_compra     TIMESTAMP,
    data_entrega    TIMESTAMP,
    data_prevista   TIMESTAMP,
    entregue        BOOLEAN,
    atrasado        BOOLEAN,
    dias_entrega    NUMERIC(8, 2),
    dias_atraso     INTEGER,
    qtd_itens       INTEGER,
    valor_produtos  NUMERIC(12, 2),
    valor_frete     NUMERIC(12, 2),
    nota_avaliacao  SMALLINT
);

CREATE TABLE IF NOT EXISTS olist.f_itens (
    pedido_id    TEXT REFERENCES olist.f_pedidos (pedido_id),
    item         INTEGER,
    produto_id   TEXT REFERENCES olist.d_produtos (produto_id),
    vendedor_id  TEXT REFERENCES olist.d_vendedores (vendedor_id),
    data_compra  TIMESTAMP,
    preco        NUMERIC(12, 2),
    frete        NUMERIC(12, 2),
    PRIMARY KEY (pedido_id, item)
);

CREATE INDEX IF NOT EXISTS ix_pedidos_data ON olist.f_pedidos (data_compra);
CREATE INDEX IF NOT EXISTS ix_itens_produto ON olist.f_itens (produto_id);

-- Carga (rodar no psql a partir da pasta do projeto)
-- \copy olist.d_clientes   FROM 'data/processed/d_clientes.csv'   CSV HEADER
-- \copy olist.d_vendedores FROM 'data/processed/d_vendedores.csv' CSV HEADER
-- \copy olist.d_produtos   FROM 'data/processed/d_produtos.csv'   CSV HEADER
-- \copy olist.f_pedidos    FROM 'data/processed/f_pedidos.csv'    CSV HEADER
-- \copy olist.f_itens      FROM 'data/processed/f_itens.csv'      CSV HEADER
