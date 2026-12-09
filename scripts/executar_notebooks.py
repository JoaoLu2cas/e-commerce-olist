"""Executa os três notebooks com kernels novos e salva somente execuções completas."""
import json
from pathlib import Path
import sys
import tempfile

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager

RAIZ = Path(__file__).resolve().parents[1]


def executar():
    nomes = sys.argv[1:] or [
        '01_extracao_integracao.ipynb',
        '02_etl_sql.ipynb',
        '03_eda_visualizacao.ipynb',
    ]
    with tempfile.TemporaryDirectory(prefix='olist-kernel-') as pasta:
        kernel = Path(pasta) / 'olist'
        kernel.mkdir()
        (kernel / 'kernel.json').write_text(json.dumps({
            'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'],
            'display_name': 'Olist validation', 'language': 'python',
            'env': {'IPYTHONDIR': str(Path(pasta) / 'ipython')},
        }), encoding='utf-8')
        for nome in nomes:
            caminho = RAIZ / 'notebooks' / nome
            notebook = nbformat.read(caminho, as_version=4)
            gerenciador = KernelManager(kernel_name='olist',
                kernel_spec_manager=KernelSpecManager(kernel_dirs=[pasta]))
            print(f'Executando {nome}...', flush=True)
            try:
                NotebookClient(notebook, km=gerenciador, timeout=600,
                    resources={'metadata': {'path': str(RAIZ)}}).execute()
            finally:
                if gerenciador.has_kernel:
                    gerenciador.shutdown_kernel(now=True)
            codigos = [c for c in notebook.cells if c.cell_type == 'code']
            assert all(c.execution_count is not None for c in codigos)
            assert not any(o.output_type == 'error' for c in codigos for o in c.outputs)
            nbformat.write(notebook, caminho)
            print(f'OK: {nome}, {len(codigos)} células de código.', flush=True)


if __name__ == '__main__':
    executar()
