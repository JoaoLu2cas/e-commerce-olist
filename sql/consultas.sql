-- Q1: Quantos pedidos existem em cada status? Inclui todos os pedidos.
SELECT order_status, COUNT(*) AS pedidos
FROM fato_pedidos GROUP BY order_status ORDER BY pedidos DESC, order_status;

-- Q2: Como a nota varia entre entregas no prazo e atrasadas?
-- Universo: pedidos entregues e avaliados do CP1. Associação não implica causalidade.
SELECT atrasado, COUNT(*) AS pedidos, ROUND(AVG(review_score), 3) AS nota_media,
       ROUND(100.0 * AVG(nota_baixa), 2) AS pct_nota_baixa
FROM pedidos_analise GROUP BY atrasado ORDER BY atrasado;

-- Q3: Quais estados apresentam maior percentual de atraso?
-- JOIN entre três tabelas com chaves únicas: não multiplica pedidos.
SELECT u.uf, u.nome_uf, u.regiao, COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(p.atrasado), 2) AS pct_atrasado,
       ROUND(AVG(p.review_score), 3) AS nota_media
FROM pedidos_analise AS p
JOIN dim_clientes AS c ON c.customer_id = p.customer_id
JOIN dim_uf AS u ON u.uf = c.customer_state
GROUP BY u.uf, u.nome_uf, u.regiao ORDER BY pct_atrasado DESC, u.uf;

-- Q4: Como variam atraso e avaliação por mês de compra?
-- Os meses das extremidades têm cobertura parcial.
SELECT mes_compra, COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(atrasado), 2) AS pct_atrasado,
       ROUND(AVG(review_score), 3) AS nota_media
FROM pedidos_analise GROUP BY mes_compra ORDER BY mes_compra;

-- Q5: Quais categorias principais concentram mais pedidos da base de análise?
-- A categoria principal é a do item mais caro, definida no CP1.
SELECT categoria_principal, COUNT(*) AS pedidos,
       ROUND(AVG(review_score), 3) AS nota_media,
       ROUND(100.0 * AVG(atrasado), 2) AS pct_atrasado
FROM pedidos_analise GROUP BY categoria_principal
ORDER BY pedidos DESC, categoria_principal LIMIT 10;

-- Q6: Há nulos, duplicidades ou chaves sem par?
-- Ausências de avaliação e pedidos sem itens são preservados no CP1.
SELECT 'pedidos_sem_avaliacao' AS indicador, COUNT(*) AS quantidade
FROM fato_pedidos WHERE review_score IS NULL
UNION ALL
SELECT 'entregues_sem_data', COUNT(*) FROM fato_pedidos
WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL
UNION ALL
SELECT 'pedidos_sem_itens', COUNT(*) FROM fato_pedidos AS p
WHERE NOT EXISTS (SELECT 1 FROM fato_itens AS i WHERE i.order_id = p.order_id)
UNION ALL
SELECT 'pedidos_duplicados', COUNT(*) FROM (
    SELECT order_id FROM fato_pedidos GROUP BY order_id HAVING COUNT(*) > 1
)
UNION ALL
SELECT 'itens_duplicados', COUNT(*) FROM (
    SELECT order_id, order_item_id FROM fato_itens
    GROUP BY order_id, order_item_id HAVING COUNT(*) > 1
)
UNION ALL
SELECT 'itens_sem_pedido', COUNT(*) FROM fato_itens AS i
LEFT JOIN fato_pedidos AS p ON p.order_id = i.order_id WHERE p.order_id IS NULL
UNION ALL
SELECT 'pedidos_sem_cliente', COUNT(*) FROM fato_pedidos AS p
LEFT JOIN dim_clientes AS c ON c.customer_id = p.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT 'analise_sem_nota_ou_atraso', COUNT(*) FROM pedidos_analise
WHERE review_score IS NULL OR atraso_dias IS NULL;

-- Q7: Quais categorias têm atraso acima da média, com pelo menos 500 pedidos?
-- CTE e subconsulta definem a referência global. HAVING evita grupos pequenos.
WITH referencia AS (SELECT AVG(atrasado) AS taxa FROM vw_painel_pedidos)
SELECT categoria_principal, COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(atrasado), 2) AS pct_atrasado,
       ROUND(SUM(valor_produtos), 2) AS valor_produtos_reais
FROM vw_painel_pedidos
GROUP BY categoria_principal
HAVING COUNT(*) >= 500 AND AVG(atrasado) > (SELECT taxa FROM referencia)
ORDER BY pct_atrasado DESC, categoria_principal;

-- Q8: A nota cai à medida que aumenta a faixa de atraso?
-- CASE define ordem de negócio e separa atrasos de entregas no prazo.
SELECT faixa_atraso, COUNT(*) AS pedidos,
       ROUND(AVG(review_score), 3) AS nota_media,
       ROUND(100.0 * AVG(nota_baixa), 2) AS pct_nota_baixa
FROM vw_painel_pedidos
GROUP BY faixa_atraso
ORDER BY CASE faixa_atraso WHEN 'no prazo' THEN 0 WHEN '1 a 3 dias' THEN 1
         WHEN '4 a 7 dias' THEN 2 WHEN '8 a 14 dias' THEN 3 ELSE 4 END;

-- Q9: Em 2017, pedidos com vendedor principal na mesma UF atrasaram menos?
-- WHERE delimita um ano completo. strftime demonstra manipulação de datas.
SELECT strftime('%Y', order_purchase_timestamp) AS ano, mesma_uf,
       COUNT(*) AS pedidos, ROUND(100.0 * AVG(atrasado), 2) AS pct_atrasado,
       ROUND(AVG(tempo_entrega_dias), 2) AS entrega_media_dias
FROM vw_painel_pedidos
WHERE order_purchase_timestamp >= '2017-01-01' AND order_purchase_timestamp < '2018-01-01'
GROUP BY strftime('%Y', order_purchase_timestamp), mesma_uf
ORDER BY mesma_uf;

-- Q10: Como se distribuem as notas de 1 a 5 na população do painel?
-- Subconsulta no denominador transforma contagens em percentuais.
SELECT review_score AS nota, COUNT(*) AS pedidos,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM vw_painel_pedidos), 2) AS pct_pedidos
FROM vw_painel_pedidos GROUP BY review_score ORDER BY review_score;
