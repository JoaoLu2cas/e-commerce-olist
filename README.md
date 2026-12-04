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
|  João Luccas Marques| @JoaoLu2cas |
| Matheus Marques Portela | @oPortela |
| Victor Duarte | @victor-duarte-madaleno |
| Victor Manoel | @VictorMoraes-PRO |


## Fontes de dados

| # | Papel | Fonte | Publicador | Link | Formato | Data da coleta | Arquivo em `dados/brutos/` |
|---|---|---|---|---|---|---|---|
| 1 | **Principal** | Pedidos (`olist_orders_dataset`) | Olist (via Kaggle) | [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | CSV | 2026-12-03 | `olist/olist_orders_dataset.csv` |
| 2 | **Principal** | Avaliações (`olist_order_reviews_dataset`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/olist_order_reviews_dataset.csv` |
| 3 | Nova | Itens dos pedidos (`olist_order_items_dataset`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/olist_order_items_dataset.csv` |
| 4 | Nova | Produtos (`olist_products_dataset`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/olist_products_dataset.csv` |
| 5 | Nova | Clientes (`olist_customers_dataset`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/olist_customers_dataset.csv` |
| 6 | Nova | Vendedores (`olist_sellers_dataset`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/olist_sellers_dataset.csv` |
| 7 | Nova | Tradução de categorias (`product_category_name_translation`) | Olist (via Kaggle) | mesmo link | CSV | 2026-12-03 | `olist/product_category_name_translation.csv` |
| 8 | Nova · **outro publicador** | API de Localidades — estados (UF → região) | IBGE | [servicodados.ibge.gov.br/api/v1/localidades/estados](https://servicodados.ibge.gov.br/api/v1/localidades/estados) ([documentação](https://servicodados.ibge.gov.br/api/docs/localidades)) | JSON (API) | 2026-12-03 (registrada em `ibge_estados_meta.json`) | `ibge_estados.json` |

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

### Resultado da integração (CP1)

| Junção | Linhas antes → depois | Sem correspondência | Motivo |
|---|---|---|---|
| pedidos ← avaliações (`left`) | 99.441 → 99.441 | 768 pedidos sem avaliação | cliente não respondeu a pesquisa |
| pedidos ← clientes (`left`) | 99.441 → 99.441 | 0 | — |
| pedidos ← IBGE, UF do cliente (`left`) | 99.441 → 99.441 | 0 | — |
| itens ← produtos (`left`) | 112.650 → 112.650 | 0 | — |
| itens ← tradução de categorias (`left`) | 112.650 → 112.650 | 1.627 itens | 1.603 sem categoria no cadastro; 24 de 2 categorias sem tradução |
| itens ← vendedores e IBGE (`left`) | 112.650 → 112.650 | 0 | — |
| pedidos ← resumo dos itens (`inner`) | 99.441 → 98.666 | 775 pedidos sem itens | indisponíveis e cancelados |

Tabela final: **95.824 pedidos entregues e avaliados** (96,4% dos pedidos).

O desenho completo do fluxo está em [`docs/diagrama_fluxo.md`](docs/diagrama_fluxo.md) e as colunas da tabela final em [`docs/dicionario_dados.md`](docs/dicionario_dados.md).

## Como obter os dados

1. Baixe o zip do Kaggle (link acima; é preciso estar logado) e extraia os CSVs em `dados/brutos/olist/`.
   Os arquivos `olist_geolocation_dataset.csv` e `olist_order_payments_dataset.csv` não são usados e ficam fora do repositório (`.gitignore`).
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

## CP2 — Banco SQLite e primeiras consultas

O notebook `02_etl_sql.ipynb` carrega os sete CSVs tratados com `sqlite3` e
`DataFrame.to_sql`, usando os nomes e tipos explícitos de `sql/esquemas.json`.
IDs, CEPs e datas ISO ficam como `TEXT`, booleanos como `INTEGER` (0/1),
ausências como `NULL` e medidas como `REAL`. Índices únicos protegem as chaves;
as relações entre tabelas são auditadas na carga (não são constraints FOREIGN KEY).

As **seis consultas comentadas** em [`sql/consultas.sql`](sql/consultas.sql)
são executadas diretamente pelo notebook: status, atraso versus avaliação,
estados (**JOIN de três tabelas**), evolução mensal, categorias e qualidade
(nulos, duplicidades e chaves sem par). As saídas ficam salvas no notebook.

O banco gerado tem **124,26 MB**, acima dos 100 MB do enunciado. Por isso,
`dados/projeto.db` fica fora do Git e a entrega inclui o
[`script gerador`](scripts/gerar_banco.py), os CSVs e o esquema. Após instalar
`requirements.txt`, execute na raiz:

```bash
python scripts/gerar_banco.py
```

O comando recria `dados/projeto.db`, valida contagens, tipos, valores e relações,
executa `PRAGMA integrity_check` e imprime as seis consultas. A reexecução não
acumula registros. O notebook 02 usa essa mesma implementação.

Checklist CP2:

- [x] Notebooks 01 e 02 executados do início ao fim, sem erros.
- [x] Consultas comentadas e conferência dos resultados com Pandas.
- [x] Dados tratados salvos em `dados/tratados/`.
- [x] Script para reproduzir o banco acima de 100 MB.

Repositório para entrega: [JoaoLu2cas/e-commerce-olist](https://github.com/JoaoLu2cas/e-commerce-olist).
As alterações locais devem ser commitadas e enviadas antes de entregar o link.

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

- [x] CP1 (Semana 16): fontes definidas, extraídas e integradas; todas as junções validadas (`notebooks/01_extracao_integracao.ipynb`)
- [x] CP2 (Semana 17): banco SQLite e consultas
- [ ] CP3 (Semana 18): perguntas, hipóteses e rascunho do painel
- [ ] Entrega final (Semana 19): resumo executivo, slides e vídeo do pitch

## Pitch

Vídeo do pitch: _link a incluir na entrega final_
