"""Apresentacao geral para o CLIENTE (Secretaria de Saude do Recife): pouco jargao, foco em velocidade e seguranca.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_00_geral [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

from docs.apresentacao.gerador.base import lines, CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "00_Apresentacao_Geral_Cliente.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("EquiDados", "Para uma saúde mais equitativa em Recife: enxergar onde o cadastro falha e apoiar as equipes a tempo",
       "Apresentação à Secretaria de Saúde do Recife · CESAR School",
       "Abertura (30 s): somos o grupo da CESAR School e viemos mostrar uma ferramenta que ajuda a Secretaria a enxergar quem está ficando de fora do cadastro e a apoiar as equipes antes que o problema aconteça.")

# 2 ---------------------------------------------------------------- desafio
s = d.novo("O desafio: o cadastro precisa mostrar quem é atendido",
           "A política de equidade depende de o profissional perguntar e registrar. Se o campo fica em branco, a Secretaria não enxerga a população atendida e não consegue planejar. A pergunta do projeto é onde isso acontece e quais equipes precisam de apoio.")
for i, (a, b) in enumerate([("Raça/cor", "Base da política de saúde da população negra"),
                            ("Deficiência", "Mostra quem precisa de acessibilidade e cuidado"),
                            ("Orientação sexual e identidade de gênero", "Base da política de saúde LGBTQIAPN+")]):
    y = 1.7 + i * 1.3
    d.box(s, 0.7, y, 6.4, 1.1, MIST)
    d.badge(s, 0.95, y + 0.28, i + 1)
    d.text(s, 1.75, y + 0.12, 5.2, 0.45, a, size=18, bold=True, color=DARK)
    d.text(s, 1.75, y + 0.58, 5.2, 0.45, b, size=14)
d.box(s, 7.6, 1.7, 5.0, 3.7, DARK)
d.text(s, 7.95, 1.95, 4.3, 0.4, "A pergunta que a ferramenta responde", size=14, bold=True, color=GOLD)
d.text(s, 7.95, 2.5, 4.3, 2.0, "Onde o cadastro está falhando e quais equipes precisam de apoio antes que a falha aconteça?", size=24, font="Cambria", color=WHITE)
d.text(s, 7.95, 4.75, 4.3, 0.5, "Para apoiar equipes, nunca para avaliar pessoas.", size=14, color=MIST, italic=True)
d.text(s, 0.7, 5.8, 11.9, 0.7, "Sem registro, a política vira estimativa. Com registro, vira decisão: onde capacitar, onde reforçar e onde investir.", size=16, color=GREY)

# 3 ---------------------------------------------------------------- o que entrega
s = d.novo("O que o EquiDados entrega",
           "Três verbos: enxergar, priorizar e acompanhar. O gestor abre o painel e responde sem planilha.")
for i, (a, b, cor) in enumerate([("Enxergar", "Quanto do cadastro está preenchido, por distrito, unidade e equipe, com mapas e comparação com o Censo.", TEAL),
                                 ("Priorizar", "Quais equipes têm maior chance de preencher pouco no próximo mês, para apoiar antes.", CORAL),
                                 ("Acompanhar", "A evolução mês a mês, para saber se o apoio funcionou.", SAGE)]):
    x = 0.7 + i * 4.05
    d.box(s, x, 1.8, 3.85, 3.4, MIST)
    d.box(s, x + 0.3, 2.1, 0.7, 0.7, cor, MSO_SHAPE.OVAL)
    d.text(s, x + 0.3, 3.0, 3.3, 0.5, a, size=26, bold=True, font="Cambria", color=DARK)
    d.text(s, x + 0.3, 3.65, 3.3, 1.5, b, size=15)
d.text(s, 0.7, 5.7, 11.9, 0.8, "Tudo em uma tela, no navegador, sem instalar nada.", size=20, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 4 ---------------------------------------------------------------- 5 telas
s = d.novo("O painel em 5 telas", "Menu enxuto de propósito: cinco telas para o gestor. O que é técnico fica escondido atrás de um botão (Modo técnico) para não poluir.")
telas = [("visao_geral.png", "Visão geral", "Resumo por distrito"), ("equidade.png", "Equidade e qualidade", "Por profissional e mês"),
         ("mapas.png", "Mapas", "Distritos e unidades"), ("equipes.png", "Equipes", "Quem precisa de apoio"),
         ("risco.png", "Risco", "Previsão do próximo mês")]
for i, (img, nome, leg) in enumerate(telas):
    x = 0.7 + i * 2.4
    d.tela(s, img, x, 1.9, 2.25)
    d.text(s, x, 3.55, 2.25, 0.35, nome, size=15, bold=True, color=DARK, align=PP_ALIGN.CENTER)
    d.text(s, x, 3.9, 2.25, 0.35, leg, size=12, color=GREY, align=PP_ALIGN.CENTER)
d.box(s, 0.7, 4.7, 11.9, 1.7, MIST)
d.text(s, 1.0, 4.9, 11.3, 1.4, [[("Para quem não é técnico: ", {"bold": True, "color": DARK}), ("cada tela traz uma explicação curta de “o que mostra” e “como ler”, com aviso quando um número é pouco confiável.", {})],
                               [("Para quem quer ir fundo: ", {"bold": True, "color": DARK}), ("o Modo técnico libera estatística, consultas e validação, sem mudar o que o gestor vê.", {})]], size=16, space=10)

# 5 ---------------------------------------------------------------- velocidade 1
s = d.novo("Velocidade: do arquivo ao painel em poucos passos",
           "Hoje o consolidado sai de planilhas montadas à mão. Aqui o administrador envia o arquivo do PEC, o sistema confere sozinho e publica. Se houver erro, ele aponta qual linha e qual campo.")
passos = [("Enviar", "O administrador envia o arquivo exportado do PEC."), ("Conferir", "O sistema valida formato, campos e regras sozinho e mostra o que está errado."),
          ("Publicar", "Se está tudo certo, os dados entram e o painel já reflete.")]
for i, (a, b) in enumerate(passos):
    x = 0.7 + i * 4.15
    d.cartao(s, x, 1.9, 3.7, 2.7, a, b, num=i + 1, cor=TEAL if i < 2 else SAGE, tam_corpo=15)
    if i < 2:
        d.seta(s, x + 3.75, 3.0)
d.box(s, 0.7, 5.0, 11.9, 1.4, DARK)
d.text(s, 1.1, 5.2, 11.1, 1.0, "Menos retrabalho: erros aparecem antes de entrar no painel, e quem importa não precisa saber de banco de dados.", size=20, font="Cambria", color=WHITE, anchor=None)

# 6 ---------------------------------------------------------------- velocidade 2
s = d.novo("Velocidade: saber onde agir antes do problema",
           "A tela de Risco usa o histórico de cada equipe para indicar quais têm maior chance de preencher pouco no mês seguinte. Importante: hoje é demonstração com dados estatísticos. O modelo praticamente empata com a média histórica da própria equipe, e dizemos isso na tela.")
d.tela(s, "risco.png", 0.7, 1.8, 7.0)
d.text(s, 8.2, 1.8, 4.5, 0.9, "Em vez de descobrir depois, saber antes", size=22, bold=True, font="Cambria", color=DARK)
d.text(s, 8.2, 2.9, 4.5, 3.4, lines(["Aponta, para o mês seguinte, as equipes com maior chance de baixo preenchimento.",
                                     "Serve para priorizar apoio e capacitação, não para avaliar profissionais.",
                                     "Honesta sobre os limites: mostra o quanto o modelo acrescenta e avisa que é demonstração."]),
       size=16, bullets=True, space=14)

# 7 ---------------------------------------------------------------- velocidade 3
s = d.novo("Velocidade: sempre atualizado, sem parar o sistema",
           "A cada mudança no código, testes automáticos rodam antes de ir para o ar. O app publica sozinho. Isso reduz o risco de uma correção quebrar outra coisa.")
for i, (a, b, cor) in enumerate([("Testes automáticos", "Cada alteração passa por mais de 340 testes antes de ir ao ar.", TEAL),
                                 ("Publicação automática", "Aprovada a alteração, o sistema se atualiza sozinho em poucos minutos.", SAGE),
                                 ("Acesso pelo navegador", "Nada para instalar: basta o link e o login institucional.", CORAL)]):
    x = 0.7 + i * 4.05
    d.cartao(s, x, 1.9, 3.85, 3.4, a, b, num=i + 1, cor=cor, tam_corpo=16)
d.text(s, 0.7, 5.8, 11.9, 0.6, "Resultado: correções e melhorias chegam rápido, com menos risco.", size=20, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 8 ---------------------------------------------------------------- seguranca 1
s = d.novo("Segurança: cada pessoa vê só o que precisa",
           "Login com conta Google. Três perfis. O analista só lê o painel; o administrador importa dados; o super administrador gerencia usuários e a parte técnica. Alterações de perfil ficam registradas.")
for i, (a, quem, pode, cor) in enumerate([("Analista", "Quem consulta", "Vê as 5 telas do painel.", TEAL),
                                          ("Administrador", "Gerente que alimenta os dados", "Tudo do analista, mais importar dados do PEC.", SAGE),
                                          ("Super administrador", "Equipe responsável", "Tudo do administrador, mais gerenciar usuários e a área técnica.", CORAL)]):
    x = 0.7 + i * 4.05
    d.box(s, x, 1.8, 3.85, 3.5, MIST)
    d.box(s, x, 1.8, 3.85, 0.18, cor, MSO_SHAPE.RECTANGLE)
    d.text(s, x + 0.3, 2.25, 3.3, 0.5, a, size=24, bold=True, font="Cambria", color=DARK)
    d.text(s, x + 0.3, 2.9, 3.3, 0.4, quem, size=14, bold=True, color=GREY)
    d.text(s, x + 0.3, 3.45, 3.3, 1.7, pode, size=16)
d.text(s, 0.7, 5.75, 11.9, 0.7, "Login institucional, sem senha própria para guardar, e registro de quem mudou o acesso de quem.", size=18, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 9 ---------------------------------------------------------------- seguranca 2
s = d.novo("Segurança: dados protegidos e rastreáveis",
           "Quatro pilares: regras no próprio banco (não dependem só da tela), rastro de quem alterou o quê, ambiente de teste separado dos dados reais e segredos fora do código. Hoje os dados são simulados: não há pessoa real no sistema.")
cards = [("Regras no banco", "Proteções valem mesmo se alguém tentar contornar a tela, como não guardar orientação sexual e identidade de gênero de menores de 10 anos."),
         ("Quem fez o quê", "Alterações de dados e de acesso ficam registradas, com autor e horário."),
         ("Teste separado", "Os testes automáticos rodam em uma cópia do banco, nunca nos dados reais."),
         ("Segredos protegidos", "Senhas e chaves ficam em cofres do serviço, nunca no código nem no repositório.")]
for i, (a, b) in enumerate(cards):
    x = 0.7 + (i % 2) * 6.1
    y = 1.8 + (i // 2) * 2.35
    d.cartao(s, x, y, 5.8, 2.15, a, b, num=i + 1, cor=TEAL if i % 2 == 0 else CORAL, tam_corpo=14)
d.text(s, 0.7, 6.5, 11.9, 0.4, "Hoje: dados estatísticos, sem pessoa real e sem identificador.", size=14, color=GREY, italic=True, align=PP_ALIGN.CENTER)

# 10 --------------------------------------------------------------- por tras
s = d.novo("Como funciona por trás, em uma figura",
           "Sem entrar em ferramentas: os dados entram e são conferidos, ficam guardados com proteção, viram o painel e a previsão. Os detalhes técnicos estão nas apresentações temáticas.")
etapas = [("Dados", "Arquivos do PEC e dados públicos (CNES, Censo)"), ("Banco seguro", "Guarda, confere e protege"),
          ("Painel e previsão", "As 5 telas e o risco do próximo mês"), ("Decisão", "Apoio e capacitação das equipes certas")]
for i, (a, b) in enumerate(etapas):
    x = 0.7 + i * 3.1
    d.box(s, x, 2.0, 2.8, 3.2, DARK if i == 3 else MIST)
    d.badge(s, x + 0.2, 2.25, i + 1, CORAL if i == 3 else TEAL)
    d.text(s, x + 0.2, 3.15, 2.4, 0.5, a, size=22, bold=True, color=WHITE if i == 3 else DARK)
    d.text(s, x + 0.2, 3.8, 2.4, 1.3, b, size=16, color=MIST if i == 3 else INK)
    if i < 3:
        d.seta(s, x + 2.85, 3.45, 0.2, 0.3)
d.text(s, 0.7, 5.8, 11.9, 0.9, "Cada parte pode ser aprofundada: estatística, previsão, banco de dados e publicação têm apresentação própria.", size=16, color=GREY, align=PP_ALIGN.CENTER)

# 11 --------------------------------------------------------------- proximos passos
s = d.novo("Próximos passos", "Fechar pedindo o dado real: com um primeiro lote do PEC, o painel passa de demonstração a ferramenta de gestão.")
for i, (a, b) in enumerate([("Receber o primeiro lote do PEC", "Importar pelo fluxo validado e ver o painel com dado real."),
                            ("Refazer a previsão com dado real", "O modelo de hoje é demonstração; com o PEC ele deve ser retreinado e revisto."),
                            ("Definir quem usa e como", "Escolher administradores e analistas e combinar a rotina de atualização."),
                            ("Ajustar com a Secretaria", "Rodadas curtas de feedback sobre as telas e as faixas de alerta.")]):
    y = 1.6 + i * 1.12
    d.box(s, 0.7, y, 11.9, 0.98, MIST)
    d.badge(s, 0.95, y + 0.22, i + 1, CORAL if i == 0 else TEAL)
    d.text(s, 1.75, y + 0.1, 10.6, 0.4, a, size=18, bold=True, color=DARK)
    d.text(s, 1.75, y + 0.52, 10.6, 0.4, b, size=14)
d.text(s, 0.7, 6.2, 11.9, 0.5, "Obrigado! Perguntas?", size=22, font="Cambria", bold=True, color=ROXO, align=PP_ALIGN.CENTER)

d.fechar(SAIDA)
