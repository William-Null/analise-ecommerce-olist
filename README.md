# Análise de e-commerce: vendas, logística e satisfação (Olist)

Projeto de portfólio de análise de dados com o dataset público da Olist, um marketplace brasileiro: cerca de 98 mil pedidos entre janeiro de 2017 e agosto de 2018.

**Stack:** Python (pandas) para ETL · SQL (PostgreSQL) para modelagem e análise · Power BI (DAX) para o dashboard

## Perguntas de negócio

1. Como o faturamento evoluiu e quais meses se destacam?
2. Quais categorias concentram o faturamento (curva ABC)?
3. O atraso na entrega afeta a satisfação do cliente?
4. Em quais estados o atraso é maior?
5. Quantos clientes voltam a comprar?

## Principais conclusões

| Indicador | Valor |
| --- | --- |
| Pedidos | 97.905 |
| Faturamento em produtos | R$ 13,4 milhões |
| Ticket médio | R$ 137,37 |
| Crescimento jan–ago 2018 vs. jan–ago 2017 | +138% |
| Pedidos entregues com atraso | 6,8% |
| Clientes que compraram mais de uma vez | 3,0% |

- **O atraso derruba a avaliação.** Pedidos entregues no prazo têm nota média de 4,29. Pedidos atrasados caem para 2,27, e 62% deles recebem nota 1 ou 2, contra 9% dos pedidos no prazo. É a alavanca mais clara de satisfação nos dados.
- **O Nordeste e o Rio de Janeiro concentram os atrasos.** Maranhão (17,5%), Ceará (13,8%), Bahia (12,2%) e Rio de Janeiro (12,1%) lideram. São Paulo, com 42% dos pedidos entregues, fica em 4,5% de atraso e 8,7 dias de entrega em média.
- **Poucas categorias carregam o faturamento.** 17 das 74 categorias somam 80% do faturamento (curva A). Beleza e saúde, relógios e presentes e cama, mesa e banho lideram.
- **A Black Friday é o pico do período.** Novembro de 2017 cresceu 52% sobre outubro e foi o maior mês de 2017. Depois disso, o faturamento se estabilizou em um novo patamar, entre R$ 838 mil e R$ 994 mil por mês em 2018.
- **A recompra é baixa.** Só 3% dos clientes fizeram mais de um pedido, o que indica espaço para ações de retenção.

## Dashboard

**Visão geral:** faturamento, pedidos e ticket médio, com o pico de novembro de 2017.

![Página Visão geral do dashboard](docs/img/01_visao_geral.png)

**Produtos:** as 15 maiores categorias, a curva ABC e o Pareto do faturamento.

![Página Produtos do dashboard](docs/img/02_produtos.png)

**Logística e satisfação:** o efeito do atraso na nota do cliente e os estados com mais atraso.

![Página Logística e satisfação do dashboard](docs/img/03_logistica.png)

**Clientes:** distribuição por estado, ticket médio e recompra.

![Página Clientes do dashboard](docs/img/04_clientes.png)

> O dashboard usa o estado do cadastro do cliente, e as conclusões acima usam o estado do pedido. Por isso, alguns percentuais de atraso diferem em 0,1 ponto (Maranhão: 17,6% e 17,5%).

## Estrutura

```
├── scripts/
│   ├── 01_download.py        # baixa os CSVs públicos para data/raw
│   └── 02_etl.py             # trata os dados e gera o modelo estrela em data/processed
├── sql/
│   ├── 01_schema_postgres.sql  # tabelas, chaves, índices e carga
│   └── 02_analises.sql         # consultas das perguntas de negócio
├── powerbi/
│   ├── medidas_dax.md        # relacionamentos, calendário e medidas DAX
│   └── layout_dashboard.md   # páginas e visuais do dashboard
└── docs/img/                 # prints do dashboard
```

### Modelo de dados

- `f_pedidos`: um registro por pedido, com valores, prazos, atraso e nota da avaliação
- `f_itens`: um registro por item vendido
- `d_produtos`, `d_clientes`, `d_vendedores`: dimensões

### Regras de tratamento

- Período de janeiro de 2017 a agosto de 2018, os meses completos do dataset
- Pedidos cancelados ou indisponíveis ficam de fora
- Atraso é a entrega depois da data prevista informada ao cliente
- Quando um pedido tem mais de uma avaliação, vale a mais recente
- O cliente é identificado por `customer_unique_id`, já que o `customer_id` muda a cada pedido

## Como executar

```bash
pip install -r requirements.txt
python scripts/01_download.py
python scripts/02_etl.py
```

As tabelas tratadas ficam em `data/processed`. Para o PostgreSQL, rode `sql/01_schema_postgres.sql` e os comandos `\copy` do fim do arquivo. No Power BI, importe os CSVs de `data/processed` e siga `powerbi/medidas_dax.md`.

## Fonte dos dados

[Brazilian E-Commerce Public Dataset by Olist](https://github.com/olist/work-at-olist-data), publicado pela Olist sob licença MIT. Os dados são anonimizados e não incluem informações pessoais de clientes ou vendedores.

## Próximos passos

- [x] Dashboard no Power BI com prints em `docs/img`
- [ ] Análise de frete por região e categoria
- [ ] Coortes de recompra por mês da primeira compra

---

Autor: Flavio William · [flavio.william.j@outlook.com](mailto:flavio.william.j@outlook.com)
