#!/usr/bin/env python3
"""PreToolUse (Bash): bloqueia o que é irreversível, publica sem revisão ou expõe segredo.

Analisa comandos, não texto: um heredoc que documenta `git push --force` ou uma
mensagem de commit que cita `DROP TABLE` são dados legítimos. Por isso o
comando é quebrado em tokens (shlex) e cada comando simples é avaliado pelo seu
executável e argumentos. `bash -c "<...>"` é analisado recursivamente.

Configuração em alicerce.toml, seção [guardas]:
  modo_bash = "negar" | "perguntar"
  descartaveis = [...]          pastas que `rm -r` pode apagar
  hosts_producao = [...]        ssh/scp para esses hosts pede confirmação
  [[guardas.comandos]]          regras extras: regex, motivo, decisao
"""
from __future__ import annotations

import re
import shlex
import sys

from _comum import config, decidir_pre, ler_entrada, nucleo, raiz

SEPARADORES = {";", "&&", "||", "|", "&", "\n", "|&"}
PREFIXOS = {"sudo", "nohup", "time", "command", "exec", "nice", "doas"}
LEITORES = {
    "cat", "less", "more", "head", "tail", "grep", "rg", "egrep", "fgrep", "sed", "awk", "cp", "mv",
    "scp", "rsync", "base64", "xxd", "od", "strings", "source", ".", "bat", "nl", "tac", "type",
    "Get-Content", "gc", "python", "python3", "node", "openssl", "curl", "jq", "yq",
}
CLIENTES_SQL = {"psql", "mysql", "mariadb", "sqlite3", "mongosh", "mongo", "cqlsh", "sqlcmd", "clickhouse-client"}
SQL_DESTRUTIVO = re.compile(r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE)\b", re.I)
SEGREDO_CAMINHO = re.compile(
    r"(^|/)(\.env(\.[\w.-]+)?|id_(rsa|ed25519|ecdsa)(?!\.pub$)[^/]*|"
    r"[^/]*\.(pem|key|p12|pfx|jks|keystore)|credentials[^/]*\.json|serviceAccount[^/]*\.json|\.npmrc|\.pypirc|\.netrc)$"
)


MODELO = re.compile(r"\.(example|sample|template|dist|pub)$")


def eh_segredo(caminho: str) -> bool:
    return bool(SEGREDO_CAMINHO.search(caminho)) and not MODELO.search(caminho)


class Decisao(Exception):
    def __init__(self, tipo: str, motivo: str):
        super().__init__(motivo)
        self.tipo, self.motivo = tipo, motivo


def tokenizar(linha: str) -> list[str]:
    lexer = shlex.shlex(linha, posix=True, punctuation_chars=";&|<>")
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:
        return linha.split()


def comandos_simples(tokens: list[str]) -> list[list[str]]:
    atual: list[str] = []
    saida: list[list[str]] = []
    for t in tokens:
        if t in SEPARADORES:
            if atual:
                saida.append(atual)
            atual = []
            saida.append([t])  # mantém o separador para detectar pipe
        else:
            atual.append(t)
    if atual:
        saida.append(atual)
    return saida


def limpar_prefixos(argv: list[str]) -> list[str]:
    i = 0
    while i < len(argv):
        t = argv[i]
        if t in PREFIXOS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            i += 1
        elif t == "env" and i + 1 < len(argv):
            i += 1
        else:
            break
    return argv[i:]


