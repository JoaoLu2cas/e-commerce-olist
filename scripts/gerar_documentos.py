"""Gera os PDFs da entrega a partir da VIEW final e dos PNGs do notebook 03.

Execute após 01 -> 02 -> 03. Não depende de acesso à internet.
"""
from io import BytesIO
from pathlib import Path
import sqlite3
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / 'docs'
FIGURAS = RAIZ / 'figuras'
AZUL, LARANJA, ESCURO = '#23658A', '#C34E24', '#163649'
URL_OLIST = 'https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce'
URL_IBGE = 'https://servicodados.ibge.gov.br/api/v1/localidades/estados'


def numero(v, casas=2):
    return f'{v:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def texto(c, s, x, topo, largura, tamanho=12, cor=ESCURO, bold=False):
    estilo = ParagraphStyle('texto', fontName='DejaVu-Bold' if bold else 'DejaVu',
                            fontSize=tamanho, leading=tamanho*1.35, textColor=colors.HexColor(cor))
    par = Paragraph(s, estilo)
    _, altura = par.wrap(largura, 2000)
    if topo-altura < 0:
        raise ValueError(f'Texto fora da página: {s[:60]}')
    par.drawOn(c, x, topo-altura)
    return topo-altura


def figura(c, imagem, x, y, w, h):
    c.drawImage(ImageReader(imagem), x, y, width=w, height=h,
                preserveAspectRatio=True, anchor='c', mask='auto')


def imagem_plot(funcao, tamanho=(7.8, 4.2)):
    fig, ax = plt.subplots(figsize=tamanho)
    funcao(ax)
    fig.tight_layout(pad=1.2)
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=180, facecolor='white')
    plt.close(fig)
    buf.seek(0)
    return buf


