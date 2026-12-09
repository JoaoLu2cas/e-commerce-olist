-- Base final do painel: uma linha por pedido entregue e avaliado do CP1.
-- A tabela materializada preserva as regras de seleção e categoria principal.
DROP VIEW IF EXISTS vw_painel_pedidos;
CREATE VIEW vw_painel_pedidos AS
SELECT order_id, customer_id, order_purchase_timestamp, mes_compra,
       customer_state AS uf, cliente_regiao AS regiao, categoria_principal,
       review_score, atraso_dias, atrasado, faixa_atraso, nota_baixa,
       tempo_entrega_dias, valor_produtos, valor_frete, n_itens,
       mesma_uf, respondeu_antes_da_entrega
FROM pedidos_analise;
