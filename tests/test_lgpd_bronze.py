"""LGPD no dado bruto: o CNES devolve CPF do diretor, e-mail e telefone; o projeto nao os guarda."""
import json
from datetime import date
from pathlib import Path

from src.etl import atualizar_api as A
from src.etl.catalogo import POR_NOME
from src.extract.lgpd import minimizar, minimizar_lista, tem_dado_pessoal

RAIZ = Path(__file__).resolve().parents[1]
REG = {"cnes": "1234567", "noFantasia": "UBS X", "cnpj": "11222333000144", "tpPessoa": "3", "bairro": "Boa Vista",
       "cpfDiretorCln": "12345678901", "noEmail": "diretor@exemplo.org", "nuTelefone": "(81) 99999-0000"}


def test_remove_cpf_email_e_telefone_e_preserva_o_resto():
    r = minimizar(REG)
    assert not {"cpfDiretorCln", "noEmail", "nuTelefone"} & set(r)
    assert r["cnes"] == "1234567" and r["noFantasia"] == "UBS X" and r["bairro"] == "Boa Vista"
    assert r["cnpj"] == "11222333000144"                               # CNPJ de empresa e cadastro publico, nao dado pessoal


def test_cnpj_que_guarda_cpf_de_pessoa_fisica_e_removido():
    assert "cnpj" not in minimizar({**REG, "tpPessoa": "1", "cnpj": "12345678901"})
    assert "cnpj" not in minimizar({**REG, "tpPessoa": "3", "cnpj": "123.456.789-01"})      # 11 digitos = CPF, mesmo sem a marca


def test_nao_altera_o_original_e_detecta_o_que_sobrou():
    original = dict(REG)
    minimizar(REG)
    assert REG == original
    assert tem_dado_pessoal([REG]) == {"cpfDiretorCln": 1, "noEmail": 1, "nuTelefone": 1}
    assert tem_dado_pessoal(minimizar_lista([REG])) == {}
    assert tem_dado_pessoal([{"noEmail": "", "nuTelefone": None}]) == {}                    # campo vazio nao conta


def test_runner_rejeita_arquivo_que_traga_dado_pessoal(tmp_path):
    ds = POR_NOME["cnes_estabelecimentos"]
    pasta = tmp_path / ds.pasta
    pasta.mkdir(parents=True)

    def extrator_sem_limpeza(script):
        (pasta / f"{ds.prefixo}_2026-11-20.json").write_text(json.dumps([REG] * 5), encoding="utf-8")
        return True, ""
    r = A.processar(ds, extrator_sem_limpeza, tmp_path, date(2026, 11, 20))
    assert r.status == "rejeitado" and "dados pessoais" in r.mensagem and "cpfDiretorCln" in r.mensagem
    assert list(pasta.glob("*.json")) == []                                                 # o arquivo com CPF nao fica no disco


def test_bronze_versionado_nao_tem_dado_pessoal():
    """Guarda: se alguem rodar um extrator antigo e commitar o resultado, este teste reprova."""
    arquivos = sorted((RAIZ / "data" / "bronze").rglob("*.json"))
    assert arquivos, "bronze vazio"
    for arq in arquivos:
        dados = json.loads(arq.read_text(encoding="utf-8"))
        if isinstance(dados, list) and dados and isinstance(dados[0], dict):
            assert tem_dado_pessoal(dados) == {}, f"{arq.name} traz dado pessoal: rode python -m src.extract.lgpd --limpar-bronze"
