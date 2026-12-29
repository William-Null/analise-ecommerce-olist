# Medidas DAX

Modelo: as cinco tabelas de `data/processed` mais a tabela calendário abaixo.

## Relacionamentos

| De (muitos) | Para (um) | Coluna |
| --- | --- | --- |
| f_pedidos | d_clientes | cliente_id |
| f_pedidos | d_calendario | data (data da compra) |
| f_itens | f_pedidos | pedido_id |
| f_itens | d_produtos | produto_id |
| f_itens | d_vendedores | vendedor_id |

Em `f_pedidos`, crie a coluna `data = DATEVALUE(f_pedidos[data_compra])` (ou mude o tipo no Power Query) para ligar à calendário.

Para os gráficos de satisfação, crie também o rótulo da entrega e ordene a coluna por `atrasado`:

```dax
Situação da entrega =
SWITCH (
    TRUE (),
    NOT f_pedidos[entregue], "Não entregue",
    f_pedidos[atrasado], "Com atraso",
    "No prazo"
)
```

## Tabela calendário

```dax
d_calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2017, 1, 1 ), DATE ( 2018, 8, 31 ) ),
    "Ano", YEAR ( [Date] ),
    "Mês", FORMAT ( [Date], "mmm/yy" ),
    "AnoMes", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
)
```

Marque como tabela de datas e ordene `Mês` por `AnoMes`.

## Vendas

```dax
Faturamento = SUM ( f_pedidos[valor_produtos] )

Pedidos = COUNTROWS ( f_pedidos )

Ticket Médio = DIVIDE ( [Faturamento], [Pedidos] )

Frete = SUM ( f_pedidos[valor_frete] )

Frete % Faturamento = DIVIDE ( [Frete], [Faturamento] )

Faturamento Mês Anterior =
CALCULATE ( [Faturamento], DATEADD ( d_calendario[Date], -1, MONTH ) )

Crescimento % MoM =
DIVIDE ( [Faturamento] - [Faturamento Mês Anterior], [Faturamento Mês Anterior] )

Faturamento Ano Anterior =
CALCULATE ( [Faturamento], SAMEPERIODLASTYEAR ( d_calendario[Date] ) )

Crescimento % YoY =
DIVIDE ( [Faturamento] - [Faturamento Ano Anterior], [Faturamento Ano Anterior] )
```

## Produtos (curva ABC)

```dax
Faturamento Itens = SUM ( f_itens[preco] )

% Acumulado Categoria =
VAR FatAtual = [Faturamento Itens]
VAR Tabela =
    ADDCOLUMNS (
        ALLSELECTED ( d_produtos[categoria] ),
        "@fat", [Faturamento Itens]
    )
VAR Acumulado = SUMX ( FILTER ( Tabela, [@fat] >= FatAtual ), [@fat] )
RETURN DIVIDE ( Acumulado, SUMX ( Tabela, [@fat] ) )

Curva ABC =
VAR P = [% Acumulado Categoria]
RETURN SWITCH ( TRUE (), P <= 0.80, "A", P <= 0.95, "B", "C" )
```

## Logística e satisfação

```dax
Pedidos Entregues = CALCULATE ( [Pedidos], f_pedidos[entregue] = TRUE () )

Pedidos Atrasados = CALCULATE ( [Pedidos], f_pedidos[atrasado] = TRUE () )

% Atraso = DIVIDE ( [Pedidos Atrasados], [Pedidos Entregues] )

Dias Médios Entrega =
CALCULATE ( AVERAGE ( f_pedidos[dias_entrega] ), f_pedidos[entregue] = TRUE () )

Nota Média = AVERAGE ( f_pedidos[nota_avaliacao] )

% Notas 1 e 2 =
DIVIDE (
    CALCULATE ( COUNTROWS ( f_pedidos ), f_pedidos[nota_avaliacao] <= 2, NOT ISBLANK ( f_pedidos[nota_avaliacao] ) ),
    CALCULATE ( COUNTROWS ( f_pedidos ), NOT ISBLANK ( f_pedidos[nota_avaliacao] ) )
)
```

## Clientes

```dax
Clientes = DISTINCTCOUNT ( f_pedidos[cliente_id] )

Clientes Recompra =
COUNTROWS (
    FILTER (
        VALUES ( f_pedidos[cliente_id] ),
        CALCULATE ( COUNTROWS ( f_pedidos ) ) > 1
    )
)

% Recompra = DIVIDE ( [Clientes Recompra], [Clientes] )
```
