"""Apresentacao 4: a solucao na parte de banco de dados e a integracao com o Neon. ~10 min.
Uso (raiz do repositorio):  python -m docs.apresentacao.gerador.gerar_04_banco [saida.pptx]
"""
import sys
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from docs.apresentacao.gerador.base import CORAL, DARK, GOLD, GREY, INK, MIST, ROXO, SAGE, TEAL, WHITE, Deck, lines

SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "slides" / "04_Banco_Neon.pptx"
d = Deck()

# 1 ---------------------------------------------------------------- capa
d.capa("Banco de dados e Neon", "Como os dados são organizados, protegidos e integrados à aplicação",
       "Apresentação 4 de 5 · Banco de Dados · CESAR School",
       "Apresentação 4 de 5 (10 min). O banco é o coração: todos os outros componentes (app, API, ML, CI) conversam com ele.")

# 2 ---------------------------------------------------------------- por que
s = d.novo("Por que Postgres, e por que Neon",
           "Postgres porque o problema é relacional (território, equipe, pessoa, atendimento) e a disciplina pede views, funções, triggers e procedures. Neon porque é Postgres serverless gratuito, com branches: dá para copiar o banco inteiro para testar sem risco.")
d.lista(s, 0.7, 1.7, 5.8, 4.4, "Postgres", ["Modelo relacional com chaves e restrições.", "Views, funções, procedures e triggers (Etapa 04).",
                                           "SQL escrito à mão, sem ORM (SQLAlchemy só executa o texto).", "Regras valem para qualquer cliente que conecte."], TEAL, tam=15)
d.lista(s, 6.8, 1.7, 5.8, 4.4, "Neon", ["Postgres serverless: dorme quando ocioso e acorda sob demanda.", "Branches: cópia instantânea do banco a partir da produção.",
                                       "Plano gratuito: bom para o projeto, com limite de 10 branches.", "Logins separados por papel (leitura e importador)."], CORAL, tam=15)
