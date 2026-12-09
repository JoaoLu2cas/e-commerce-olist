# Projeto Final — Grupo 03 · E-commerce (Olist)

**Disciplina:** Data Science · Engenharia de Software — UniEVANGÉLICA
**Projeto:** Pipeline de Dados, da limpeza à história (3ª VA)

## Tema e pergunta-guia

**Tema:** experiência de compra no e-commerce brasileiro, com dados reais de pedidos do marketplace Olist (2016–2018).

**Pergunta-guia:** *O atraso na entrega derruba a nota da avaliação? Em quais estados e categorias?*

Público-alvo: gestão de operações e logística do marketplace, que prioriza investigações de atraso e acompanha a experiência do cliente.

**Big Idea (versão CP3):** entregas atrasadas concentram avaliações piores; acompanhar frequência e gravidade dos atrasos por região pode orientar investigações operacionais. Os resultados mostram associação, sem estimar o efeito causal de uma intervenção.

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

As **dez consultas comentadas** em [`sql/consultas.sql`](sql/consultas.sql)
são executadas diretamente pelo notebook: status, atraso versus avaliação,
estados (**JOIN de três tabelas**), evolução mensal, categorias e qualidade
(nulos, duplicidades e chaves sem par). No CP3, foram acrescentados CTE,
subconsulta, HAVING, CASE, filtros e funções de data. A matriz de cobertura
está no notebook 02. A VIEW final `vw_painel_pedidos`, definida em
[`sql/view_final.sql`](sql/view_final.sql), alimenta o notebook 03.
As saídas e a conferência com Pandas ficam salvas no notebook.

O banco gerado tem **124,26 MB**, acima dos 100 MB do enunciado. Por isso,
`dados/projeto.db` fica fora do Git e a entrega inclui o
[`script gerador`](scripts/gerar_banco.py), os CSVs e o esquema. Após instalar
`requirements.txt`, execute na raiz:

```bash
python scripts/gerar_banco.py
```

O comando recria `dados/projeto.db`, valida contagens, tipos, valores e relações,
executa `PRAGMA integrity_check`, cria a VIEW final e imprime as dez consultas. A reexecução não
acumula registros. O notebook 02 usa essa mesma implementação.

Checklist CP2:

- [x] Notebooks 01 e 02 executados do início ao fim, sem erros.
- [x] Consultas comentadas e conferência dos resultados com Pandas.
- [x] Dados tratados salvos em `dados/tratados/`.
- [x] Script para reproduzir o banco acima de 100 MB.

Repositório para entrega: [JoaoLu2cas/e-commerce-olist](https://github.com/JoaoLu2cas/e-commerce-olist).
As alterações locais devem ser commitadas e enviadas antes de entregar o link.

## CP3 — Perguntas, hipóteses e painel exploratório

O [`notebook 03`](notebooks/03_eda_visualizacao.ipynb) apresenta as cinco perguntas
e seus critérios antes dos resultados, público-alvo, Big Idea, análises
univariadas e bivariadas e status provisórios:

| Hipótese | Resultado provisório |
|---|---|
| Nota 5 representa mais da metade dos pedidos | Confirmada: 59,2% |
| Atrasados recebem nota média menor | Confirmada: 2,27 contra 4,29 no prazo |
| A nota cai estritamente em cada faixa de atraso | Refutada: 1,67 em 8–14 dias e 1,72 em 15+ dias |
| Nordeste tem mais atraso proporcionalmente que Sudeste | Confirmada: 12,49% contra 6,01% |
| Cliente e vendedor principal na mesma UF têm menos atraso | Confirmada: 4,46% contra 7,89% em UFs diferentes |

“Confirmada” é um status descritivo desta amostra, não um teste causal.
A base tem 95.824 pedidos entregues e avaliados; não inclui todos os pedidos
do marketplace. O notebook também compara as notas excluindo respostas
anteriores à entrega e discute limites de seleção e composição dos grupos.

Foram exportados cinco gráficos individuais e um painel em `figuras/`,
com títulos conclusivos, eixos com unidades e fonte dos dados:

![Rascunho do painel CP3](figuras/06_painel_rascunho.png)

Para reproduzir: execute **01 → 02 → 03**, do início ao fim. O notebook 02
recria o banco e a VIEW; o notebook 03 regenera os seis PNGs.

- [x] Três notebooks executados integralmente sem erro.
- [x] Dez consultas SQL, VIEW final e conferência com Pandas.
- [x] Cinco perguntas e hipóteses com status provisórios.
- [x] Análises com conclusões numéricas e painel com quatro gráficos.
- [x] PNGs com fonte, títulos e eixos identificados.
- [x] Público-alvo e Big Idea no notebook 03.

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
- [x] CP3 (Semana 18): perguntas, hipóteses e rascunho do painel
- [ ] Entrega final (Semana 19): resumo executivo, slides e vídeo do pitch

## Pitch

Vídeo do pitch: _link a incluir na entrega final_
