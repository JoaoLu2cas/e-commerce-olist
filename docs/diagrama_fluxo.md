# Diagrama do fluxo de dados

O GitHub desenha o diagrama abaixo automaticamente. Ele mostra o caminho de cada fonte até a tabela final de análise.

```mermaid
flowchart LR
    subgraph E["Extrair"]
        O["Pedidos<br/>olist_orders"]
        R["Avaliações<br/>olist_order_reviews"]
        I["Itens<br/>olist_order_items"]
        P["Produtos<br/>olist_products"]
        T["Tradução de categorias"]
        C["Clientes<br/>olist_customers"]
        S["Vendedores<br/>olist_sellers"]
        G["IBGE · API Localidades<br/>UF → região (JSON)"]
    end

    subgraph TR["Transformar"]
        R1["1 avaliação por pedido<br/>(a respondida por último)"]
        P1["itens + produtos + categoria<br/>+ vendedor + região do vendedor<br/>(left, many_to_one)"]
        A["itens agregados por pedido<br/>groupby + join por índice"]
        PC["pedidos + avaliação + cliente<br/>+ região do cliente<br/>(left)"]
        U["UFs de clientes e vendedores<br/>empilhadas (concat)<br/>para auditar a chave UF"]
    end

    subgraph L["Carregar"]
        F["pedidos_analise.csv<br/>1 linha por pedido entregue e avaliado"]
        FI["fato_itens.csv"]
        FP["fato_pedidos.csv<br/>todos os pedidos enriquecidos"]
        D["dim_clientes, dim_produtos,<br/>dim_vendedores, dim_uf"]
        DB[("projeto.db<br/>SQLite, 7 tabelas e 10 consultas")]
    end

    subgraph V["Analisar e comunicar"]
        VW["VIEW vw_painel_pedidos"]
        EDA["Notebook 03<br/>perguntas, hipóteses e análises"]
        PNG["figuras/<br/>8 gráficos, antes/depois e painel final"]
        PDF["Resumo executivo e slides em PDF"]
    end

    R --> R1
    O --> PC
    R1 --> PC
    C --> PC
    G --> PC
    I --> P1
    P --> P1
    T --> P1
    S --> P1
    G --> P1
    C --> U
    S --> U
    G -. valida .-> U
    P1 --> A
    PC -- "inner por order_id<br/>+ filtro: entregue e avaliado" --> F
    PC --> FP
    A --> F
    P1 --> FI
    C --> D
    P --> D
    S --> D
    G --> D
    F --> DB
    FI --> DB
    FP --> DB
    D --> DB
    DB --> VW
    VW --> EDA
    EDA --> PNG
    PNG --> PDF
    VW --> PDF
```

**Legenda das junções**

| Etapa | Tipo | Por quê |
|---|---|---|
| pedidos ← avaliações, clientes, IBGE | `left` | Enriquecer a tabela principal sem perder pedidos; os sem par ficam visíveis como `left_only`. |
| itens ← produtos, tradução, vendedores, IBGE | `left` | Nenhum item pode sumir; categoria ausente vira `sem_categoria`. |
| pedidos ← resumo dos itens | `inner` | Só interessa pedido que tem itens (sem item não há categoria nem valor para analisar). |
| UFs de clientes + UFs de vendedores | `concat` | Mesma estrutura (uma coluna `uf` + origem); serve para auditar a chave UF contra o IBGE. |
| resumo por UF ← IBGE | `join` (índice) | Indicadores por UF ganham o nome do estado e a região. |
