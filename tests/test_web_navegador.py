"""Site do cliente (web/) aberto num navegador de verdade, com a API simulada.

Confere o que so aparece desenhado: as tabelas cabem na tela sem rolagem lateral, o menu marca a secao que esta
na tela e as barras usam as mesmas faixas do painel. Precisa do Playwright com um navegador instalado, que nao esta
no CI; sem ele, os testes sao pulados (rode localmente ao mexer em web/).
"""
import functools
import http.server
import json
import re
import threading
from pathlib import Path
from urllib.parse import urlparse

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

WEB = Path(__file__).resolve().parents[1] / "web"
UNIDADE_LONGA = "US 288 USF MAIS JOSE BONIFACIO DOS SANTOS MORRO DA CONCEICAO"  # maior nome de unidade do CNES (60)
EQUIPE_LONGA = "ESF EACS EQ 2 - PSIR DOIS RIOS"                                 # maior nome de equipe (30)
ROXO = "rgb(74, 29, 143)"
MENU = {"resumo": "Visão geral", "distritos": "Distritos", "equipes": "Equipes", "risco": "Risco de baixo preenchimento"}


def _respostas(com_risco: bool) -> dict:
    pcts = [47.2, 72.0, 85.4, 60.6, 97.1, 79.9, 50.0, 80.0]
    distritos = [{"distrito": f"{i + 1:02d}", "atendimentos": 6000 + i, "completude_raca_cor_pct": p,
                  "completude_deficiencia_pct": p} for i, p in enumerate(pcts)]
    equipes = [{"codigo_equipe": f"{i:07d}", "nome_equipe": EQUIPE_LONGA, "unidade": UNIDADE_LONGA,
                "distrito": f"{i % 8 + 1:02d}", "atendimentos": 140 + i, "completude_raca_cor_pct": pcts[i % 8],
                "completude_deficiencia_pct": None if i == 3 else pcts[(i + 3) % 8]} for i in range(60)]
    respostas = {
        "/v1/resumo": {"fonte": "mock", "rotulo": "Dados estatísticos", "sintetico": True, "atendimentos": 54406,
                       "completude_raca_cor_pct": 81.2, "completude_deficiencia_pct": 77.0},
        "/v1/territorio": {"equipes": 415, "unidades": 150},
        "/v1/distritos": {"distritos": distritos},
        "/v1/equipes": {"equipes": equipes},
    }
    if com_risco:
        respostas["/v1/risco"] = {"equipes": [{"posicao": i + 1, "codigo_equipe": f"{i:07d}", "nome_equipe": EQUIPE_LONGA,
                                               "unidade": UNIDADE_LONGA, "distrito": "08", "probabilidade": 1 - i * 0.03}
                                              for i in range(20)]}
    return respostas


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def servidor():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Silencioso, directory=str(WEB)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as p:
        for opcoes in ({}, {"channel": "chrome"}):
            try:
                b = p.chromium.launch(**opcoes)
                break
            except Exception:
                continue
        else:
            pytest.skip("Playwright sem navegador instalado")
        yield b
        b.close()


@pytest.fixture
def abrir(navegador, servidor):
    paginas = []

    def _abrir(largura: int, altura: int = 800, com_risco: bool = True):
        respostas = _respostas(com_risco)
        pg = navegador.new_page(viewport={"width": largura, "height": altura})
        paginas.append(pg)
        pg.route("**/config.js", lambda r: r.fulfill(
            content_type="application/javascript",
            body=f'window.EQUIDADOS_CONFIG = {{apiUrl: "{servidor}/api-simulada", apiKey: "eqd_teste"}};'))

        def api(rota):
            caminho = urlparse(rota.request.url).path.removeprefix("/api-simulada")
            if caminho in respostas:
                rota.fulfill(content_type="application/json", body=json.dumps(respostas[caminho]))
            else:
                rota.fulfill(status=404, body="{}")

        pg.route("**/api-simulada/**", api)
        pg.goto(servidor + "/index.html")
        pg.wait_for_function("document.getElementById('estado').hidden", timeout=10000)
        return pg

    yield _abrir
    for pg in paginas:
        pg.close()


def _ativos(pg) -> list[str]:
    return pg.evaluate("[...document.querySelectorAll('.lateral nav a.ativo')].map(a => a.textContent)")


def _rolar_ate(pg, secao: str | None):
    if secao is None:
        pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    else:
        pg.evaluate(f"document.getElementById('{secao}').scrollIntoView()")
    pg.wait_for_timeout(150)


