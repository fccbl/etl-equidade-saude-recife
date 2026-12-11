// Tela do cliente: so le da API /v1 e desenha. Nenhum calculo de negocio aqui (a API ja entrega agregados e suprime n pequeno).
// Todo texto vindo da API entra por textContent, entao nao ha injecao de HTML.
(function () {
  "use strict";
  var cfg = window.EQUIDADOS_CONFIG || {};
  var $ = function (id) { return document.getElementById(id); };

  function aviso(texto, erro) {
    var el = $("estado");
    el.textContent = texto || "";
    el.hidden = !texto;
    el.className = "estado" + (erro ? " erro" : "");
  }

  async function api(caminho, params) {
    var url = new URL(cfg.apiUrl.replace(/\/$/, "") + caminho);
    Object.keys(params || {}).forEach(function (k) { if (params[k]) url.searchParams.set(k, params[k]); });
    var r = await fetch(url, { headers: { "X-API-Key": cfg.apiKey } });
    if (r.status === 404) return null;
    if (!r.ok) throw new Error("API respondeu " + r.status);
    return r.json();
  }

  var inteiro = new Intl.NumberFormat("pt-BR");
  function pct(v) { return v == null ? null : v.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + "%"; }

  function td(texto, classe) {
    var c = document.createElement("td");
    c.textContent = texto;
    if (classe) c.className = classe;
    return c;
  }

  // Cores com as faixas do painel (src/app/mapas.py): Baixa < 50%, Moderada de 50% a < 80%, Alta >= 80%.
  // "neutra" e para a probabilidade do Risco: ali valor alto nao e bom, entao a barra nao usa verde/amarelo/vermelho.
  function celulaBarra(valor, neutra) {
    var c = document.createElement("td");
    if (valor == null) {
      c.textContent = "oculto (n pequeno)";
      c.className = "oculto";
      return c;
    }
    var wrap = document.createElement("div"); wrap.className = "barra";
    var trilho = document.createElement("div"); trilho.className = "trilho";
    var barra = document.createElement("div");
    barra.className = "preenchido" + (neutra ? " neutro" : valor < 50 ? " baixo" : valor < 80 ? " medio" : "");
    barra.style.width = Math.max(0, Math.min(100, valor)) + "%";
    trilho.appendChild(barra);
    var rotulo = document.createElement("span"); rotulo.className = "valor"; rotulo.textContent = pct(valor);
    wrap.appendChild(trilho); wrap.appendChild(rotulo);
    c.appendChild(wrap);
    return c;
  }

  function preencher(corpo, linhas, montar, vazio) {
    corpo.replaceChildren();
    if (!linhas.length) {
      var tr = document.createElement("tr"), c = td(vazio, "oculto"); c.colSpan = 6; tr.appendChild(c); corpo.appendChild(tr);
      return;
    }
    linhas.forEach(function (l) { var tr = document.createElement("tr"); montar(tr, l); corpo.appendChild(tr); });
  }

  // Menu lateral: marca o item da secao que esta na tela, ao rolar e ao clicar. A secao atual e a ultima cujo titulo ja
  // chegou ao alto da tela (ALTO_DA_TELA px). Um terco da janela nao serve: a Visao geral e curta e, com ela no topo,
  // o titulo de Distritos ja aparece nesse terco. No fim da pagina vale a ultima, que pode nao chegar ao topo.
  var ALTO_DA_TELA = 120;
  function marcarMenu(escolhido) {
    var links = [].slice.call(document.querySelectorAll(".lateral nav a")).filter(function (a) { return !a.hidden; });
    var atual = escolhido || links[0];
    if (!escolhido) {
      var raiz = document.documentElement;
      var fim = window.scrollY > 0 && window.innerHeight + window.scrollY >= raiz.scrollHeight - 2;
      links.forEach(function (a) {
        var secao = document.querySelector(a.getAttribute("href"));
        if (secao && !secao.hidden && (fim || secao.getBoundingClientRect().top <= ALTO_DA_TELA)) atual = a;
      });
    }
    links.forEach(function (a) {
      a.classList.toggle("ativo", a === atual);
      if (a === atual) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
  }

  function acompanharMenu() {
    var pendente = false;
    function aoRolar() {
      if (pendente) return;
      pendente = true;
      requestAnimationFrame(function () { pendente = false; marcarMenu(); });
    }
    window.addEventListener("scroll", aoRolar, { passive: true });
    window.addEventListener("resize", aoRolar);
    document.querySelectorAll(".lateral nav a").forEach(function (a) {
      a.addEventListener("click", function () { marcarMenu(a); });
    });
  }

  function selo(info) {
    var s = $("selo-fonte");
    s.hidden = false;
    s.textContent = info.sintetico ? "Dados sintéticos (demonstração)" : (info.rotulo || "Dados reais");
    s.className = "selo" + (info.sintetico ? " sintetico" : "");
  }

  async function equipes(distrito) {
    var d = await api("/v1/equipes", { distrito: distrito });
    preencher($("corpo-equipes"), d.equipes, function (tr, e) {
      tr.appendChild(td(e.nome_equipe || e.codigo_equipe));
      tr.appendChild(td(e.unidade || "—"));
      tr.appendChild(td(e.distrito));
      tr.appendChild(td(inteiro.format(e.atendimentos), "num"));
      tr.appendChild(celulaBarra(e.completude_raca_cor_pct));
      tr.appendChild(celulaBarra(e.completude_deficiencia_pct));
    }, "Nenhuma equipe encontrada.");
  }

  async function iniciar() {
    if (!cfg.apiUrl || !cfg.apiKey) { aviso("Configuração da API ausente (config.js).", true); return; }
    aviso("Carregando… (na primeira visita o servidor gratuito pode levar cerca de 1 minuto para acordar)");
    try {
      var resumo = await api("/v1/resumo");
      selo(resumo);
      $("k-atendimentos").textContent = inteiro.format(resumo.atendimentos);
      $("k-raca").textContent = pct(resumo.completude_raca_cor_pct) || "—";
      $("k-def").textContent = pct(resumo.completude_deficiencia_pct) || "—";

      var terr = await api("/v1/territorio");
      $("k-territorio").textContent = inteiro.format(terr.equipes) + " · " + inteiro.format(terr.unidades);

      var dist = await api("/v1/distritos");
      var filtro = $("filtro-distrito");
      preencher($("corpo-distritos"), dist.distritos, function (tr, d) {
        tr.appendChild(td("Distrito " + d.distrito));
        tr.appendChild(td(inteiro.format(d.atendimentos), "num"));
        tr.appendChild(celulaBarra(d.completude_raca_cor_pct));
        tr.appendChild(celulaBarra(d.completude_deficiencia_pct));
        var o = document.createElement("option"); o.value = d.distrito; o.textContent = "Distrito " + d.distrito; filtro.appendChild(o);
      }, "Sem dados por distrito.");
      filtro.addEventListener("change", function () {
        equipes(filtro.value).catch(function (e) { aviso("Não foi possível carregar as equipes: " + e.message, true); });
      });
      await equipes("");

      var risco = await api("/v1/risco");
      if (risco && risco.equipes.length) {
        $("risco").hidden = false;
        $("menu-risco").hidden = false;  // sem modelo para a fonte, a secao e o item do menu ficam escondidos
        preencher($("corpo-risco"), risco.equipes.slice(0, 20), function (tr, e) {
          tr.appendChild(td(String(e.posicao), "num"));
          tr.appendChild(td(e.nome_equipe || e.codigo_equipe));
          tr.appendChild(td(e.unidade || "—"));
          tr.appendChild(td(e.distrito || "—"));
          tr.appendChild(celulaBarra(e.probabilidade == null ? null : e.probabilidade * 100, true));
        }, "");
      }
      aviso("");
      marcarMenu();
    } catch (e) {
      aviso("Não foi possível carregar os dados agora (" + e.message + "). Tente novamente em instantes.", true);
    }
  }

  acompanharMenu();
  iniciar();
})();
