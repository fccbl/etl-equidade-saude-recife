"""Exemplo de preenchimento do arquivo de importacao: CSV e Excel com linhas ficticias e um guia das colunas.

As linhas de exemplo sao FICTICIAS e passam no validador (ha teste automatico). Os codigos de equipe vem do cadastro
(CNES) para o exemplo ser valido de verdade; os ids comecam com EX- para ficarem facil de reconhecer.
Documento completo: docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md
"""
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ORDEM = ["id_externo_atendimento", "id_externo_pessoa", "codigo_equipe", "data_hora_atendimento", "tipo_atendimento",
         "profissional_tipo", "turno_atendimento", "data_nascimento", "codigo_microarea", "raca_cor", "deficiencia",
         "deseja_informar_orientacao_sexual", "orientacao_sexual", "deseja_informar_identidade_genero", "identidade_genero",
         "nome_social"]

# (coluna, obrigatoria?, o que e, valores aceitos)
GUIA = [
    ("id_externo_atendimento", True, "Código pseudonimizado do atendimento, único no arquivo e entre lotes. Nunca CPF ou CNS.", "texto livre, ex.: A000123"),
    ("id_externo_pessoa", False, "Código pseudonimizado da pessoa. Agrupa vários atendimentos da mesma pessoa.", "texto livre"),
    ("codigo_equipe", True, "INE da equipe, como no CNES. A equipe precisa existir no cadastro.", "código de equipe existente"),
    ("data_hora_atendimento", True, "Quando houve o atendimento. Não pode estar no futuro.", "AAAA-MM-DD ou AAAA-MM-DD HH:MM"),
    ("tipo_atendimento", True, "Tipo do atendimento.", "Primeira consulta | Retorno"),
    ("profissional_tipo", True, "Quem atendeu.", "ACS | Enfermeiro | Médico"),
    ("turno_atendimento", False, "Turno do atendimento.", "Manhã | Tarde | Noite"),
    ("data_nascimento", True, "Define a idade (máximo 120) e a regra de menores de 10 anos.", "AAAA-MM-DD"),
    ("codigo_microarea", False, "Microárea da equipe. Mantenha o zero à esquerda.", "ex.: 01"),
    ("raca_cor", False, "Raça/cor autodeclarada. Vazio = não coletado.", "Amarela | Branca | Indígena | Parda | Preta"),
    ("deficiencia", False, "Vazio = não coletado. 'Nenhuma' não se combina com outra categoria.",
     "Nenhuma, ou categorias separadas por ;  (Auditiva, Visual, Física, Intelectual/Cognitiva, TEA, Outra)"),
    ("deseja_informar_orientacao_sexual", False, "A pessoa foi perguntada e quis informar? Vazio = não perguntado. 'Não' é resposta válida.",
     "Sim | Não | vazio"),
    ("orientacao_sexual", False, "Só quando o campo anterior for Sim (e então é obrigatória).",
     "Assexual | Bissexual | Gay | Heterossexual | Lésbica | Outro | Pansexual"),
    ("deseja_informar_identidade_genero", False, "Mesma lógica da orientação sexual.", "Sim | Não | vazio"),
    ("identidade_genero", False, "Só quando o campo anterior for Sim (e então é obrigatória).",
     "Homem cisgênero | Homem transgênero | Mulher cisgênero | Mulher transgênero | Não-Binário | Outro | Travesti"),
    ("nome_social", False, "Somente a marca 'Preenchido'. O nome em si nunca deve constar no arquivo.", "Preenchido | vazio"),
]

COMO_PREENCHER = [
    "1. Uma linha por atendimento. O cabeçalho (linha 1) não pode ser alterado nem ter colunas a mais.",
    "2. O arquivo é desidentificado: sem nome, CPF, CNS, telefone, e-mail ou endereço. Colunas assim rejeitam o arquivo inteiro.",
    "3. Campo vazio = não coletado ou não perguntado. É diferente de 'Não' (a pessoa foi perguntada e preferiu não informar).",
    "4. Datas no formato AAAA-MM-DD (ex.: 2026-09-14), com hora opcional (2026-09-14 09:30). Mantenha as colunas como TEXTO.",
    "5. Pessoa com menos de 10 anos: deixe orientação sexual, identidade de gênero e nome social vazios (o banco os descarta).",
    "6. Para enviar: Arquivo > Salvar como > CSV UTF-8 (delimitado por vírgulas). Ponto e vírgula também é aceito.",
    "7. As linhas de exemplo são fictícias: APAGUE-as antes de enviar. Os ids EX-... não devem ir para o sistema.",
]