@pytest.mark.parametrize("largura", [1280, 1366, 1543, 1920])
def test_tabelas_cabem_na_tela_sem_rolagem_lateral(abrir, largura):
    pg = abrir(largura)
    medidas = pg.evaluate("""[...document.querySelectorAll('section:not([hidden]) .painel')]
        .map(p => [p.closest('section').id, p.scrollWidth, p.clientWidth])""")
    assert len(medidas) == 3
    for secao, conteudo, visivel in medidas:
        assert conteudo <= visivel, f"tabela de {secao} precisa de {conteudo}px e tem {visivel}px"
    assert pg.evaluate("document.documentElement.scrollWidth") <= largura


def test_no_celular_a_pagina_nao_rola_para_o_lado(abrir):
    """Em 390px as 6 colunas nao cabem: a tabela rola dentro do quadro dela, a pagina nao."""
    pg = abrir(390, 844)
    assert pg.evaluate("document.documentElement.scrollWidth") <= 390


def test_menu_marca_a_secao_que_esta_na_tela(abrir):
    pg = abrir(1366, 768)
    assert _ativos(pg) == [MENU["resumo"]]
    for secao in ("distritos", "equipes"):
        _rolar_ate(pg, secao)
        assert _ativos(pg) == [MENU[secao]], f"rolando ate {secao}"
    _rolar_ate(pg, None)  # fim da pagina: a ultima secao nem sempre chega ao topo
    assert _ativos(pg) == [MENU["risco"]]
    _rolar_ate(pg, "resumo")
    assert _ativos(pg) == [MENU["resumo"]]


def test_clicar_no_menu_marca_o_item_e_avisa_o_leitor_de_tela(abrir):
    pg = abrir(1366, 768)
    pg.click(".lateral nav a[href='#equipes']")
    pg.wait_for_timeout(150)
    assert _ativos(pg) == [MENU["equipes"]]
    correntes = pg.evaluate("[...document.querySelectorAll('.lateral nav a[aria-current]')].map(a => a.textContent)")
    assert correntes == [MENU["equipes"]]


def test_item_marcado_tem_barra_roxa_a_direita_e_o_mouse_nao_imita_a_selecao(abrir):
    pg = abrir(1366, 768)
    sombra = pg.evaluate("getComputedStyle(document.querySelector('.lateral nav a.ativo')).boxShadow")
    m = re.match(r"rgb\(74, 29, 143\) (-?\d+(?:\.\d+)?)px 0px", sombra)
    assert m and float(m.group(1)) < 0 and "inset" in sombra, sombra  # deslocamento negativo = lado direito
    pg.hover(".lateral nav a[href='#distritos']")
    pg.wait_for_timeout(200)  # espera a transicao do fundo
    estilo = pg.evaluate("""(() => { const a = document.querySelector(".lateral nav a[href='#distritos']"),
        b = document.querySelector('.lateral nav a.ativo');
        return [getComputedStyle(a).boxShadow, getComputedStyle(a).backgroundColor, getComputedStyle(b).backgroundColor]; })()""")
    assert estilo[0] == "none"
    assert estilo[1] != estilo[2]


def test_no_celular_a_marca_fica_embaixo_do_item(abrir):
    pg = abrir(390, 844)
    sombra = pg.evaluate("getComputedStyle(document.querySelector('.lateral nav a.ativo')).boxShadow")
    assert re.match(r"rgb\(74, 29, 143\) 0px (-\d+(?:\.\d+)?)px", sombra) and "inset" in sombra, sombra


def test_sem_modelo_o_item_risco_some_do_menu(abrir):
    pg = abrir(1366, 768, com_risco=False)
    assert pg.is_hidden("#risco")
    assert pg.is_hidden(".lateral nav a[href='#risco']")
    _rolar_ate(pg, None)
    assert _ativos(pg) == [MENU["equipes"]]


def test_cores_das_barras_seguem_as_faixas_do_painel(abrir):
    """Mesmas faixas do painel: Baixa < 50%, Moderada de 50% a < 80%, Alta >= 80%."""
    pg = abrir(1366, 768)
    classes = pg.evaluate("[...document.querySelectorAll('#corpo-distritos tr')].map(tr => tr.querySelector('.preenchido').className)")
    esperado = {47.2: "baixo", 72.0: "medio", 85.4: "", 60.6: "medio", 97.1: "", 79.9: "medio", 50.0: "medio", 80.0: ""}
    assert [c.replace("preenchido", "").strip() for c in classes] == list(esperado.values())


def test_barra_de_probabilidade_do_risco_nao_usa_as_cores_de_preenchimento(abrir):
    """Probabilidade alta de baixo preenchimento nao e 'boa': a barra do Risco tem cor neutra, sem verde/amarelo/vermelho."""
    pg = abrir(1366, 768)
    classes = pg.evaluate("[...document.querySelectorAll('#corpo-risco .preenchido')].map(b => b.className)")
    assert len(classes) == 20 and all(c == "preenchido neutro" for c in classes)
    cor = pg.evaluate("getComputedStyle(document.querySelector('#corpo-risco .preenchido')).backgroundColor")
    assert cor == ROXO
