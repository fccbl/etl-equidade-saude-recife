"""Contrato do arquivo de importacao do PEC (CSV, uma linha por atendimento, DESIDENTIFICADO).

Somente as colunas abaixo sao aceitas. Qualquer outra coluna rejeita o arquivo inteiro: isso e a
barreira de LGPD (orientacao sexual e deficiencia sao dados pessoais sensiveis).
Documentacao para quem exporta o arquivo: docs/banco-de-dados/FORMATO_IMPORTACAO_PEC.md
"""
import re
import unicodedata

OBRIGATORIAS = [
    "id_externo_atendimento",   # chave pseudonimizada do atendimento (NUNCA CPF/CNS)
    "codigo_equipe",            # INE da equipe (CNES)
    "data_hora_atendimento",    # AAAA-MM-DD ou AAAA-MM-DD HH:MM[:SS]
    "tipo_atendimento",         # Primeira consulta | Retorno
    "profissional_tipo",        # ACS | Enfermeiro | Médico
    "data_nascimento",          # AAAA-MM-DD
]
OPCIONAIS = [
    "id_externo_pessoa",        # chave pseudonimizada da pessoa; agrupa varios atendimentos
    "turno_atendimento",        # Manhã | Tarde | Noite
    "codigo_microarea",         # ex.: 01
    "raca_cor",                 # categorias da ficha; vazio = nao coletado
    "deficiencia",              # Nenhuma | categorias da ficha separadas por ';'; vazio = nao coletado
    "deseja_informar_orientacao_sexual",   # Sim | Não | vazio (= nao perguntado)
    "orientacao_sexual",        # somente se deseja_informar = Sim
    "deseja_informar_identidade_genero",
    "identidade_genero",
    "nome_social",              # somente a marca 'Preenchido'; o NOME nunca deve vir no arquivo
]
COLUNAS = OBRIGATORIAS + OPCIONAIS

TURNOS = {"Manhã", "Tarde", "Noite"}
MARCA_NOME_SOCIAL = "Preenchido"
MAX_LINHAS = 200_000
IDADE_MAXIMA = 120

# Nomes de coluna que indicam dado de identificacao (para uma mensagem de erro mais util).
PADRAO_IDENTIFICAVEL = re.compile(
    r"(nome|cpf|cns|\brg\b|telefone|fone|celular|e?-?mail|endereco|logradouro|cep|\bmae\b|\bpai\b|rua|bairro)")


def normalizar(texto: str) -> str:
    """minusculas, sem acento, espacos viram _ (para comparar cabecalhos e categorias)."""
    sem = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", "_", sem.strip().lower())


def parece_documento(valor: str) -> bool:
    """CPF (11 digitos) ou CNS (15 digitos) como identificador: suspeito de nao ser pseudonimo."""
    so_digitos = re.sub(r"[.\-\s]", "", valor)
    return so_digitos.isdigit() and len(so_digitos) in (11, 15)
