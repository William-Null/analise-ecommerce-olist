-- Análises sobre o modelo olist (PostgreSQL)
-- Período: jan/2017 a ago/2018, sem pedidos cancelados ou indisponíveis

-- 1. Visão geral ----------------------------------------------------------
SELECT
    COUNT(*)                                          AS pedidos,
    COUNT(DISTINCT cliente_id)                        AS clientes,
    ROUND(SUM(valor_produtos)::numeric, 2)            AS faturamento_produtos,
    ROUND(SUM(valor_frete)::numeric, 2)               AS faturamento_frete,
    ROUND((SUM(valor_produtos) / COUNT(*))::numeric, 2) AS ticket_medio
FROM olist.f_pedidos;

-- 2. Faturamento mensal e crescimento sobre o mês anterior ----------------
WITH mensal AS (
    SELECT
        DATE_TRUNC('month', data_compra) AS mes,
        COUNT(*)                         AS pedidos,
        SUM(valor_produtos)              AS faturamento
    FROM olist.f_pedidos
    GROUP BY 1
)
SELECT
    mes,
    pedidos,
    ROUND(faturamento::numeric, 2) AS faturamento,
    ROUND((100.0 * (faturamento / LAG(faturamento) OVER (ORDER BY mes) - 1))::numeric, 1) AS cresc_pct
FROM mensal
ORDER BY mes;

-- 3. Curva ABC de categorias (A = até 80% do faturamento, B = até 95%) ---
WITH por_categoria AS (
    SELECT p.categoria, SUM(i.preco) AS faturamento
    FROM olist.f_itens i
    JOIN olist.d_produtos p USING (produto_id)
    GROUP BY p.categoria
),
acumulado AS (
    SELECT
        categoria,
        faturamento,
        SUM(faturamento) OVER (ORDER BY faturamento DESC) / SUM(faturamento) OVER () AS pct_acumulado
    FROM por_categoria
)
SELECT
    categoria,
    ROUND(faturamento::numeric, 2)          AS faturamento,
    ROUND((100 * pct_acumulado)::numeric, 1) AS pct_acumulado,
    CASE WHEN pct_acumulado <= 0.80 THEN 'A'
         WHEN pct_acumulado <= 0.95 THEN 'B'
         ELSE 'C' END                       AS curva
FROM acumulado
ORDER BY faturamento DESC;

-- 4. Atraso na entrega x nota da avaliação --------------------------------
SELECT
    CASE WHEN atrasado THEN 'Atrasado' ELSE 'No prazo' END AS situacao,
    COUNT(*)                                               AS pedidos,
    ROUND((100.0 * COUNT(*) / SUM(COUNT(*)) OVER ())::numeric, 1) AS pct_pedidos,
    ROUND(AVG(nota_avaliacao)::numeric, 2)                 AS nota_media,
    ROUND((100.0 * AVG(CASE WHEN nota_avaliacao <= 2 THEN 1 ELSE 0 END))::numeric, 1) AS pct_notas_1_2
FROM olist.f_pedidos
WHERE entregue AND nota_avaliacao IS NOT NULL
GROUP BY 1;

-- 5. Estados com mais atraso (mínimo de 500 pedidos entregues) ------------
SELECT
    uf_cliente,
    COUNT(*)                                                        AS pedidos_entregues,
    ROUND((100.0 * AVG(CASE WHEN atrasado THEN 1 ELSE 0 END))::numeric, 1) AS pct_atraso,
    ROUND(AVG(dias_entrega)::numeric, 1)                            AS dias_medios_entrega
FROM olist.f_pedidos
WHERE entregue
GROUP BY uf_cliente
HAVING COUNT(*) >= 500
ORDER BY pct_atraso DESC;

-- 6. Recompra: clientes com mais de um pedido -----------------------------
SELECT
    COUNT(*)                                                            AS clientes,
    SUM(CASE WHEN pedidos > 1 THEN 1 ELSE 0 END)                        AS clientes_recompra,
    ROUND((100.0 * AVG(CASE WHEN pedidos > 1 THEN 1 ELSE 0 END))::numeric, 1) AS pct_recompra
FROM (
    SELECT cliente_id, COUNT(*) AS pedidos
    FROM olist.f_pedidos
    GROUP BY cliente_id
) c;
