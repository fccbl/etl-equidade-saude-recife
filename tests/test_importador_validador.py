"""Testes do validador de importacao (puros, sem banco)."""
from datetime import datetime

import pytest

from src.importer import validador as V

DOM = V.Dominios(
    raca_cor={"Amarela", "Branca", "Indígena", "Parda", "Preta"},
    identidade_genero={"Homem cisgênero", "Homem transgênero", "Mulher cisgênero", "Mulher transgênero",
                       "Não-Binário", "Outro", "Travesti"},
    orientacao_sexual={"Assexual", "Bissexual", "Gay", "Heterossexual", "Lésbica", "Outro", "Pansexual"},
    deficiencia={"Auditiva", "Visual", "Física", "Intelectual/Cognitiva", "TEA", "Outra"},
    tipo_atendimento={"Primeira consulta", "Retorno"},
    tipo_profissional={"ACS", "Enfermeiro", "Médico"},
    equipes={"0001", "0002"},
)
HOJE = datetime(2026, 11, 20)
CAB = ("id_externo_atendimento,id_externo_pessoa,codigo_equipe,data_hora_atendimento,tipo_atendimento,profissional_tipo,"
       "data_nascimento,raca_cor,deficiencia,deseja_informar_orientacao_sexual,orientacao_sexual,"
       "deseja_informar_identidade_genero,identidade_genero,nome_social")


def csv(*linhas: str, cab: str = CAB) -> bytes:
    return ("\n".join([cab, *linhas]) + "\n").encode("utf-8")


OK1 = "A1,P1,0001,2026-05-10 09:30,Retorno,Enfermeiro,1990-03-02,Parda,Nenhuma,Sim,Heterossexual,Sim,Mulher cisgênero,"
OK2 = "A2,P2,0002,2026-05-11,Primeira consulta,ACS,1985-07-20,Preta,Visual;Auditiva,Não,,,,"


def validar(conteudo: bytes, dom: V.Dominios = DOM):
    df, problemas = V.ler_csv(conteudo)
    if df is None:
        return None, V.Relatorio(erros=problemas), None
    rel, out = V.validar(df, dom, HOJE)
    return df, rel, out


def codigos(rel: V.Relatorio) -> set[str]:
    return {p.codigo for p in rel.erros}


def test_arquivo_valido():
    _, rel, out = validar(csv(OK1, OK2))
    assert rel.ok and rel.total_linhas == 2 and not rel.avisos
    assert list(out["deficiencia"]) == [["Nenhuma"], ["Auditiva", "Visual"]]
    assert list(out["deseja_informar_orientacao_sexual"]) == [True, False]
    assert out["deseja_informar_identidade_genero"].tolist()[1] is None      # vazio = nao perguntado


def test_normaliza_acento_caixa_e_separador_ponto_e_virgula():
    linha = "A1;P1;0001;2026-05-10;retorno;medico;1990-03-02;PARDA;visual;nao;;;;"
    _, rel, out = validar(csv(linha, cab=CAB.replace(",", ";")))
    assert rel.ok, rel.erros
    assert out.iloc[0]["profissional_tipo"] == "Médico" and out.iloc[0]["raca_cor"] == "Parda"


def test_aceita_bom_utf8():
    df, problemas = V.ler_csv(b"\xef\xbb\xbf" + csv(OK1))
    assert df is not None and not problemas


def test_rejeita_nao_utf8():
    df, problemas = V.ler_csv(csv(OK1).decode().encode("utf-16"))
    assert df is None and problemas[0].codigo == "codificacao"


@pytest.mark.parametrize("coluna", ["nome", "nome_completo", "cpf", "CNS", "telefone", "endereco", "email", "nome_mae"])
def test_rejeita_coluna_identificavel(coluna):
    df, problemas = V.ler_csv(csv(OK1 + ",x", cab=CAB + f",{coluna}"))
    assert df is None and any(p.codigo == "coluna_identificavel" for p in problemas)
    assert "LGPD" in next(p for p in problemas if p.codigo == "coluna_identificavel").mensagem


def test_rejeita_coluna_desconhecida_e_ausente_e_duplicada():
    df, p = V.ler_csv(csv(OK1 + ",x", cab=CAB + ",observacao"))
    assert df is None and any(x.codigo == "coluna_desconhecida" for x in p)
    df, p = V.ler_csv(csv("A1,0001", cab="id_externo_atendimento,codigo_equipe"))
    assert df is None and {x.codigo for x in p} == {"coluna_obrigatoria_ausente"}
    df, p = V.ler_csv(csv(OK1 + ",x", cab=CAB + ",raca_cor"))
    assert df is None and any(x.codigo == "coluna_duplicada" for x in p)


