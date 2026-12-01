"""Checagem antes de subir o repositorio para o GitHub. Somente leitura (nao altera nada).

Uso (raiz do projeto):
    python scripts/checar_antes_do_push.py            # checagens rapidas
    python scripts/checar_antes_do_push.py --testes   # inclui a suite de testes (cerca de 4 minutos)

Sai com codigo 1 se houver alguma FALHA. AVISO pede uma decisao sua; OK esta tudo certo.
"""
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
resultados: list[tuple[str, str, str]] = []


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout


def registrar(nivel: str, titulo: str, detalhe: str = "") -> None:
    resultados.append((nivel, titulo, detalhe))


def arvore_limpa() -> None:
    sujo = git("status", "--porcelain").strip()
    registrar("OK" if not sujo else "FALHA", "Nada pendente de commit",
              "" if not sujo else "Ha alteracoes nao commitadas:\n    " + sujo.replace("\n", "\n    "))


def segredos_protegidos() -> None:
    rastreados = set(git("ls-files").splitlines())
    ruins = [f for f in rastreados if re.search(r"(^|/)\.env($|\.(?!example))|secrets\.toml$", f)]
    registrar("OK" if not ruins else "FALHA", ".env e secrets.toml fora do git", "" if not ruins else f"Rastreados: {ruins}")
    nao_ignorados = [f for f in (".env", ".env.local", ".streamlit/secrets.toml")
                     if subprocess.run(["git", "check-ignore", "-q", f], cwd=RAIZ).returncode != 0]
    registrar("OK" if not nao_ignorados else "FALHA", ".gitignore protege os arquivos de segredo",
              "" if not nao_ignorados else f"Nao ignorados: {nao_ignorados}")


PADROES_SEGREDO = [r"npg_[A-Za-z0-9]{8,}", r"postgresql://[a-z_0-9]+:[^@\s]{6,}@", r"client_secret\s*=\s*\"[^x\"][^\"]{6,}\"",
                   r"cookie_secret\s*=\s*\"(?!GERE)[^\"]{8,}\""]


def segredos_no_historico() -> None:
    historico = git("log", "--all", "-p")
    achados = [p for p in PADROES_SEGREDO if re.search(p, historico)]
    registrar("OK" if not achados else "FALHA", "Nenhuma senha ou string de conexao no historico inteiro",
              "" if not achados else f"Padroes encontrados: {achados}")


def dados_pessoais_no_historico() -> None:
    commits = []
    for campo in ("cpfDiretorCln", "noEmail", "nuTelefone"):
        # preenchido = o campo seguido de aspas e um caractere que nao seja o fechamento (valor nao vazio)
        saida = git("log", "--all", "--format=%h %s", "-G", rf'"{campo}": "[^"]', "--", "data")      # so dados, nao codigo/testes
        commits += [l for l in saida.splitlines() if l]
    commits = sorted(set(commits))
    registrar("OK" if not commits else "FALHA", "Nenhum CPF, e-mail ou telefone (dado pessoal) no historico",
              "" if not commits else "Commits com dado pessoal (reescreva o historico antes do push, veja docs/projeto/VALIDACAO_LOCAL.md):\n    "
              + "\n    ".join(commits))


def arquivos_grandes() -> None:
    grandes = []
    for f in git("ls-files").splitlines():
        p = RAIZ / f
        if p.exists() and p.stat().st_size > 5_000_000:
            grandes.append(f"{f} ({p.stat().st_size / 1e6:.1f} MB)")
    registrar("OK" if not grandes else "AVISO", "Nenhum arquivo rastreado acima de 5 MB", "" if not grandes else "\n    ".join(grandes))


def emails_dos_commits() -> None:
    emails = sorted(e for e in set(git("log", "--format=%ae").split()) if not e.endswith("[bot]@users.noreply.github.com"))   # commits automaticos do workflow
    registrar("OK" if len(emails) <= 1 else "AVISO", "Um unico e-mail de autor nos commits",
              f"E-mails que ficarao PUBLICOS no GitHub: {', '.join(emails)}" if emails else "")


def remote_configurado() -> None:
    r = git("remote", "-v").strip()
    registrar("OK", "Remote do GitHub", "ainda sem remote (esperado antes do primeiro push)" if not r else r.replace("\n", " | "))