def linhas_exemplo(equipes: list[str]) -> pd.DataFrame:
    """6 linhas ficticias que cobrem os casos do dia a dia. `equipes`: codigos (INE) que existem no cadastro."""
    e = (list(equipes) or ["INE_DA_EQUIPE"]) * 3
    linhas = [
        # completo: perguntou orientacao e genero e a pessoa quis informar
        ["EX-0001", "EX-P-0001", e[0], "2026-09-14 09:30", "Primeira consulta", "ACS", "Manhã", "1987-03-02", "01", "Parda",
         "Nenhuma", "Sim", "Heterossexual", "Sim", "Mulher cisgênero", ""],
        # perguntou e a pessoa preferiu nao informar ('Não' e resposta valida); duas deficiencias
        ["EX-0002", "EX-P-0002", e[0], "2026-09-14 10:15", "Retorno", "Enfermeiro", "Manhã", "1975-11-20", "02", "Preta",
         "Visual;Auditiva", "Não", "", "Não", "", ""],
        # nada coletado: campos vazios (nao e o mesmo que 'Não')
        ["EX-0003", "EX-P-0003", e[1], "2026-09-15", "Primeira consulta", "Médico", "Tarde", "1962-07-08", "", "",
         "", "", "", "", "", ""],
        # crianca de menos de 10 anos: sem orientacao, genero ou nome social
        ["EX-0004", "EX-P-0004", e[1], "2026-09-16 14:00", "Retorno", "ACS", "Tarde", "2019-01-15", "03", "Branca",
         "Nenhuma", "", "", "", "", ""],
        # nome social preenchido (so a marca) e pessoa que vem de novo (mesmo id_externo_pessoa, nas duas linhas abaixo)
        ["EX-0005", "EX-P-0005", e[2], "2026-09-17 08:45", "Primeira consulta", "Enfermeiro", "Manhã", "1999-05-30", "01", "Parda",
         "Nenhuma", "Sim", "Bissexual", "Sim", "Homem transgênero", "Preenchido"],
        ["EX-0006", "EX-P-0005", e[2], "2026-10-02 16:20", "Retorno", "Médico", "Tarde", "1999-05-30", "01", "Parda",
         "Nenhuma", "Sim", "Bissexual", "Sim", "Homem transgênero", "Preenchido"],
    ]
    return pd.DataFrame(linhas, columns=ORDEM)


def modelo_csv(equipes: list[str]) -> bytes:
    """CSV de exemplo (UTF-8 com BOM, que o Excel abre com os acentos certos; o importador aceita o BOM)."""
    return linhas_exemplo(equipes).to_csv(index=False).encode("utf-8-sig")


def tabela_guia() -> pd.DataFrame:
    return pd.DataFrame([{"Coluna": c, "Obrigatória": "sim" if o else "não", "O que é": d, "Valores aceitos": v}
                         for c, o, d, v in GUIA])


def modelo_xlsx(equipes: list[str]) -> bytes:
    """Excel com 3 abas: Modelo (cabecalho + exemplos, colunas em formato texto), Como preencher e Valores aceitos."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Modelo"
    exemplo = linhas_exemplo(equipes)
    ws.append(ORDEM)
    for linha in exemplo.itertuples(index=False):
        ws.append([v if v != "" else None for v in linha])
    cab = PatternFill("solid", fgColor="4527A0")
    for celula in ws[1]:
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = cab
    for linha in ws.iter_rows():                                 # texto nas celulas existentes: 01 nao vira 1, data nao vira numero
        for celula in linha:
            celula.number_format = "@"
    ws.freeze_panes = "A2"
    for i, nome in enumerate(ORDEM, start=1):
        dim = ws.column_dimensions[ws.cell(row=1, column=i).column_letter]
        dim.width = max(len(nome) + 2, 14)
        dim.number_format = "@"                                  # linhas novas que a pessoa digitar tambem entram como texto

    ajuda = wb.create_sheet("Como preencher")
    ajuda.append(["Como preencher o arquivo de importação do PEC"])
    ajuda["A1"].font = Font(bold=True, size=13)
    ajuda.append([])
    for texto in COMO_PREENCHER:
        ajuda.append([texto])
    ajuda.column_dimensions["A"].width = 130
    for linha in ajuda.iter_rows(min_row=3):
        linha[0].alignment = Alignment(wrap_text=True, vertical="top")

    valores = wb.create_sheet("Valores aceitos")
    valores.append(["Coluna", "Obrigatória", "O que é", "Valores aceitos"])
    for celula in valores[1]:
        celula.font = Font(bold=True)
    for c, o, d, v in GUIA:
        valores.append([c, "sim" if o else "não", d, v])
    for letra, largura in zip("ABCD", (34, 12, 80, 70)):
        valores.column_dimensions[letra].width = largura
    for linha in valores.iter_rows(min_row=2):
        for celula in linha:
            celula.alignment = Alignment(wrap_text=True, vertical="top")
    valores.freeze_panes = "A2"

    saida = BytesIO()
    wb.save(saida)
    return saida.getvalue()
