# Dicionário de dados

Gerado automaticamente pelo notebook `01_extracao_integracao.ipynb` (seção 9).

## Tabela final: `dados/tratados/pedidos_analise.csv`

**Granularidade:** uma linha por pedido **entregue e avaliado**. Chave: `order_id`.

**Linhas e colunas:** atualizadas automaticamente quando o notebook 01 roda com os dados completos.

| coluna | tipo | origem | descrição |
|---|---|---|---|
| `order_id` | texto | Olist · pedidos | Identificador do pedido (chave da tabela). |
| `customer_id` | texto | Olist · pedidos | Identificador do cliente no pedido (o Olist gera um por pedido). |
| `customer_unique_id` | texto | Olist · clientes | Identificador da pessoa cliente (o mesmo em todas as compras dela). |
| `order_status` | texto | Olist · pedidos | Situação do pedido; na base de análise é sempre 'delivered'. |
| `order_purchase_timestamp` | data/hora | Olist · pedidos | Data e hora da compra. |
| `order_approved_at` | data/hora | Olist · pedidos | Data e hora da aprovação do pagamento. |
| `order_delivered_carrier_date` | data/hora | Olist · pedidos | Data e hora em que o pedido foi entregue à transportadora. |
| `order_delivered_customer_date` | data/hora | Olist · pedidos | Data e hora da entrega ao cliente. |
| `order_estimated_delivery_date` | data/hora | Olist · pedidos | Data de entrega prometida ao cliente na compra. |
| `mes_compra` | texto | calculada | Ano e mês da compra (AAAA-MM). |
| `review_id` | texto | Olist · avaliações | Identificador da avaliação. |
| `review_score` | inteiro | Olist · avaliações | Nota da avaliação, de 1 a 5. |
| `review_creation_date` | data/hora | Olist · avaliações | Data em que a pesquisa de satisfação foi enviada ao cliente. |
| `review_answer_timestamp` | data/hora | Olist · avaliações | Data e hora da resposta à pesquisa. |
| `tem_comentario` | texto | calculada | Verdadeiro se o cliente escreveu comentário na avaliação. |
| `customer_zip_code_prefix` | texto | Olist · clientes | Cinco primeiros dígitos do CEP do cliente. |
| `customer_city` | texto | Olist · clientes | Cidade do cliente (maiúsculas, sem acentos). |
| `customer_state` | texto | Olist · clientes | UF do cliente (sigla). |
| `cliente_nome_uf` | texto | IBGE · Localidades | Nome do estado do cliente. |
| `cliente_regiao` | texto | IBGE · Localidades | Região do estado do cliente (Norte, Nordeste, Centro-Oeste, Sudeste, Sul). |
| `n_itens` | inteiro | calculada · itens | Quantidade de itens (unidades) do pedido. |
| `n_produtos` | inteiro | calculada · itens | Quantidade de produtos diferentes no pedido. |
| `n_vendedores` | inteiro | calculada · itens | Quantidade de vendedores diferentes no pedido. |
| `n_categorias` | inteiro | calculada · itens | Quantidade de categorias diferentes no pedido. |
| `valor_produtos` | decimal | calculada · itens | Soma dos preços dos itens, em R$. |
| `valor_frete` | decimal | calculada · itens | Soma do frete dos itens, em R$. |
| `frete_pct` | decimal | calculada · itens | Participação do frete no valor total (frete / (produtos + frete)). |
| `peso_total_g` | inteiro | calculada · produtos | Soma do peso dos produtos do pedido, em gramas. |
| `categoria_principal` | texto | Olist · produtos | Categoria (em português) do item mais caro do pedido; 'sem_categoria' quando ausente. |
| `categoria_en_principal` | texto | Olist · produtos + tradução | Categoria principal em inglês (tabela de tradução do Olist). |
| `seller_id_principal` | texto | Olist · itens | Vendedor do item mais caro do pedido. |
| `seller_state_principal` | texto | Olist · vendedores | UF do vendedor do item mais caro. |
| `vendedor_regiao_principal` | texto | IBGE · Localidades | Região da UF do vendedor do item mais caro. |
| `mesma_uf` | booleano | calculada | Verdadeiro se cliente e vendedor principal estão no mesmo estado. |
| `tempo_entrega_dias` | decimal | calculada | Dias entre a compra e a entrega ao cliente (com fração). |
| `prazo_prometido_dias` | inteiro | calculada | Dias entre a compra e a data de entrega prometida. |
| `atraso_dias` | inteiro | calculada | Data de entrega menos data prometida, em dias; positivo = atraso, zero ou negativo = no prazo. |
| `atrasado` | booleano | calculada | Verdadeiro se atraso_dias > 0. |
| `faixa_atraso` | categoria (texto) | calculada | Faixa do atraso: no prazo, 1 a 3, 4 a 7, 8 a 14, 15 dias ou mais. |
| `nota_baixa` | booleano | calculada | Verdadeiro se a nota é 1 ou 2. |
| `respondeu_antes_da_entrega` | booleano | calculada | Verdadeiro se o cliente respondeu a pesquisa antes de receber o pedido. |

## Tabelas de apoio (`dados/tratados/`)

| arquivo | granularidade | chave |
|---|---|---|
| `fato_pedidos.csv` | um pedido (todos os status) | `order_id` |
| `fato_itens.csv` | um item de um pedido | `order_id` + `order_item_id` |
| `dim_clientes.csv` | um `customer_id` | `customer_id` |
| `dim_produtos.csv` | um produto, com categoria em português e inglês | `product_id` |
| `dim_vendedores.csv` | um vendedor | `seller_id` |
| `dim_uf.csv` | uma UF, com nome e região (IBGE) | `uf` |