def linhas_de_comando(comando: str) -> list[str]:
    """A 1ª linha sempre conta; corpo de heredoc é dado e fica de fora."""
    linhas = comando.splitlines()
    saida: list[str] = []
    fim_heredoc: str | None = None
    for linha in linhas:
        if fim_heredoc is not None:
            if linha.strip() == fim_heredoc:
                fim_heredoc = None
            continue
        saida.append(linha)
        m = re.search(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)['\"]?", linha)
        if m:
            fim_heredoc = m.group(1)
    return saida


# --------------------------------------------------------------------------- regras


def regra_rm(argv: list[str], cfg: dict) -> None:
    curtas = "".join(a[1:] for a in argv[1:] if a.startswith("-") and not a.startswith("--"))
    if "r" not in curtas.lower() and "--recursive" not in argv:
        return
    descartaveis = set(cfg["guardas"]["descartaveis"])
    for alvo in (a for a in argv[1:] if not a.startswith("-")):
        normal = alvo.rstrip("/") or "/"
        perigoso = normal in {"/", "~", ".", "..", "*", "./*", "$HOME", "${HOME}"} or \
            normal.startswith(("/", "~", "$HOME", "${HOME}"))
        partes = [p for p in normal.split("/") if p not in ("", ".")]
        descartavel = bool(partes) and ".." not in partes and any(p in descartaveis for p in partes)
        if perigoso and not descartavel:
            raise Decisao("negar", f"rm recursivo em '{alvo}' (raiz, home, projeto ou caminho absoluto). "
                                   "Apague só pastas descartáveis, pelo nome.")
        if not descartavel:
            raise Decisao("perguntar", f"rm recursivo em '{alvo}', que não está na lista de descartáveis "
                                       "([guardas].descartaveis). Confirme que pode ser apagado.")


def _alvo_protegido(ref: str, protegidas: list[str], branch: str) -> bool:
    ref = ref.lstrip("+")
    destino = ref.split(":", 1)[1] if ":" in ref else ref
    destino = destino.removeprefix("refs/heads/")
    if destino == "HEAD":
        destino = branch
    return destino in protegidas


def regra_git(argv: list[str], cfg: dict, branch: str) -> None:
    protegidas = cfg["projeto"]["branches_protegidas"]
    i = 1
    while i < len(argv) and argv[i].startswith("-"):
        i += 2 if argv[i] in ("-C", "-c", "--git-dir", "--work-tree") else 1
    if i >= len(argv):
        return
    sub, resto = argv[i], argv[i + 1:]
    if sub == "push":
        if "--no-verify" in resto:
            raise Decisao("negar", "--no-verify pula as verificações. Corrija o que o hook acusou.")
        posicionais = [a for a in resto if not a.startswith("-")]
        refs = posicionais[1:]
        forca = any(a in ("--force", "-f") or (a.startswith("-") and not a.startswith("--") and "f" in a) for a in resto) \
            or any(r.startswith("+") for r in refs)
        if forca:
            raise Decisao("negar", "push forçado reescreve histórico compartilhado. Em branch sua, use "
                                   "--force-with-lease; em branch protegida, nunca.")
        if "--mirror" in resto:
            raise Decisao("negar", "push --mirror sobrescreve todas as refs do remoto.")
        if any(_alvo_protegido(r.lstrip(":"), protegidas, branch) for r in refs):
            raise Decisao("negar", "push direto (ou remoção) em branch protegida. Envie sua branch e abra um "
                                   "pull request.")
        if not refs and branch in protegidas:
            raise Decisao("negar", f"push a partir de '{branch}', que é protegida. Crie uma branch de trabalho "
                                   f"(git switch -c feat/<assunto>).")
    elif sub == "commit":
        if "--no-verify" in resto or "-n" in resto:
            raise Decisao("negar", "--no-verify pula as verificações. Corrija o que o hook acusou.")
        if branch in protegidas:
            raise Decisao("negar", f"commit direto em '{branch}', que é protegida. Crie uma branch: "
                                   "git switch -c feat/<assunto>.")
    elif sub == "reset" and "--hard" in resto:
        raise Decisao("perguntar", "reset --hard descarta trabalho não commitado. Prefira git stash.")
    elif sub == "clean" and any(a.startswith("-") and "f" in a for a in resto) and not any(
            a.startswith("-") and "n" in a for a in resto):
        raise Decisao("perguntar", "git clean -f apaga arquivos não versionados. Rode antes com -n para ver a lista.")
    elif sub in ("checkout", "restore") and any(a in (".", ":/", "*") for a in resto):
        raise Decisao("perguntar", "descarta alterações não commitadas em massa. Prefira git stash.")
    elif sub == "branch" and any(a in ("-D", "--delete", "-d") for a in resto) and any(a in protegidas for a in resto):
        raise Decisao("negar", "apagar branch protegida.")
    elif sub == "branch" and "-D" in resto:
        raise Decisao("perguntar", "branch -D apaga branch com commits não mesclados.")
    elif sub == "stash" and resto[:1] and resto[0] in ("drop", "clear"):
        raise Decisao("perguntar", "stash drop/clear apaga trabalho guardado.")
    elif sub in ("filter-branch", "filter-repo"):
        raise Decisao("negar", "reescrita de histórico é decisão humana.")


def regra_gh(argv: list[str]) -> None:
    texto = " ".join(argv[1:3])
    if texto in ("pr merge", "repo delete", "repo archive", "auth token") or (argv[1:2] == ["secret"]):
        raise Decisao("negar", f"'gh {texto}' é decisão humana (merge, apagar, segredos).")
    if argv[1:2] == ["release"] and len(argv) > 2 and argv[2] in ("create", "delete", "edit"):
        raise Decisao("perguntar", "publicar ou alterar release é decisão humana.")
    if argv[1:2] == ["api"]:
        metodo = ""
        for j, a in enumerate(argv):
            if a in ("-X", "--method") and j + 1 < len(argv):
                metodo = argv[j + 1].upper()
            elif a.startswith("--method="):
                metodo = a.split("=", 1)[1].upper()
        if metodo == "DELETE" or re.search(r"/merge(\b|$)", " ".join(argv)):
            raise Decisao("negar", "gh api com DELETE ou merge é decisão humana.")


def regra_docker(argv: list[str]) -> None:
    texto = " ".join(argv[1:])
    if re.search(r"\b(system|volume|image|builder)\s+prune\b|\bvolume\s+rm\b", texto) or (
            re.search(r"\bcompose\b.*\bdown\b", texto) and re.search(r"(\s-v\b|--volumes)", " " + texto)):
        raise Decisao("perguntar", "apaga volumes ou imagens (dados de banco, caches). Confirme o alvo.")


def regra_segredo(argv: list[str]) -> None:
    exe = argv[0].rsplit("/", 1)[-1]
    if exe in ("printenv",) or (exe == "env" and len(argv) == 1):
        raise Decisao("negar", "despejo de variáveis de ambiente expõe credenciais. Peça o valor específico à pessoa.")
    if exe in LEITORES:
        for a in argv[1:]:
            if eh_segredo(a.split("=", 1)[-1]):
                raise Decisao("negar", f"leitura de arquivo de segredo ('{a}'). Use o .env.example ou peça o valor.")


def avaliar(comando: str, cfg: dict, branch: str, profundidade: int = 0) -> None:
    if profundidade > 3:
        return
    for linha in linhas_de_comando(comando):
        tokens = tokenizar(linha)
        for j, t in enumerate(tokens):
            if t == "<" and j + 1 < len(tokens) and eh_segredo(tokens[j + 1]):
                raise Decisao("negar", f"leitura de arquivo de segredo por redirecionamento ('{tokens[j + 1]}').")
        blocos = comandos_simples(tokens)
        anterior: list[str] = []
        for idx, bloco in enumerate(blocos):
            if len(bloco) == 1 and bloco[0] in SEPARADORES:
                continue
            argv = limpar_prefixos(bloco)
            if not argv:
                continue
            exe = argv[0].rsplit("/", 1)[-1]
            veio_de_pipe = idx > 0 and blocos[idx - 1] == ["|"]
            if veio_de_pipe and exe in ("sh", "bash", "zsh", "dash") and anterior[:1] and \
                    anterior[0].rsplit("/", 1)[-1] in ("curl", "wget"):
                raise Decisao("negar", "baixar e executar script direto no shell. Baixe, leia e só então execute.")
            if exe in ("sh", "bash", "zsh", "dash") and "-c" in argv:
                k = argv.index("-c")
                if k + 1 < len(argv):
                    avaliar(argv[k + 1], cfg, branch, profundidade + 1)
            elif exe == "rm":
                regra_rm(argv, cfg)
            elif exe == "git":
                regra_git(argv, cfg, branch)
            elif exe == "gh":
                regra_gh(argv)
            elif exe in ("docker", "podman"):
                regra_docker(argv)
            elif exe in CLIENTES_SQL and SQL_DESTRUTIVO.search(" ".join(argv[1:])):
                raise Decisao("perguntar", "SQL destrutivo (DROP/TRUNCATE). Confirme o banco alvo; em DEV prefira o "
                                           "script de reset do projeto.")
            elif exe in ("ssh", "scp") and any(h in " ".join(argv) for h in cfg["guardas"]["hosts_producao"]):
                raise Decisao("perguntar", "comando em host de produção. Produção só com pedido explícito.")
            regra_segredo(argv)
            anterior = argv
    for extra in cfg["guardas"].get("comandos", []):
        try:
            if re.search(extra.get("regex", "(?!)"), "\n".join(linhas_de_comando(comando))):
                raise Decisao(extra.get("decisao", "perguntar"), extra.get("motivo", "regra do projeto"))
        except re.error:
            continue


def main() -> None:
    dados = ler_entrada()
    comando = (dados.get("tool_input") or {}).get("command") or ""
    if not comando.strip():
        sys.exit(0)
    cfg = config(dados)
    branch = nucleo.branch_atual(raiz(dados))
    try:
        avaliar(comando, cfg, branch)
    except Decisao as d:
        tipo = d.tipo
        if tipo == "negar" and cfg["guardas"].get("modo_bash") == "perguntar":
            tipo = "perguntar"
        decidir_pre("deny" if tipo == "negar" else "ask", d.motivo)
    sys.exit(0)


if __name__ == "__main__":
    main()
