# Roteiro do pitch — aproximadamente 6 minutos

Proposta de divisão para ensaio. O grupo deve adaptar as falas à própria compreensão e cronometrar a gravação real. Este roteiro não comprova presença, duração nem contribuição no Git.

| Tempo previsto | Integrante | Slides | Foco |
|---|---|---|---|
| 0:00–1:30 | João Luccas Marques | 1–2 | Pergunta, fontes e pipeline |
| 1:30–3:00 | Matheus Marques Portela | 3–4 | Nota, atraso e regiões |
| 3:00–4:30 | Victor Duarte | 5–6 | Evolução mensal e sensibilidade |
| 4:30–6:00 | Victor Manoel | 7–9 | Redesenho, painel e recomendações |

## João Luccas — slides 1 e 2

“Somos o Grupo 03 e estudamos a experiência de compra no e-commerce usando dados públicos do Olist. Nossa pergunta foi: pedidos que chegam depois do prazo recebem avaliações piores, e onde esses atrasos se concentram? O público do projeto é a gestão de operações e logística, que precisa escolher quais segmentos investigar.

Usamos sete arquivos CSV do Olist, com pedidos, avaliações, itens, produtos, clientes, vendedores e tradução das categorias. Integramos também a API de Localidades do IBGE para associar estados às regiões brasileiras. As compras analisadas ocorreram entre setembro de 2016 e agosto de 2018.

O primeiro notebook faz a limpeza e a integração. Padronizamos as chaves e mantivemos uma avaliação por pedido para evitar multiplicar linhas nas junções. Registramos contagens e ausências. Dos 99.441 pedidos originais, 95.824 atendem ao recorte: entregues, avaliados, com itens e datas coerentes.

O segundo notebook carrega sete tabelas no SQLite e executa dez consultas. Criamos uma VIEW para alimentar a análise e conferimos resultados com Pandas. O repositório permite reproduzir todo esse caminho até os gráficos e documentos.”

## Matheus — slides 3 e 4

“Antes dos resultados, definimos cinco perguntas com hipóteses e critérios de avaliação. A análise mostrou que 59,2% dos pedidos receberam nota cinco. Mas a distribuição muda quando comparamos a situação da entrega.

Os 89.443 pedidos no prazo tiveram nota média de 4,29. Nos 6.381 atrasados, a média foi 2,27: uma diferença de 2,02 pontos. Nas faixas com oito dias ou mais de atraso, a média ficou abaixo de dois pontos. A hipótese de queda estrita em todas as faixas foi refutada, porque a média passou de 1,67 para 1,72 nas duas últimas faixas.

Na comparação regional, o Nordeste apresentou a maior taxa de atraso: 12,49%, com 1.121 atrasos em 8.975 pedidos. O Sudeste teve taxa menor, de 6,01%, mas reuniu 3.952 atrasos em 65.731 pedidos. Isso mostra por que taxa e volume precisam ser considerados juntos.

A recomendação é investigar rotas e segmentos com esses dois critérios. Esses números descrevem associações e ainda não dizem qual mudança operacional causaria melhora na avaliação.”

## Victor Duarte — slides 5 e 6

“Também analisamos como o atraso varia pelo mês da compra. Entre janeiro de 2017 e agosto de 2018, o pico ocorreu em março de 2018: 18,65%, ou 1.296 atrasados em 6.948 pedidos. A série aponta um período para investigar, mas não permite atribuir a mudança a uma causa nem afirmar que existe uma sazonalidade que vai se repetir.

Uma checagem importante foi observar quando o cliente respondeu à avaliação. Há 4.653 pedidos com respostas anteriores à entrega. Repetimos a comparação retirando esses casos.

Nesse recorte, a média dos pedidos no prazo continuou em aproximadamente 4,29, enquanto a dos atrasados subiu para 3,72. A diferença caiu de 2,02 para 0,57 ponto. Restaram 1.908 pedidos atrasados nesse grupo.

Isso muda a força da interpretação: ainda há associação, mas a seleção das avaliações influencia muito o resultado. Não podemos apresentar a diferença original como o efeito causal do atraso. Também precisamos lembrar que a base não representa cancelados, clientes que não avaliaram ou a operação atual. Os dados são históricos e não incluem todos os fatores que explicam satisfação.”

## Victor Manoel — slides 7 a 9

“Na comunicação visual, fizemos um exercício de antes e depois. O gráfico inicial usava ordem alfabética e várias cores sem significado. Mantivemos os mesmos percentuais e o zero da escala, mas ordenamos as barras, destacamos o Nordeste e colocamos rótulos diretos. Assim a mensagem ficou mais clara sem alterar os dados.

O notebook final tem oito gráficos individuais de quatro tipos: barras, histograma, linha e dispersão. O painel reúne seis deles. A distribuição do tempo mostra uma mediana de 10,21 dias. A dispersão por UF complementa as comparações, mas é agregada e não prova uma relação causal individual.

Nossa Big Idea é que entregas atrasadas concentram avaliações piores, e que frequência, gravidade e volume ajudam a priorizar investigações. Propomos examinar as rotas do Nordeste junto ao volume do Sudeste e testar comunicação preventiva em pedidos com risco de atraso.

O acompanhamento deve medir atraso e satisfação após o recebimento, comparando grupos semelhantes. Antes de aplicar decisões hoje, é necessário atualizar a base. Entregamos o pipeline reproduzível, o painel, os slides e um resumo executivo de uma página com recomendações e limitações.”

## Conferência da gravação e envio

- Ensaiar com os nove slides e ajustar o ritmo para terminar entre 5 e 7 minutos. Os tempos da tabela são uma proposta, não uma duração verificada.
- Confirmar que os quatro integrantes falam e se identificam, com áudio compreensível.
- Publicar no YouTube como não listado ou no Drive com acesso para qualquer pessoa com o link.
- Abrir o link em janela anônima e conferir reprodução sem login.
- Inserir o link real no README e também no campo de texto da tarefa.
- Conferir os arquivos na versão publicada do GitHub e a contribuição real de cada integrante no histórico.

Fontes e números: notebooks 01–03 e VIEW `vw_painel_pedidos`. Slides: `docs/pitch_slides.pdf`. Não apresentar a proposta de intervenção como um ganho já demonstrado.
