"""Carga reproduzível do CP2: python scripts/gerar_banco.py."""
from pathlib import Path
import json
import sqlite3
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ESQUEMAS = json.loads((RAIZ / 'sql' / 'esquemas.json').read_text(encoding='utf-8'))
BOOLEANOS = 'tem_comentario tem_avaliacao mesma_uf atrasado nota_baixa respondeu_antes_da_entrega'.split()
CHAVES = {
    'dim_uf': ['uf'], 'dim_clientes': ['customer_id'],
    'dim_produtos': ['product_id'], 'dim_vendedores': ['seller_id'],
    'fato_pedidos': ['order_id'], 'fato_itens': ['order_id', 'order_item_id'],
    'pedidos_analise': ['order_id'],
}
RELACOES = [
    ('dim_clientes', 'customer_state', 'dim_uf', 'uf'),
    ('dim_vendedores', 'seller_state', 'dim_uf', 'uf'),
    ('fato_pedidos', 'customer_id', 'dim_clientes', 'customer_id'),
    ('fato_itens', 'order_id', 'fato_pedidos', 'order_id'),
    ('fato_itens', 'product_id', 'dim_produtos', 'product_id'),
    ('fato_itens', 'seller_id', 'dim_vendedores', 'seller_id'),
    ('pedidos_analise', 'order_id', 'fato_pedidos', 'order_id'),
    ('pedidos_analise', 'customer_id', 'dim_clientes', 'customer_id'),
]


def ler_tratados(raiz=RAIZ):
    tabelas = {}
    for nome, esquema in ESQUEMAS.items():
        df = pd.read_csv(raiz / 'dados' / 'tratados' / f'{nome}.csv', dtype='string')
        if list(df.columns) != list(esquema):
            raise ValueError(f'Colunas diferentes do esquema: {nome}')
        for coluna, tipo in esquema.items():
            if coluna in BOOLEANOS:
                if not df[coluna].dropna().isin(['True', 'False']).all():
                    raise ValueError(f'Booleano inválido: {nome}.{coluna}')
                df[coluna] = df[coluna].map({'True': 1, 'False': 0}).astype('Int64')
            elif tipo in ('INTEGER', 'REAL'):
                df[coluna] = pd.to_numeric(df[coluna], errors='raise').astype(
                    'Int64' if tipo == 'INTEGER' else 'Float64')
        chave = CHAVES[nome]
        assert not df[chave].isna().any().any(), f'Chave nula: {nome}'
        assert not df.duplicated(chave).any(), f'Chave duplicada: {nome}'
        tabelas[nome] = df
    for filha, fk, pai, pk in RELACOES:
        assert tabelas[filha][fk].notna().all(), f'Chave nula: {filha}.{fk}'
        assert tabelas[filha][fk].isin(tabelas[pai][pk]).all(), f'Chave sem par: {filha}.{fk}'
    return tabelas


def carregar_banco(tabelas, destino=RAIZ / 'dados' / 'projeto.db'):
    # Substitui o banco anterior somente depois de validar a nova carga.
    temporario = destino.with_suffix('.tmp.db')
    con = sqlite3.connect(temporario)
    try:
        with con:
            for nome, df in tabelas.items():
                df.to_sql(nome, con, if_exists='replace', index=False,
                          dtype=ESQUEMAS[nome], chunksize=5000)
                chave = ', '.join(CHAVES[nome])
                con.execute(f'CREATE UNIQUE INDEX ux_{nome} ON {nome} ({chave})')
                assert con.execute(f'SELECT COUNT(*) FROM {nome}').fetchone()[0] == len(df)
                assert {r[1]: r[2] for r in con.execute(f'PRAGMA table_info({nome})')} == ESQUEMAS[nome]
                volta = pd.read_sql_query(f'SELECT * FROM {nome} ORDER BY {chave}', con)
                esperado = df.sort_values(CHAVES[nome]).reset_index(drop=True)
                for coluna in df:
                    volta[coluna] = volta[coluna].astype(df[coluna].dtype)
                pd.testing.assert_frame_equal(esperado, volta, check_exact=False, rtol=1e-12)
            for filha, fk, pai, pk in RELACOES:
                sql = (f'SELECT COUNT(*) FROM {filha} AS f LEFT JOIN {pai} AS p '
                       f'ON f.{fk} = p.{pk} WHERE p.{pk} IS NULL')
                assert con.execute(sql).fetchone()[0] == 0
            con.executescript((RAIZ / 'sql' / 'view_final.sql').read_text(encoding='utf-8'))
            assert con.execute('SELECT COUNT(*) FROM vw_painel_pedidos').fetchone()[0] == len(tabelas['pedidos_analise'])
            assert con.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    finally:
        con.close()
    temporario.replace(destino)
    return destino


def ler_consultas(raiz=RAIZ):
    # Arquivo controlado: uma instrução SELECT por bloco, sem ';' em comentários.
    texto = (raiz / 'sql' / 'consultas.sql').read_text(encoding='utf-8')
    return [bloco.strip() + ';' for bloco in texto.split(';') if bloco.strip()]


if __name__ == '__main__':
    banco = carregar_banco(ler_tratados())
    con = sqlite3.connect(banco)
    try:
        for sql in ler_consultas():
            print(sql.splitlines()[0])
            print(pd.read_sql_query(sql, con).to_string(index=False))
    finally:
        con.close()
    print(f'Banco validado: {banco} ({banco.stat().st_size / 1e6:.2f} MB)')
