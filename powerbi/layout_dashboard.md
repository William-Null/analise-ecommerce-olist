# Layout do dashboard

Quatro páginas, com o mesmo cabeçalho: título, segmentação de período (`d_calendario[Mês]`) e de estado (`d_clientes[uf]`).

## 1. Visão geral
- Cartões: Faturamento, Pedidos, Ticket Médio, Crescimento % YoY
- Gráfico de linhas: Faturamento por `d_calendario[Mês]`
- Gráfico de colunas: Pedidos por `d_calendario[Mês]`, com Crescimento % MoM na dica de ferramenta

## 2. Produtos
- Gráfico de barras: Faturamento Itens por `d_produtos[categoria]`, top 15
- Tabela: categoria, Faturamento Itens, % Acumulado Categoria, Curva ABC (formatação condicional por curva)
- Gráfico de Pareto (colunas + linha): Faturamento Itens e % Acumulado Categoria

## 3. Logística e satisfação
- Cartões: % Atraso, Dias Médios Entrega, Nota Média
- Gráfico de colunas agrupadas: Nota Média e % Notas 1 e 2 por `f_pedidos[Situação da entrega]`, só pedidos entregues
- Mapa ou barras: % Atraso por `d_clientes[uf]`

## 4. Clientes
- Cartões: Clientes, % Recompra
- Gráfico de barras: Clientes por `d_clientes[uf]`
- Tabela: `d_clientes[uf]`, Clientes, Ticket Médio, % Atraso