def repositorio_do_github(url: str) -> tuple[str, str] | None:
    """(dono, repositorio) de uma URL https ou ssh do GitHub; None se nao for do GitHub."""
    m = re.match(r"^(?:https://github\.com/|git@github\.com:)([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url.strip())
    return (m.group(1), m.group(2)) if m else None


def repositorio_privado() -> None:
    """Consulta a API do GitHub SEM login: se responder 200, o repositorio e PUBLICO (qualquer um le o codigo e os commits).
    Roda antes do push: o repositorio ja existe vazio no GitHub, entao a visibilidade ja pode ser conferida."""
    alvo = repositorio_do_github(git("remote", "get-url", "origin"))
    if alvo is None:
        registrar("OK", "Repositorio do GitHub e privado", "sem remote do GitHub configurado; confira a visibilidade ao criar o repositorio")
        return
    dono, repo = alvo
    try:
        codigo = urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{dono}/{repo}",
                                        headers={"User-Agent": "checar-antes-do-push"}), timeout=20).status
    except urllib.error.HTTPError as ex:
        codigo = ex.code
    except Exception as ex:
        registrar("AVISO", "Repositorio do GitHub e privado", f"nao foi possivel consultar o GitHub ({type(ex).__name__})")
        return
    if codigo == 200:
        registrar("FALHA", "Repositorio do GitHub e privado",
                  f"{dono}/{repo} e PUBLICO (acessivel sem login). Torne-o privado: Settings > Danger Zone > Change repository visibility.")
    elif codigo == 404:
        registrar("OK", "Repositorio do GitHub e privado", f"{dono}/{repo} nao e acessivel sem login")
    else:
        registrar("AVISO", "Repositorio do GitHub e privado", f"resposta inesperada do GitHub (HTTP {codigo}); confira a visibilidade a mao")


def banco_e_migracoes() -> None:
    try:
        sys.path.insert(0, str(RAIZ))
        from sqlalchemy import text
        from src.core.datasource import obter_engine
        arquivos = sorted(p.name for p in (RAIZ / "src" / "db" / "migracoes").glob("*.sql"))
        with obter_engine("api").connect() as con:          # conta dona: so ela le app.schema_migracoes
            aplicadas = {r[0] for r in con.execute(text("SELECT DISTINCT versao FROM app.schema_migracoes"))}
        pendentes = [a for a in arquivos if a.split(".")[0] not in aplicadas]
        registrar("OK" if not pendentes else "FALHA", "Banco da v2 acessivel e com todas as migracoes aplicadas",
                  f"{len(arquivos)} migracoes" if not pendentes else f"Pendentes: {pendentes} (rode python -m src.db.migrar)")
    except Exception as ex:
        registrar("AVISO", "Banco da v2 acessivel", f"nao foi possivel conferir ({type(ex).__name__}); configure o .env da v2")


def testes() -> None:
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:warnings"], cwd=RAIZ, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    ultima = (r.stdout.strip().splitlines() or ["sem saida"])[-1]
    registrar("OK" if r.returncode == 0 else "FALHA", "Suite de testes", ultima)


if __name__ == "__main__":
    for checagem in (arvore_limpa, segredos_protegidos, segredos_no_historico, dados_pessoais_no_historico, arquivos_grandes,
                     emails_dos_commits, remote_configurado, repositorio_privado, banco_e_migracoes):
        checagem()
    if "--testes" in sys.argv:
        testes()
    largura = max(len(t) for _, t, _ in resultados)
    for nivel, titulo, detalhe in resultados:
        print(f"[{nivel:5}] {titulo:{largura}}" + (f"  {detalhe}" if detalhe and "\n" not in detalhe else ""))
        if detalhe and "\n" in detalhe:
            print(f"        {detalhe}")
    falhas = sum(1 for n, _, _ in resultados if n == "FALHA")
    avisos = sum(1 for n, _, _ in resultados if n == "AVISO")
    print(f"\n{len(resultados)} checagens: {falhas} falha(s), {avisos} aviso(s).",
          "Pode subir." if not falhas and not avisos else ("Corrija as FALHAS antes do push." if falhas else "Revise os AVISOS."))
    sys.exit(1 if falhas else 0)
