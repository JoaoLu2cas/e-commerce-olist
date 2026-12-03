# Projeto Final — Grupo 03 · E-commerce (Olist)

**Disciplina:** Data Science · Engenharia de Software — UniEVANGÉLICA
**Projeto:** Pipeline de Dados, da limpeza à história (3ª VA)

## Tema e pergunta-guia

**Tema:** experiência de compra no e-commerce brasileiro, com dados reais de pedidos do marketplace Olist (2016–2018).

**Pergunta-guia:** *O atraso na entrega derruba a nota da avaliação? Em quais estados e categorias?*

Público-alvo (preliminar, a confirmar na etapa de storytelling): gestão de operações e logística do marketplace, que decide onde investir para reduzir atrasos.

## Integrantes

| Nome | Usuário GitHub |
|---|---|
| _Nome do integrante 1_ | @usuario1 |
| _Nome do integrante 2_ | @usuario2 |
| _Nome do integrante 3_ | @usuario3 |
| _Nome do integrante 4_ | @usuario4 |
| _Nome do integrante 5_ | @usuario5 |

## Fontes de dados

| # | Papel | Fonte | Publicador | Link | Formato | Data da coleta | Arquivo em `dados/brutos/` |
|---|---|---|---|---|---|---|---|
| 1 | **Principal** | Pedidos (`olist_orders_dataset`) | Olist (via Kaggle) | [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | CSV | _AAAA-MM-DD_ | `olist/olist_orders_dataset.csv` |
| 2 | **Principal** | Avaliações (`olist_order_reviews_dataset`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/olist_order_reviews_dataset.csv` |
| 3 | Nova | Itens dos pedidos (`olist_order_items_dataset`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/olist_order_items_dataset.csv` |
| 4 | Nova | Produtos (`olist_products_dataset`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/olist_products_dataset.csv` |
| 5 | Nova | Clientes (`olist_customers_dataset`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/olist_customers_dataset.csv` |
| 6 | Nova | Vendedores (`olist_sellers_dataset`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/olist_sellers_dataset.csv` |
| 7 | Nova | Tradução de categorias (`product_category_name_translation`) | Olist (via Kaggle) | mesmo link | CSV | _AAAA-MM-DD_ | `olist/product_category_name_translation.csv` |
| 8 | Nova · **outro publicador** | API de Localidades — estados (UF → região) | IBGE | [servicodados.ibge.gov.br/api/v1/localidades/estados](https://servicodados.ibge.gov.br/api/v1/localidades/estados) ([documentação](https://servicodados.ibge.gov.br/api/docs/localidades)) | JSON (API) | gravada automaticamente em `ibge_estados_meta.json` | `ibge_estados.json` |

O dataset do Olist é público e distribuído no Kaggle sob a licença CC BY-NC-SA 4.0. Os dados são reais e anonimizados (nomes de lojas e clientes foram substituídos por códigos).

### Chaves de junção

| Junção | Chave | Relação |
|---|---|---|
| pedidos ← avaliações | `order_id` | 1 : 1 (depois de manter uma avaliação por pedido) |
| pedidos ← clientes | `customer_id` | N : 1 |
| clientes ← IBGE | UF (`customer_state` ↔ `sigla`) | N : 1 |
| itens ← produtos | `product_id` | N : 1 |
| produtos ← tradução | `product_category_name` | N : 1 |
| itens ← vendedores | `seller_id` | N : 1 |
| vendedores ← IBGE | UF (`seller_state` ↔ `sigla`) | N : 1 |
| pedidos ← resumo dos itens | `order_id` | 1 : 1 (itens agregados por pedido) |

O desenho completo do fluxo está em [`docs/diagrama_fluxo.md`](docs/diagrama_fluxo.md) e as colunas da tabela final em [`docs/dicionario_dados.md`](docs/dicionario_dados.md).

## Como obter os dados

1. Baixe o zip do Kaggle (link acima; é preciso estar logado) e extraia os CSVs em `dados/brutos/olist/`.
   O arquivo `olist_geolocation_dataset.csv` não é usado e fica fora do repositório (`.gitignore`).
2. A tabela do IBGE é baixada pelo próprio notebook 01 na primeira execução e guardada em `dados/brutos/ibge_estados.json`, junto com a data da coleta. Nas execuções seguintes, o notebook lê o arquivo salvo (para baixar de novo, use `ATUALIZAR_API = True`).

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

Rode os notebooks na ordem, cada um com **Kernel → Restart & Run All**:

1. `notebooks/01_extracao_integracao.ipynb`: leitura, limpeza, harmonização de chaves, junções validadas e CSVs tratados em `dados/tratados/`
2. `notebooks/02_etl_sql.ipynb`: carga no SQLite (`dados/projeto.db`) e consultas *(CP2)*
3. `notebooks/03_eda_visualizacao.ipynb`: perguntas, hipóteses, gráficos e painel *(CP3)*

## Estrutura

```
projeto-grupo03/
├── README.md
├── requirements.txt
├── dados/
│   ├── brutos/          # CSVs do Olist + resposta bruta da API do IBGE
│   ├── tratados/        # CSVs após limpeza e integração (gerados pelo notebook 01)
│   └── projeto.db       # banco SQLite (gerado pelo notebook 02)
├── notebooks/
│   ├── 01_extracao_integracao.ipynb
│   ├── 02_etl_sql.ipynb
│   └── 03_eda_visualizacao.ipynb
├── sql/
│   └── consultas.sql
├── figuras/             # gráficos exportados em PNG
└── docs/
    ├── dicionario_dados.md
    ├── diagrama_fluxo.md
    ├── pitch_slides.pdf
    └── resumo_executivo.pdf
```

## Andamento

- [x] CP1 (Semana 16): fontes definidas e primeiro merge validado
- [ ] CP2 (Semana 17): banco SQLite e consultas
- [ ] CP3 (Semana 18): perguntas, hipóteses e rascunho do painel
- [ ] Entrega final (Semana 19): resumo executivo, slides e vídeo do pitch

## Pitch

Vídeo do pitch: _link a incluir na entrega final_