def test_nome_social_so_aceita_a_marca():
    _, rel, _ = validar(csv(OK1.replace("Sim,Mulher cisgênero,", "Sim,Mulher transgênero,Maria da Silva")))
    assert "nome_social_invalido" in codigos(rel)
    _, rel, out = validar(csv(OK1.replace("Sim,Mulher cisgênero,", "Sim,Mulher transgênero,preenchido")))
    assert rel.ok and out.iloc[0]["nome_social"] == "Preenchido"


def test_categoria_exige_consentimento_e_sim_exige_categoria():
    _, rel, _ = validar(csv("A1,P1,0001,2026-05-10,Retorno,ACS,1990-01-01,Parda,,Não,Gay,,,"))
    assert "categoria_sem_consentimento" in codigos(rel)
    _, rel, _ = validar(csv("A1,P1,0001,2026-05-10,Retorno,ACS,1990-01-01,Parda,,,Gay,,,"))     # sem "deseja informar"
    assert "categoria_sem_consentimento" in codigos(rel)
    _, rel, _ = validar(csv("A1,P1,0001,2026-05-10,Retorno,ACS,1990-01-01,Parda,,Sim,,,,"))
    assert "sim_sem_categoria" in codigos(rel)


def test_identificador_parecido_com_cpf_ou_cns_e_rejeitado():
    _, rel, _ = validar(csv(OK1.replace("A1,P1", "123.456.789-09,P1")))
    assert "identificador_pessoal_suspeito" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("A1,P1", "A1,898001234567890")))        # 15 digitos = CNS
    assert "identificador_pessoal_suspeito" in codigos(rel)


def test_duplicado_no_arquivo_e_ja_publicado():
    _, rel, _ = validar(csv(OK1, OK1))
    assert "duplicado_no_arquivo" in codigos(rel)
    dom = V.Dominios(**{**DOM.__dict__, "ids_atendimento_publicados": {"A1"}})
    _, rel, _ = validar(csv(OK1, OK2), dom)
    assert codigos(rel) == {"ja_publicado"} and rel.erros[0].linha == 2


def test_equipe_datas_e_idade():
    _, rel, _ = validar(csv(OK1.replace("0001", "9999")))
    assert "equipe_desconhecida" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("2026-05-10 09:30", "2027-05-10")))
    assert "data_futura" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("2026-05-10 09:30", "10/05/2026")))
    assert "data_invalida" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("1990-03-02", "2027-01-01")))
    assert "nascimento_depois_do_atendimento" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("1990-03-02", "1890-03-02")))
    assert "idade_impossivel" in codigos(rel)


def test_mesma_pessoa_com_nascimentos_diferentes():
    _, rel, _ = validar(csv(OK1, "A9,P1,0001,2026-06-01,Retorno,ACS,1991-03-02,Parda,,,,,,"))
    assert "nascimento_conflitante" in codigos(rel)


def test_categorias_e_deficiencia_invalidas():
    _, rel, _ = validar(csv(OK1.replace("Parda", "Verde")))
    assert "categoria_invalida" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("Nenhuma", "Nenhuma;Visual")))
    assert "nenhuma_combinada" in codigos(rel)
    _, rel, _ = validar(csv(OK1.replace("Nenhuma", "Telepatia")))
    assert "categoria_invalida" in codigos(rel)


def test_menor_de_10_gera_aviso_nao_erro():
    _, rel, _ = validar(csv("A1,P1,0001,2026-05-10,Retorno,ACS,2020-01-01,Parda,,Sim,Gay,,,"))
    assert rel.ok and [a.codigo for a in rel.avisos] == ["menor_de_10_sera_limpo"]


def test_numero_da_linha_aponta_para_o_arquivo():
    _, rel, _ = validar(csv(OK1, OK2.replace("Preta", "Verde")))
    err = next(p for p in rel.erros if p.codigo == "categoria_invalida")
    assert err.linha == 3 and err.coluna == "raca_cor"          # cabecalho = linha 1


def test_campos_vazios_nao_perguntados_sao_validos():
    _, rel, out = validar(csv("A1,,0001,2026-05-10,Retorno,ACS,1990-01-01,,,,,,,"))
    assert rel.ok and out.iloc[0]["deficiencia"] == []


def test_arquivos_degenerados():
    assert V.ler_csv(b"")[0] is None
    assert V.ler_csv((CAB + "\n").encode())[1][0].codigo == "sem_linhas"
    assert V.ler_csv(csv("a,b"))[1][0].codigo == "colunas_a_mais_ou_a_menos"