d.text(s, 0.7, 6.3, 11.9, 0.5, "Um só banco, três fontes, um contrato único.", size=18, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 3 ---------------------------------------------------------------- esquemas
s = d.novo("Organização: um esquema por fonte, o mesmo contrato",
           "Os esquemas api (público), mock (dados estatísticos) e pec (real) têm as mesmas tabelas e views. Trocar a fonte no app é trocar o search_path. O esquema app guarda o que é da aplicação: usuários, lotes de importação, execuções de ML, chaves da API e logs.")
for i, (a, b, cor) in enumerate([("api", "Dados públicos: CNES, IBGE, Dados Recife. Sem atendimentos.", TEAL),
                                 ("mock", "Dados estatísticos: atendimentos sintéticos calibrados com PNS e Censo.", GOLD),
                                 ("pec", "Dado real importado em lotes validados. Sensível (LGPD).", SAGE)]):
    x = 0.7 + i * 2.55
    d.box(s, x, 1.7, 2.35, 2.5, MIST)
    d.box(s, x, 1.7, 2.35, 0.16, cor, MSO_SHAPE.RECTANGLE)
    d.text(s, x + 0.2, 2.05, 2.0, 0.5, a, size=24, bold=True, font="Cambria", color=DARK)
    d.text(s, x + 0.2, 2.65, 2.0, 1.5, b, size=13)
d.text(s, 0.7, 4.35, 7.4, 0.8, "mesmas tabelas e views nos três esquemas", size=14, color=GREY, italic=True, align=PP_ALIGN.CENTER)
d.box(s, 8.5, 1.7, 4.1, 3.4, DARK)
d.text(s, 8.8, 1.9, 3.5, 0.4, "Esquema app", size=20, bold=True, font="Cambria", color=GOLD)
d.text(s, 8.8, 2.55, 3.6, 2.5, lines(["usuario_papel e log_usuario", "import_lote e import_staging", "ml_execucao e ml_predicao_equipe", "api_chave",
                                     "fonte_metadados e fonte_atualizacao"]), size=14, color=WHITE, bullets=True, space=6)
d.text(s, 0.7, 5.5, 11.9, 0.8, "Resultado: a aplicação não sabe se o dado é público, estatístico ou real; ela só escolhe o esquema.", size=17, color=DARK, bold=True, align=PP_ALIGN.CENTER)

# 4 ---------------------------------------------------------------- modelo
s = d.novo("O modelo de dados, em uma cadeia",
           "O território vai do distrito sanitário até a micro-área; a pessoa pertence a uma equipe e a uma micro-área; o atendimento é a unidade de observação. Tabelas de domínio guardam raça/cor, deficiência, orientação e identidade de gênero. Tabelas de referência trazem o Censo.")
cad = ["Distrito sanitário", "Unidade de saúde", "Equipe de saúde", "Micro-área", "Pessoa", "Atendimento"]
w = (11.9 - 0.25 * 5) / 6
for i, c in enumerate(cad):
    x = 0.7 + i * (w + 0.25)
    d.box(s, x, 1.8, w, 1.2, DARK if i == 5 else TEAL)
    d.text(s, x + 0.1, 1.8, w - 0.2, 1.2, c, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if i < 5:
        d.seta(s, x + w + 0.02, 2.25, 0.2, 0.3)
d.lista(s, 0.7, 3.4, 3.8, 2.9, "Tabelas de domínio", ["raca_cor, deficiencia", "orientacao_sexual, identidade_genero", "tipo_atendimento, tipo_profissional",
                                                      "pessoa_deficiencia (N para N)"], TEAL, tam=13)
d.lista(s, 4.75, 3.4, 3.8, 2.9, "Referência (Censo e IBGE)", ["censo_raca_cor", "censo_deficiencia", "ref_populacao_negra_distrito", "populacao_bairro"], SAGE, tam=13)
d.lista(s, 8.8, 3.4, 3.8, 2.9, "Índices", ["atendimento por data e por equipe", "atendimento por pessoa e por profissional", "pessoa por equipe, micro-área e raça/cor",
                                            "unidade por distrito"], CORAL, tam=13)

# 5 ---------------------------------------------------------------- views
s = d.novo("Views: o contrato que a aplicação lê",
           "O app, a API e o ML só leem views. Se o esquema da tabela mudar, a view absorve. As views vw_ vieram da Etapa 04 (indicadores de equidade); as v_ servem a telas e à API.")
for i, (a, b) in enumerate([("v_atendimentos", "Atendimentos com território, profissional e campos de equidade."), ("v_equipes", "Equipes com unidade e distrito."),
                            ("v_pessoa_ficha", "Ficha da pessoa para validação por idade (migração 016)."), ("v_unidades_mapa", "Unidades com coordenada dentro do Recife."),
                            ("vw_equidade_distrital", "Indicadores por distrito e comparação com o Censo."), ("vw_completude_por_equipe", "Completude por equipe, base do KPI e do ML.")]):
    x = 0.7 + (i % 3) * 4.05
    y = 1.7 + (i // 3) * 2.2
    d.box(s, x, y, 3.85, 2.0, MIST)
    d.text(s, x + 0.25, y + 0.2, 3.4, 0.45, a, size=17, bold=True, color=TEAL, font="Consolas")
    d.text(s, x + 0.25, y + 0.85, 3.4, 1.1, b, size=14)
d.text(s, 0.7, 6.2, 11.9, 0.5, "Ler pela view = trocar de fonte sem mexer na tela.", size=18, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 6 ---------------------------------------------------------------- regras
s = d.novo("Regras que moram no banco",
           "Trigger que limpa orientação sexual e identidade de gênero de menores de 10 anos; triggers de auditoria em pessoa, atendimento, unidade e equipe; funções de classificação de completude e percentual de pretos e pardos; procedures de atualização e de planejamento de capacitação com cursor.")
d.lista(s, 0.7, 1.7, 3.85, 4.6, "Triggers", ["Limpa dados LGBTQIAPN+ de menores de 10 anos.", "Auditoria de pessoa e de atendimento.", "Auditoria de unidade e de equipe."], CORAL, tam=14)
d.lista(s, 4.75, 1.7, 3.85, 4.6, "Funções", ["Classifica a completude em Baixa, Moderada ou Alta.", "Percentual de pretos e pardos por distrito.", "Auditoria: grava quem mudou o quê."], TEAL, tam=14)
d.lista(s, 8.8, 1.7, 3.8, 4.6, "Procedures", ["Atualizar atendimento.", "Planejar capacitação com cursor, respeitando as vagas por equipe."], SAGE, tam=14)
d.text(s, 0.7, 6.45, 11.9, 0.4, "As regras valem mesmo que alguém contorne a tela.", size=16, color=ROXO, bold=True, align=PP_ALIGN.CENTER)

# 7 ---------------------------------------------------------------- seguranca
s = d.novo("Segurança no banco: logins, papéis e dupla conferência",
           "Dois papéis de banco: v2_leitura (só SELECT) e v2_importador (escreve só o que a importação precisa). Logins dedicados com limite de conexões. As funções SECURITY DEFINER reconferem no banco se quem pede é super admin ativo, então até um cliente adulterado não passa. Não é possível remover o último super admin.")
d.fluxo(s, 1.8, [("App ou API", "Conecta com login dedicado (leitura ou importador)."), ("Papel de banco", "v2_leitura: só lê. v2_importador: escreve só o que a importação precisa."),
                 ("Função que reconfere", "Função SECURITY DEFINER confere no banco o papel (super_admin ativo) antes de gravar."), ("Registro", "log_usuario e log_auditoria guardam autor, antes e depois.")],
        h=2.7, escuro_ultimo=True, tam=14)
d.text(s, 0.7, 4.85, 11.9, 1.4, lines(["Papéis da aplicação com restrição no banco: analista, admin e super_admin.",
                                       "Senhas e URLs ficam em segredos do Render e do GitHub, nunca no repositório.",
                                       "Regra de negócio: o último super admin ativo não pode ser removido."]), size=15, bullets=True, space=8)

# 8 ---------------------------------------------------------------- migracoes
s = d.novo("Migrações: o banco evolui por arquivos numerados",
           "18 migrações em src/db/migracoes. python -m src.db.migrar é idempotente: só aplica o que falta. Arquivos .por_fonte rodam em cada esquema (api, mock, pec). O CI migra o banco de teste antes dos testes.")
d.fluxo(s, 1.7, [("Escrever", "Arquivo SQL numerado (ex.: 016 pessoa-ficha, 017 super-admin)."), ("Migrar", "python -m src.db.migrar aplica só o que falta."),
                 ("Testar", "O CI migra o banco de teste e roda os testes."), ("Produção", "Mesma migração aplicada na produção, com cuidado.")], h=2.4, tam=14)
d.lista(s, 0.7, 4.4, 5.8, 2.0, "O que a numeração garante", ["Ordem e reprodutibilidade.", "Cada ambiente sabe em que versão está."], TEAL, tam=14)
d.lista(s, 6.8, 4.4, 5.8, 2.0, "Cuidado real", ["016 e 017 convivem: a ordem importa.", "Nunca regerar o mock de produção sem refazer os ajustes de idade."], CORAL, tam=14)

# 9 ---------------------------------------------------------------- neon
s = d.novo("Neon na prática: branches para produção, backup e testes",
           "A branch production é a padrão e tem cerca de 228 MB. Há um backup de 22/11. As branches de experimento nasceram da produção. A branch de testes do CI é uma cópia da produção. Os segredos de conexão ficam em: Render (leitura e importador) e GitHub (CI).")
d.box(s, 0.7, 1.7, 5.8, 4.7, MIST)
d.text(s, 1.0, 1.9, 5.2, 0.4, "Branches do projeto", size=18, bold=True, color=TEAL)
for i, (a, b) in enumerate([("production", "padrão; banco real do app"), ("production-backup-2026-11-22", "cópia de segurança"), ("ci-testes", "cópia da produção para o CI"),
                            ("validacao-testes, modelagem-pessoa…", "experimentos da equipe")]):
    y = 2.6 + i * 0.95
    d.box(s, 1.0, y, 5.2, 0.8, WHITE)
    d.text(s, 1.2, y + 0.07, 4.9, 0.35, a, size=14, bold=True, color=DARK, font="Consolas")
    d.text(s, 1.2, y + 0.43, 4.9, 0.3, b, size=12, color=GREY)
d.lista(s, 6.8, 1.7, 5.8, 4.7, "Onde ficam as conexões", ["Render: NEON_DATABASE_URL_LEITURA e _IMPORTADOR.", "GitHub: NEON_DATABASE_URL_CI (branch de testes).",
                                                      "Local: arquivo .env, fora do git.", "Plano gratuito: limite de 10 branches; para criar outra, apaga-se uma."], CORAL, tam=14)

# 10 --------------------------------------------------------------- caso real
s = d.novo("Um caso real: o banco de teste do CI desatualizado",
           "O CI rodava em uma branch de testes que ficou para trás: sem as tabelas novas e com dados antigos. Mesmo com Reset from parent o problema persistiu. Apagamos a branch e criamos outra a partir da produção; o CI passou com 344 testes. Lição: banco de teste nasce da produção, é migrado antes dos testes e nunca é a própria produção.")
d.fluxo(s, 1.7, [("Sintoma", "Teste de validação falhava (5 fora da tolerância, limite 3)."), ("Causa", "Banco de teste com dados e esquemas antigos."),
                 ("Solução", "Apagar e recriar a branch a partir da produção; atualizar o segredo."), ("Resultado", "CI verde: 344 testes passam, 2 pulados.")], h=2.6, escuro_ultimo=True, tam=14)
d.box(s, 0.7, 4.7, 11.9, 1.6, MIST)
d.text(s, 1.0, 4.9, 11.3, 1.3, [[("Lições: ", {"bold": True, "color": DARK}), ("o banco de teste deve nascer da produção; deve ser migrado antes dos testes; e nunca pode ser a própria produção, porque os testes criam e removem dados.", {})]], size=16)

d.fechar(SAIDA)