def main():
    fontes = Path(matplotlib.get_data_path()) / 'fonts/ttf'
    for nome, arquivo in [('DejaVu', 'DejaVuSans.ttf'), ('DejaVu-Bold', 'DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(nome, str(fontes / arquivo)))
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                         'axes.spines.top': False, 'axes.spines.right': False})
    banco = RAIZ / 'dados/projeto.db'
    with sqlite3.connect(banco.as_uri()+'?mode=ro', uri=True) as con:
        df = pd.read_sql_query('SELECT * FROM vw_painel_pedidos', con)
    assert df.order_id.is_unique
    atraso = df.groupby('atrasado').agg(n=('order_id', 'size'), nota=('review_score', 'mean'))
    reg = df.groupby('regiao').agg(n=('order_id', 'size'), atrasados=('atrasado', 'sum'), taxa=('atrasado', 'mean'))
    reg.taxa *= 100
    apos = df[df.respondeu_antes_da_entrega == 0].groupby('atrasado').agg(n=('order_id', 'size'), nota=('review_score', 'mean'))
    dif = atraso.loc[0, 'nota']-atraso.loc[1, 'nota']
    dif_apos = apos.loc[0, 'nota']-apos.loc[1, 'nota']
    mensal = df[df.mes_compra.between('2017-01','2018-08')].groupby('mes_compra').atrasado.mean()*100
    periodo = f'{df.order_purchase_timestamp.min()[:10]} a {df.order_purchase_timestamp.max()[:10]}'
    fonte = f'Fonte: Olist (Kaggle) e IBGE. {numero(len(df),0)} pedidos entregues e avaliados. Compras: {periodo}.'
    for nome in ['10_antes_depois.png', '11_painel_final.png']:
        if not (FIGURAS / nome).is_file():
            raise FileNotFoundError(f'Execute o notebook 03: falta {nome}')

    def notas(ax):
        ax.bar(['No prazo', 'Atrasados'], atraso.nota, color=[AZUL,LARANJA])
        ax.set(ylabel='Nota média (pontos, 1 a 5)', xlabel='Situação da entrega', ylim=(0,5.2))
        for i,v in enumerate(atraso.nota): ax.text(i,v+.1,numero(v),ha='center',fontsize=13)

    def regioes(ax):
        r=reg.sort_values('taxa')
        ax.barh(r.index,r.taxa,color=[LARANJA if i=='Nordeste' else AZUL for i in r.index])
        ax.set(xlabel='Pedidos atrasados (%)', ylabel='Região do cliente', xlim=(0,16))
        for i,v in enumerate(r.taxa): ax.text(v+.15,i,numero(v,1)+'%',va='center')

    def meses(ax):
        ax.plot(range(len(mensal)),mensal,color=AZUL,marker='o')
        ax.set_xticks(range(0,len(mensal),3),mensal.index[::3],rotation=25)
        ax.set(xlabel='Mês da compra (ano-mês)',ylabel='Pedidos atrasados (%)',ylim=(0,22))
        ax.grid(axis='y',alpha=.2)

    def sensibilidade(ax):
        x=[0,1]
        ax.bar([v-.18 for v in x],atraso.nota,width=.36,color=AZUL,label='Todas as avaliações')
        ax.bar([v+.18 for v in x],apos.nota,width=.36,color=LARANJA,label='Respondidas após entrega')
        ax.set_xticks(x,['No prazo','Atrasados'])
        ax.set(xlabel='Situação da entrega',ylabel='Nota média (pontos, 1 a 5)',ylim=(0,5.8))
        for i in x:
            ax.text(i-.18,atraso.loc[i,'nota']+.08,numero(atraso.loc[i,'nota']),ha='center')
            ax.text(i+.18,apos.loc[i,'nota']+.08,numero(apos.loc[i,'nota']),ha='center')
        ax.legend(frameon=False,loc='upper right',fontsize=9)

    # Resumo executivo: exatamente uma página A4 e dois gráficos.
    c=canvas.Canvas(str(DOCS/'resumo_executivo.pdf'),pagesize=A4)
    c.setTitle('Resumo executivo - Atrasos e satisfação no Olist')
    w,h=A4
    texto(c,'Atrasos e satisfação no Olist',34,h-30,w-68,21,bold=True)
    texto(c,'Resumo executivo | Grupo 03 | Data Science',34,h-65,w-68,10)
    y=texto(c,'<b>Big Idea.</b> Entregas atrasadas concentram avaliações piores. Combinar frequência, gravidade e volume dos atrasos orienta investigações operacionais, sem estimar o efeito causal de uma intervenção.',34,h-93,w-68,11)
    y=texto(c,f'<b>Público:</b> gestão de operações e logística. <b>Base:</b> {numero(len(df),0)} pedidos entregues e avaliados, de set/2016 a ago/2018. Atraso total: {numero(df.atrasado.mean()*100)}%.',34,y-12,w-68,10)
    topo=y-22
    texto(c,f'Atrasados: nota {numero(dif)} pontos menor',34,topo,252,11,bold=True)
    texto(c,'Nordeste tem a maior taxa de atraso',308,topo,252,11,bold=True)
    figura(c,imagem_plot(notas,(3.5,2.8)),30,topo-225,262,205)
    figura(c,imagem_plot(regioes,(3.7,2.8)),303,topo-225,262,205)
    y=topo-235
    y=texto(c,'Recomendações para investigação',34,y,w-68,13,bold=True)
    for s in [
        f'<b>Operações:</b> investigar rotas do Nordeste ({numero(reg.loc["Nordeste","taxa"])}% de atraso). Considerar o volume do Sudeste: {numero(reg.loc["Sudeste","atrasados"],0)} atrasos, contra {numero(reg.loc["Nordeste","atrasados"],0)} no Nordeste.',
        '<b>Atendimento e logística:</b> testar comunicação preventiva em pedidos com risco de atraso. Monitorar taxa, dias de atraso e avaliação após entrega em grupos comparáveis.',
        f'<b>Planejamento:</b> analisar rotas e categorias no pico de {mensal.idxmax()} ({numero(mensal.max())}%). Atualizar os dados antes de decidir mudanças operacionais atuais.',
    ]:
        y=texto(c,s,34,y-9,w-68,10)
    y=texto(c,'Limitações que mudam a interpretação',34,y-17,w-68,13,bold=True)
    y=texto(c,f'A análise exclui cancelados, não avaliados e registros sem condições de integração. Nota é ordinal e a composição dos grupos difere. Ao excluir respostas anteriores à entrega, a diferença média cai de {numero(dif)} para {numero(dif_apos)} ponto. Os dados são históricos e a associação não demonstra causalidade.',34,y-9,w-68,10)
    if y < 83: raise ValueError('Resumo excede a área de conteúdo')
    texto(c,'Fontes públicas: Olist, Brazilian E-Commerce Public Dataset, e API de Localidades do IBGE.',34,68,w-68,8)
    texto(c,f'<link href="{URL_OLIST}" color="#23658A">Dataset Olist</link> | <link href="{URL_IBGE}" color="#23658A">API IBGE</link> | Método e reprodução: notebooks 01, 02 e 03 do repositório.',34,53,w-68,8)
    c.save()

    # Slides em PDF, destino exigido pelo enunciado.
    W,H=960,540
    c=canvas.Canvas(str(DOCS/'pitch_slides.pdf'),pagesize=(W,H))
    c.setTitle('Pitch - Atrasos e experiência de compra no Olist')
    def slide(titulo,sub=None,pagina=1):
        c.setFillColor(colors.HexColor('#FFFFFF')); c.rect(0,0,W,H,fill=1,stroke=0)
        texto(c,titulo,44,H-32,W-88,27,bold=True)
        if sub: texto(c,sub,44,H-81,W-88,14)
        texto(c,fonte,44,30,W-105,7.5)
        texto(c,str(pagina),W-45,30,20,9)
    def fim(): c.showPage()
    def ponto(titulo,corpo,x,y,largura=350):
        y=texto(c,titulo,x,y,largura,19,bold=True)
        return texto(c,corpo,x,y-12,largura,16)

    c.setFillColor(colors.HexColor(ESCURO)); c.rect(0,0,W,H,fill=1,stroke=0)
    texto(c,'Atrasos e experiência<br/>de compra no Olist',54,442,850,42,cor='#FFFFFF',bold=True)
    texto(c,'Como priorizar investigações logísticas a partir das avaliações dos clientes',56,290,790,23,cor='#E1EDF2')
    texto(c,'Grupo 03 - Data Science - UniEVANGÉLICA',56,170,800,17,cor='#FFFFFF')
    texto(c,'João Luccas Marques · Matheus Marques Portela<br/>Victor Duarte · Victor Manoel',56,130,800,15,cor='#FFFFFF')
    texto(c,'Dados públicos de 2016 a 2018',56,57,800,12,cor='#E1EDF2'); fim()

    slide('O pipeline preserva uma linha por pedido',
          '99.441 pedidos brutos dão origem a 95.824 pedidos na base analítica',2)
    for x,t,b in [(44,'Extrair','7 CSVs públicos do Olist e estados/regiões da API do IBGE.'),
                  (345,'Integrar','Padronizar chaves, selecionar uma avaliação por pedido e validar cada junção.'),
                  (646,'Analisar','7 tabelas SQLite, 10 consultas e uma VIEW para alimentar a EDA.')]:
        ponto(t,b,x,370,265)
    texto(c,'Controle de qualidade',44,224,800,20,bold=True)
    texto(c,'Conferência SQL × Pandas, auditoria de chaves e nulos, contagens antes/depois e execução reproduzível dos três notebooks.',44,184,860,19)
    texto(c,'Recorte: pedidos entregues e avaliados, com itens e datas coerentes.',44,99,860,16); fim()

    slide(f'Atrasados têm nota média {numero(dif)} pontos menor',
          'A comparação é descritiva e inclui avaliações respondidas antes da entrega',3)
    figura(c,imagem_plot(notas),38,78,575,337)
    ponto('6.381 pedidos atrasados','Média de 2,27 pontos, contra 4,29 nos 89.443 pedidos no prazo.',650,367,265)
    ponto('Gravidade importa','Nas faixas de 8 dias ou mais de atraso, as médias ficam abaixo de 2 pontos.',650,220,265); fim()

    slide('Nordeste lidera a taxa, Sudeste concentra o volume',
          'A prioridade depende da frequência relativa e do número de ocorrências',4)
    figura(c,imagem_plot(regioes),35,78,580,337)
    ponto('Nordeste',f'{numero(reg.loc["Nordeste","atrasados"],0)} atrasos em {numero(reg.loc["Nordeste","n"],0)} pedidos. Taxa de {numero(reg.loc["Nordeste","taxa"])}%.',650,367,265)
    ponto('Sudeste',f'{numero(reg.loc["Sudeste","atrasados"],0)} atrasos em {numero(reg.loc["Sudeste","n"],0)} pedidos. Taxa de {numero(reg.loc["Sudeste","taxa"])}%.',650,220,265); fim()

    slide(f'O pico mensal chega a {numero(mensal.max())}% em {mensal.idxmax()}',
          'Coortes por mês da compra, de janeiro/2017 a agosto/2018',5)
    figura(c,imagem_plot(meses),45,80,600,335)
    ponto('Investigar o período','Separar rotas e categorias para entender a composição dos pedidos.',675,361,240)
    ponto('Evitar extrapolação','A série histórica não comprova sazonalidade nem descreve a operação atual.',675,224,240); fim()

    slide(f'A diferença cai para {numero(dif_apos)} ponto após a entrega',
          'Sensibilidade: manter somente avaliações respondidas após o recebimento',6)
    figura(c,imagem_plot(sensibilidade),35,78,600,337)
    ponto('Seleção muda o resultado',f'{numero(df.respondeu_antes_da_entrega.sum(),0)} respostas anteriores à entrega saem desta comparação.',665,370,250)
    ponto('Associação permanece',f'Após o filtro, restam {numero(apos.loc[1,"n"],0)} atrasados. Confundimento e seleção impedem uma conclusão causal.',665,222,250); fim()

    slide('O redesenho torna a comparação regional mais clara',
          'Antes e depois usam exatamente os mesmos dados e mantêm a escala iniciando em zero',7)
    figura(c,FIGURAS/'10_antes_depois.png',35,135,890,285)
    texto(c,'Ordenar as barras, destacar uma região e rotular os valores facilita a leitura sem alterar os resultados.',44,110,870,19); fim()

    slide('O painel combina satisfação, atraso e contexto',
          'Seis gráficos ajudam a localizar segmentos e períodos para investigação',8)
    figura(c,FIGURAS/'11_painel_final.png',42,57,485,360)
    ponto('Leitura operacional','Comparar notas, localizar taxas regionais e observar mudanças ao longo dos meses.',574,365,337)
    ponto('Quatro tipos de gráfico','Barras, linha, histograma e dispersão mostram aspectos diferentes da mesma base.',574,223,337); fim()

    slide('Investigar rotas e testar comunicação preventiva',
          'O estudo orienta prioridades para operações e logística',9)
    y=370
    for t,b in [('Investigar','Cruzar as rotas do Nordeste e o volume do Sudeste com categoria, prazo e período.'),
                ('Testar','Fazer um piloto de comunicação preventiva e acompanhar atraso e satisfação após a entrega.')]:
        y=ponto(t,b,44,y,425)-28
    y=ponto('Limitações','Base histórica e selecionada. Notas ordinais, avaliações antes da entrega e ausência de ajuste causal.',535,370,370)
    ponto('Próximo passo','Atualizar os dados e comparar grupos semelhantes antes de estimar ganhos ou mudar fornecedores.',535,y-28,370)
    texto(c,f'<link href="{URL_OLIST}" color="#23658A">Fonte Olist</link> | <link href="{URL_IBGE}" color="#23658A">Fonte IBGE</link> | <link href="https://github.com/JoaoLu2cas/e-commerce-olist" color="#23658A">Repositório e reprodução</link>',44,77,870,11)
    fim(); c.save()
    print('Gerados: docs/resumo_executivo.pdf (1 página), docs/pitch_slides.pdf (9 slides).')


if __name__ == '__main__':
    main()
