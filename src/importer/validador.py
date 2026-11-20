"""Leitura e validacao do arquivo de importacao. Funcoes puras: sem banco, faceis de testar.

Erros BLOQUEIAM a publicacao; avisos nao. O relatorio aponta linha e coluna (cabecalho = linha 1).
"""
import csv
import io
from dataclasses import dataclass, field
from datetime import datetime

import numpy as np
import pandas as pd

from src.importer import contrato as C


@dataclass(frozen=True)
class Problema:
    linha: int | None            # None = problema do arquivo/cabecalho
    coluna: str | None
    codigo: str
    mensagem: str

    def como_dict(self) -> dict:
        return {"linha": self.linha, "coluna": self.coluna, "codigo": self.codigo, "mensagem": self.mensagem}


@dataclass
class Dominios:
    """Valores validos, lidos do banco (schema pec) ou fixados nos testes."""
    raca_cor: set[str]
    identidade_genero: set[str]
    orientacao_sexual: set[str]
    deficiencia: set[str]
    tipo_atendimento: set[str]
    tipo_profissional: set[str]
    equipes: set[str]
    ids_atendimento_publicados: set[str] = field(default_factory=set)


@dataclass
class Relatorio:
    total_linhas: int = 0
    erros: list[Problema] = field(default_factory=list)
    avisos: list[Problema] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.erros


def _mapa(valores: set[str]) -> dict[str, str]:
    return {C.normalizar(v): v for v in valores}


# ---------------------------------------------------------------------------
# Leitura (bytes -> DataFrame de strings) e checagem do cabecalho
# ---------------------------------------------------------------------------
def ler_csv(conteudo: bytes) -> tuple[pd.DataFrame | None, list[Problema]]:
    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, [Problema(None, None, "codificacao", "O arquivo deve estar em UTF-8.")]
    primeira = texto.split("\n", 1)[0]
    if not primeira.strip():
        return None, [Problema(None, None, "arquivo_vazio", "O arquivo esta vazio ou sem cabecalho.")]
    sep = ";" if primeira.count(";") > primeira.count(",") else ","
    try:
        linhas = list(csv.reader(io.StringIO(texto), delimiter=sep))
    except csv.Error as ex:
        return None, [Problema(None, None, "csv_invalido", f"CSV invalido: {ex}")]
    cabecalho, corpo = linhas[0], [l for l in linhas[1:] if any(c.strip() for c in l)]

    problemas: list[Problema] = []
    nomes = [C.normalizar(c) for c in cabecalho]
    vistos: set[str] = set()
    for n, original in zip(nomes, cabecalho):
        if n in vistos:
            problemas.append(Problema(1, original, "coluna_duplicada", f"Coluna repetida: {original!r}."))
        vistos.add(n)
        if n in C.COLUNAS:
            continue
        if C.PADRAO_IDENTIFICAVEL.search(n):
            problemas.append(Problema(1, original, "coluna_identificavel",
                                      f"A coluna {original!r} parece conter dado de identificacao. O arquivo deve ser "
                                      f"DESIDENTIFICADO (LGPD): remova a coluna e reenvie."))
        else:
            problemas.append(Problema(1, original, "coluna_desconhecida",
                                      f"Coluna fora do contrato: {original!r}. Colunas aceitas: {', '.join(C.COLUNAS)}."))
    for obrigatoria in C.OBRIGATORIAS:
        if obrigatoria not in vistos:
            problemas.append(Problema(1, obrigatoria, "coluna_obrigatoria_ausente",
                                      f"Coluna obrigatoria ausente: {obrigatoria}."))
    if len(corpo) > C.MAX_LINHAS:
        problemas.append(Problema(None, None, "arquivo_grande", f"Mais de {C.MAX_LINHAS} linhas; divida em lotes."))
    if not corpo and not problemas:
        problemas.append(Problema(None, None, "sem_linhas", "O arquivo nao tem linhas de dados."))
    if problemas:
        return None, problemas

    for i, l in enumerate(corpo, start=2):
        if len(l) != len(cabecalho):
            problemas.append(Problema(i, None, "colunas_a_mais_ou_a_menos",
                                      f"A linha tem {len(l)} campos; o cabecalho tem {len(cabecalho)}."))
    if problemas:
        return None, problemas
    df = pd.DataFrame(corpo, columns=nomes, dtype=str)
    for opcional in C.OPCIONAIS:
        if opcional not in df:
            df[opcional] = ""
    df = df[C.COLUNAS].apply(lambda s: s.str.strip())
    df.index = range(2, len(df) + 2)         # indice = numero da linha no arquivo
    return df, []


