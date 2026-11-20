"""Censo 2022 (IBGE) agregado por BAIRRO, para o Recife. Base da populacao por Distrito Sanitario.

Fonte: https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Bairro_csv/
(tres arquivos nacionais: basico, demografia, cor ou raca). O SIDRA nao tem nivel de bairro; este e o caminho oficial.

Os zips sao dados EXTERNOS: so sao lidos como tabela (nunca executados) e os nomes dos membros sao checados.
Salva data/bronze/ibge/censo_bairros_recife_<AAAA-MM-DD>.json.
"""
import csv
import io
import json
import os
import re
import zipfile
from datetime import datetime, timezone

import requests

BASE = ("https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/"
        "Agregados_por_Bairro_csv/")
CODIGO_MUNICIPIO = "2611606"
PASTA_SAIDA = os.path.join(os.path.dirname(__file__), "..", "..", "data", "bronze", "ibge")
# os nomes dos zips trazem a data de publicacao e mudam: descobrimos pelo padrao
PADROES = {
    "basico": r"Agregados_por_bairros_basico_BR[_0-9]*\.zip",
    "demografia": r"Agregados_por_bairros_demografia_BR[_0-9]*\.zip",
    "cor": r"Agregados_por_bairros_cor_ou_raca_BR[_0-9]*\.zip",
}
# variavel do IBGE -> nome no nosso arquivo (dicionario oficial: dicionario_de_dados_agregados_por_setores_censitarios)
VARIAVEIS = {
    "v0001": "populacao",
    "V01007": "homens", "V01008": "mulheres",
    "V01031": "p_0_4", "V01032": "p_5_9", "V01033": "p_10_14", "V01034": "p_15_19", "V01035": "p_20_24",
    "V01036": "p_25_29", "V01037": "p_30_39", "V01038": "p_40_49", "V01039": "p_50_59", "V01040": "p_60_69",
    "V01041": "p_70_mais",
    "V01317": "branca", "V01318": "preta", "V01319": "amarela", "V01320": "parda", "V01321": "indigena",
}
HEADERS = {"User-Agent": "EquiDados-extrator/2.0 (projeto academico; leitura de dados publicos)"}


def descobrir_arquivos() -> dict[str, str]:
    html = requests.get(BASE, headers=HEADERS, timeout=60).text
    achados = {}
    for tema, padrao in PADROES.items():
        nomes = sorted(set(re.findall(rf'href="({padrao})"', html)))
        if not nomes:
            raise RuntimeError(f"Arquivo do tema {tema!r} nao encontrado em {BASE}")
        achados[tema] = nomes[-1]
    return achados


def baixar_tabela(nome: str) -> list[dict]:
    r = requests.get(BASE + nome, headers=HEADERS, timeout=180)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        membros = zf.namelist()
        if any(m.startswith(("/", "\\")) or ".." in m for m in membros):
            raise RuntimeError(f"Zip com nome de arquivo suspeito: {membros}")
        csv_nome = next((m for m in membros if m.lower().endswith(".csv")), None)
        if csv_nome is None:
            raise RuntimeError(f"Zip sem CSV: {membros}")
        texto = zf.read(csv_nome).decode("latin-1")
    return list(csv.DictReader(io.StringIO(texto), delimiter=";"))


def _numero(v: str | None) -> float | None:
    if v is None or v.strip() in ("", ".", "X", "-"):
        return None
    return float(v.replace(",", "."))


def montar() -> dict:
    arquivos = descobrir_arquivos()
    basico = [r for r in baixar_tabela(arquivos["basico"]) if r.get("CD_MUN") == CODIGO_MUNICIPIO]
    demografia = {r["CD_BAIRRO"]: r for r in baixar_tabela(arquivos["demografia"])}
    cor = {r["CD_BAIRRO"]: r for r in baixar_tabela(arquivos["cor"])}
    bairros = []
    for b in basico:
        cd = b["CD_BAIRRO"]
        fundido = {**b, **demografia.get(cd, {}), **cor.get(cd, {})}
        item = {"cd_bairro": cd, "nm_bairro": b["NM_BAIRRO"], "nm_subdist": b.get("NM_SUBDIST")}
        for var, nome in VARIAVEIS.items():
            valor = _numero(fundido.get(var))
            item[nome] = None if valor is None else int(round(valor))
        bairros.append(item)
    if not bairros:
        raise RuntimeError("Nenhum bairro do Recife encontrado nos arquivos do IBGE.")
    return {"fonte": {"base": BASE, "arquivos": arquivos, "municipio": CODIGO_MUNICIPIO, "censo": 2022,
                      "aproximacao": "18+ nao e exato nas faixas de 5 anos: adultos_18 = 20+ + 40% de 15-19"},
            "bairros": bairros}


def salvar_json(dados, nome_arquivo):
    os.makedirs(PASTA_SAIDA, exist_ok=True)
    caminho = os.path.join(PASTA_SAIDA, nome_arquivo)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
    print(f"Arquivo salvo em: {caminho}")


if __name__ == "__main__":
    print("Buscando o Censo 2022 por bairro (IBGE) para o Recife...")
    dados = montar()
    total = sum(b["populacao"] or 0 for b in dados["bairros"])
    print(f"{len(dados['bairros'])} bairros; populacao somada: {total}")
    data_hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    salvar_json(dados, f"censo_bairros_recife_{data_hoje}.json")
    print("Concluído!")