# ---------------------------------------------------------------------------
# Validacao das linhas
# ---------------------------------------------------------------------------
def validar(df: pd.DataFrame, dom: Dominios, hoje: datetime | None = None) -> tuple[Relatorio, pd.DataFrame]:
    """Retorna (relatorio, df normalizado: categorias canonicas, datas e booleanos convertidos)."""
    hoje = hoje or datetime.now()
    rel = Relatorio(total_linhas=len(df))
    out = df.copy()

    def erro(mascara, coluna, codigo, msg, aviso=False):
        alvo = rel.avisos if aviso else rel.erros
        for linha in out.index[np.asarray(mascara, dtype=bool)]:
            alvo.append(Problema(int(linha), coluna, codigo, msg))

    vazio = lambda col: out[col] == ""

    for col in C.OBRIGATORIAS:
        erro(vazio(col), col, "obrigatorio", f"{col} e obrigatorio.")

    # ---- identificadores pseudonimizados ----
    ide = out["id_externo_atendimento"]
    erro(ide.map(C.parece_documento), "id_externo_atendimento", "identificador_pessoal_suspeito",
         "O identificador parece CPF/CNS. Use um codigo pseudonimizado, nunca um documento.")
    erro((ide != "") & ide.duplicated(keep=False), "id_externo_atendimento", "duplicado_no_arquivo",
         "id_externo_atendimento repetido no arquivo.")
    erro(ide.isin(dom.ids_atendimento_publicados), "id_externo_atendimento", "ja_publicado",
         "Atendimento ja publicado em outro lote. Reverta o lote anterior antes de reenviar.")
    pid = out["id_externo_pessoa"]
    erro(pid.map(lambda v: v != "" and C.parece_documento(v)), "id_externo_pessoa", "identificador_pessoal_suspeito",
         "O identificador parece CPF/CNS. Use um codigo pseudonimizado, nunca um documento.")

    # ---- equipe ----
    erro((out["codigo_equipe"] != "") & ~out["codigo_equipe"].isin(dom.equipes), "codigo_equipe", "equipe_desconhecida",
         "Equipe nao encontrada no cadastro CNES.")

    # ---- datas ----
    dh = pd.to_datetime(out["data_hora_atendimento"].where(~vazio("data_hora_atendimento")), errors="coerce", format="ISO8601")
    erro(~vazio("data_hora_atendimento") & dh.isna(), "data_hora_atendimento", "data_invalida",
         "Use AAAA-MM-DD ou AAAA-MM-DD HH:MM[:SS].")
    erro(dh > pd.Timestamp(hoje) + pd.Timedelta(days=1), "data_hora_atendimento", "data_futura",
         "Data do atendimento no futuro.")
    nasc = pd.to_datetime(out["data_nascimento"].where(~vazio("data_nascimento")), errors="coerce", format="%Y-%m-%d")
    erro(~vazio("data_nascimento") & nasc.isna(), "data_nascimento", "data_invalida", "Use AAAA-MM-DD.")
    erro(nasc.notna() & dh.notna() & (nasc > dh), "data_nascimento", "nascimento_depois_do_atendimento",
         "Nascimento posterior ao atendimento.")
    idade = ((dh - nasc).dt.days / 365.2425)
    erro(idade > C.IDADE_MAXIMA, "data_nascimento", "idade_impossivel", f"Idade acima de {C.IDADE_MAXIMA} anos.")
    com_pessoa = pid != ""
    conflito = com_pessoa & (out.assign(_n=nasc.dt.date.astype(str)).groupby("id_externo_pessoa")["_n"].transform("nunique") > 1)
    erro(conflito, "data_nascimento", "nascimento_conflitante", "A mesma pessoa tem datas de nascimento diferentes.")

    # ---- categorias (aceita variacao de acento/caixa e devolve a forma canonica) ----
    def canonico(col: str, valores: set[str], codigo: str, obrigatorio: bool = False):
        m = _mapa(valores)
        norm = out[col].map(C.normalizar)
        invalido = (out[col] != "") & ~norm.isin(m)
        erro(invalido, col, codigo, f"Valor invalido em {col}. Validos: {', '.join(sorted(valores))}.")
        out[col] = [m.get(n, "" if v == "" else v) for n, v in zip(norm, out[col])]

    canonico("tipo_atendimento", dom.tipo_atendimento, "categoria_invalida")
    canonico("profissional_tipo", dom.tipo_profissional, "categoria_invalida")
    canonico("turno_atendimento", C.TURNOS, "categoria_invalida")
    canonico("raca_cor", dom.raca_cor, "categoria_invalida")
    canonico("orientacao_sexual", dom.orientacao_sexual, "categoria_invalida")
    canonico("identidade_genero", dom.identidade_genero, "categoria_invalida")

    # ---- "deseja informar?" <-> categoria (Sim <=> preenchida) ----
    simnao = {"sim": True, "nao": False, "": None}
    for campo, cat in (("deseja_informar_orientacao_sexual", "orientacao_sexual"),
                       ("deseja_informar_identidade_genero", "identidade_genero")):
        norm = out[campo].map(C.normalizar)
        erro(~norm.isin(simnao), campo, "valor_invalido", f"{campo}: use Sim, Não ou deixe vazio (nao perguntado).")
        deseja = norm.map(simnao)
        erro(deseja.eq(True) & vazio(cat), cat, "sim_sem_categoria", f"{campo} = Sim exige {cat} preenchida.")
        erro(deseja.ne(True) & ~vazio(cat), cat, "categoria_sem_consentimento",
             f"{cat} informada sem {campo} = Sim. Nao e permitido guardar categoria sem consentimento.")
        out[campo] = deseja

    # ---- nome social: so a marca, nunca o nome ----
    marca_ok = out["nome_social"].map(C.normalizar).isin({"", C.normalizar(C.MARCA_NOME_SOCIAL)})
    erro(~marca_ok, "nome_social", "nome_social_invalido",
         f"Informe apenas a marca '{C.MARCA_NOME_SOCIAL}'. O NOME social nao deve constar no arquivo (LGPD).")
    out["nome_social"] = out["nome_social"].map(lambda v: C.MARCA_NOME_SOCIAL if v else "")

    # ---- deficiencia ----
    m_def = _mapa(dom.deficiencia | {"Nenhuma"})
    listas = []
    for linha, bruto in out["deficiencia"].items():
        itens = [i.strip() for i in bruto.split(";") if i.strip()] if bruto else []
        canon = [m_def.get(C.normalizar(i)) for i in itens]
        if any(c is None for c in canon):
            rel.erros.append(Problema(int(linha), "deficiencia", "categoria_invalida",
                                      f"Valor invalido em deficiencia. Validos: Nenhuma, {', '.join(sorted(dom.deficiencia))}."))
            canon = [c for c in canon if c]
        if "Nenhuma" in canon and len(canon) > 1:
            rel.erros.append(Problema(int(linha), "deficiencia", "nenhuma_combinada",
                                      "'Nenhuma' nao pode ser combinada com outra categoria."))
        listas.append(sorted(set(canon)))
    out["deficiencia"] = listas

    # ---- avisos (nao bloqueiam) ----
    menor = (idade < 10) & ((out["orientacao_sexual"] != "") | (out["identidade_genero"] != "") | (out["nome_social"] != "")
                            | out["deseja_informar_orientacao_sexual"].notna() | out["deseja_informar_identidade_genero"].notna())
    erro(menor, "data_nascimento", "menor_de_10_sera_limpo",
         "Pessoa com menos de 10 anos: orientacao, genero e nome social serao descartados (regra da analise).", aviso=True)

    out["data_hora"] = dh
    out["nascimento"] = nasc.dt.date
    return rel, out
