#!/usr/bin/env python3
"""PreToolUse (Bash): bloqueia o que é irreversível, publica sem revisão ou expõe segredo.

Analisa comandos, não texto: um heredoc que documenta `git push --force` ou uma
mensagem de commit que cita `DROP TABLE` são dados legítimos. O comando é
quebrado em tokens (shlex) e cada comando simples é avaliado pelo executável e
pelos argumentos, depois de tirar prefixos e invólucros (sudo, env, timeout,
xargs, nice...). São analisados recursivamente: `bash -c`, `sh -lc`, `eval`,
`$(...)`, crases, subshells, o comando remoto do `ssh` e o corpo de heredoc que
alimenta um shell. Linhas continuadas com barra invertida são juntadas antes.

É rede de proteção contra erro, não fronteira contra quem age de propósito.

Configuração em alicerce.toml, seção [guardas]:
  modo_bash = "negar" | "perguntar"
  descartaveis = [...]          pastas que `rm -r` pode apagar
  hosts_producao = [...]        ssh/scp para esses hosts pede confirmação
  [[guardas.comandos]]          regras extras: regex, motivo, decisao
"""
from __future__ import annotations

import fnmatch
import re
import shlex
import sys
from pathlib import Path

from _comum import alvo_protegido, config, decidir_pre, eh_segredo, ler_entrada, nucleo, raiz

LIMITE_COMANDO = 100_000
SEPARADORES = {";", "&&", "||", "|", "&", "|&", "(", ")", ";;", ";&"}
PALAVRAS_DE_CONTROLE = {"!", "{", "}", "if", "then", "else", "elif", "fi", "do", "done", "while", "until",
                        "time", "function"}
# Invólucros que executam o comando seguinte, e as opções deles que consomem um argumento.
INVOLUCROS: dict[str, set[str]] = {
    "sudo": {"-u", "-g", "-h", "-p", "-C", "-D", "-r", "-t", "-U", "-T", "--user", "--group"},
    "doas": {"-u", "-C"},
    "env": {"-u", "-C", "-S", "--unset", "--chdir", "--split-string"},
    "timeout": {"-s", "-k", "--signal", "--kill-after"},
    "nice": {"-n", "--adjustment"},
    "ionice": {"-c", "-n", "-p", "-t"},
    "xargs": {"-I", "-n", "-P", "-L", "-d", "-E", "-s", "-a", "--arg-file", "--delimiter", "--max-args",
              "--max-procs", "--replace", "--max-lines"},
    "watch": {"-n", "--interval"},
    "stdbuf": {"-i", "-o", "-e"},
    "nohup": set(), "command": set(), "exec": {"-a"}, "setsid": set(), "builtin": set(),
    "chrt": set(), "taskset": set(), "unbuffer": set(), "caffeinate": set(),
}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
CLIENTES_SQL = {"psql", "mysql", "mariadb", "sqlite3", "mongosh", "mongo", "cqlsh", "sqlcmd", "clickhouse-client"}
SQL_DESTRUTIVO = re.compile(r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE)\b", re.I)
SO_NOME = {"ls", "stat", "test", "[", "[[", "file", "dirname", "basename", "realpath", "echo", "printf"}
ESCRITORES = {"tee", "truncate", "touch", "cp", "mv", "install", "ln", "rm", "shred", "dd", "sed", "perl", "chmod"}
CANDIDATOS_SEGREDO = [".env", ".env.local", ".env.production", "id_rsa", "id_ed25519", "credentials.json",
                      "chave.pem", "chave.key", ".npmrc", ".netrc", ".git-credentials"]
OP_REDIRECIONAMENTO = re.compile(r"^(?:&?>>?|>\||>&|<|<<<|<<|<&|&>>?)$")
SSH_COM_ARG = set("bcDEeFIiJLlmOoPpQRSWw")
VAR_PULA_HOOK = re.compile(r"^(HUSKY=0|SKIP=|PRE_COMMIT_ALLOW_NO_CONFIG=|LEFTHOOK=0)")


class Decisao(Exception):
    def __init__(self, tipo: str, motivo: str):
        super().__init__(motivo)
        self.tipo, self.motivo = tipo, motivo


class Contexto:
    def __init__(self, cfg: dict, base: Path, branch: str):
        self.cfg, self.base, self.branch = cfg, base, branch
        self.padroes = nucleo.padroes_segredo(cfg)


# --------------------------------------------------------------------------- análise sintática


def tokenizar(linha: str) -> list[str]:
    lexer = shlex.shlex(linha, posix=True, punctuation_chars=";&|<>()")
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:
        return linha.split()


def substituicoes(comando: str) -> list[str]:
    """Conteúdo de $(...) e de crases fora de aspas simples."""
    saida, i, simples, duplas = [], 0, False, False
    while i < len(comando):
        c = comando[i]
        if c == "\\" and not simples:
            i += 2
            continue
        if c == "'" and not duplas:
            simples = not simples
        elif c == '"' and not simples:
            duplas = not duplas
        elif not simples and comando.startswith("$(", i) and not comando.startswith("$((", i):
            nivel, j = 1, i + 2
            while j < len(comando) and nivel:
                nivel += {"(": 1, ")": -1}.get(comando[j], 0)
                j += 1
            saida.append(comando[i + 2:j - 1])
            i = j
            continue
        elif c == "`" and not simples:
            fim = comando.find("`", i + 1)
            if fim == -1:
                break
            saida.append(comando[i + 1:fim])
            i = fim + 1
            continue
        i += 1
    return saida


def comandos_simples(tokens: list[str]) -> list[list[str]]:
    atual: list[str] = []
    saida: list[list[str]] = []
    for t in tokens:
        if t in SEPARADORES:
            if atual:
                saida.append(atual)
            atual = []
            saida.append([t])
        else:
            atual.append(t)
    if atual:
        saida.append(atual)
    return saida


def separar_redirecionamentos(argv: list[str]) -> tuple[list[str], list[tuple[str, str]]]:
    args, redir = [], []
    i = 0
    while i < len(argv):
        t = argv[i]
        if OP_REDIRECIONAMENTO.match(t):
            if args and args[-1].isdigit():
                args.pop()  # descritor (2>, 1>>)
            alvo = argv[i + 1] if i + 1 < len(argv) else ""
            redir.append((t, alvo))
            i += 2
            continue
        args.append(t)
        i += 1
    return args, redir


def limpar_prefixos(argv: list[str]) -> tuple[list[str], list[str], list[str]]:
    """(argv sem prefixos, invólucros vistos, atribuições VAR=valor vistas)."""
    involucros: list[str] = []
    variaveis: list[str] = []
    i = 0
    while i < len(argv):
        t = argv[i]
        nome = t.rsplit("/", 1)[-1]
        if t in PALAVRAS_DE_CONTROLE:
            i += 1
        elif re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            variaveis.append(t)
            i += 1
        elif nome in INVOLUCROS:
            involucros.append(nome)
            i += 1
            com_arg = INVOLUCROS[nome]
            while i < len(argv) and argv[i].startswith("-"):
                opcao = argv[i]
                i += 1
                if opcao == "--":
                    break
                if opcao in com_arg and "=" not in opcao:
                    i += 1
            if nome == "env":
                while i < len(argv) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", argv[i]):
                    variaveis.append(argv[i])
                    i += 1
            elif nome == "timeout" and i < len(argv):
                i += 1  # duração
            elif nome in ("chrt", "taskset") and i < len(argv):
                i += 1  # prioridade / máscara
        else:
            break
    resto = argv[i:]
    if not resto and involucros[-1:] == ["env"]:
        return ["env"], involucros, variaveis
    return resto, involucros, variaveis


def logicas(comando: str) -> list[str]:
    """Linhas lógicas: continuações com barra invertida juntadas."""
    return re.sub(r"\\\r?\n", " ", comando).split("\n")


# --------------------------------------------------------------------------- regras


def regra_rm(argv: list[str], cfg: dict, via_xargs: bool = False) -> None:
    curtas = "".join(a[1:] for a in argv[1:] if a.startswith("-") and not a.startswith("--"))
    if "r" not in curtas.lower() and "--recursive" not in argv:
        return
    alvos = [a for a in argv[1:] if not a.startswith("-")]
    if not alvos and via_xargs:
        raise Decisao("perguntar", "rm recursivo com alvos vindos do xargs: confira a lista antes de apagar.")
    descartaveis = set(cfg["guardas"]["descartaveis"])
    for alvo in alvos:
        normal = alvo.rstrip("/") or "/"
        absoluto = normal.startswith(("/", "~", "$HOME", "${HOME}"))
        perigoso = normal in {"/", "~", ".", "..", "*", "./*", "$HOME", "${HOME}"} or absoluto
        partes = [p for p in normal.split("/") if p not in ("", ".")]
        descartavel = bool(partes) and not absoluto and ".." not in partes and partes[-1] in descartaveis
        if perigoso and not descartavel:
            raise Decisao("negar", f"rm recursivo em '{alvo}' (raiz, home, projeto ou caminho absoluto). "
                                   "Apague só pastas descartáveis, pelo nome.")
        if not descartavel:
            raise Decisao("perguntar", f"rm recursivo em '{alvo}', que não está na lista de descartáveis "
                                       "([guardas].descartaveis). Confirme que pode ser apagado.")


def regra_find(argv: list[str], cfg: dict) -> None:
    apaga = "-delete" in argv or any(
        a in ("-exec", "-execdir", "-ok", "-okdir") and k + 1 < len(argv) and argv[k + 1].rsplit("/", 1)[-1] in
        ("rm", "shred", "unlink") for k, a in enumerate(argv))
    if not apaga:
        return
    caminhos = []
    for a in argv[1:]:
        if a.startswith(("-", "(", "!")):
            break
        caminhos.append(a)
    try:
        regra_rm(["rm", "-r", *(caminhos or ["."])], cfg)
    except Decisao as d:
        raise Decisao("perguntar", f"find apagando em {', '.join(caminhos or ['.'])}: confira o filtro antes "
                                   f"({d.motivo})") from None


def _alvo_protegido(ref: str, protegidas: list[str], branch: str) -> bool:
    ref = ref.lstrip("+")
    destino = ref.split(":", 1)[1] if ":" in ref else ref
    destino = destino.removeprefix("refs/heads/")
    if destino in ("HEAD", "@"):
        destino = branch
    return destino in protegidas or ("*" in destino and any(fnmatch.fnmatch(p, destino) for p in protegidas))


def regra_git(argv: list[str], ctx: Contexto, variaveis: list[str]) -> None:
    protegidas = ctx.cfg["projeto"]["branches_protegidas"]
    branch = ctx.branch
    i = 1
    while i < len(argv) and argv[i].startswith("-"):
        opcao = argv[i]
        if opcao in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") and i + 1 < len(argv):
            valor = argv[i + 1]
            if opcao == "-C":
                branch = nucleo.branch_atual(ctx.base / valor) or branch
            if opcao == "-c" and valor.lower().startswith("core.hookspath"):
                raise Decisao("negar", "trocar core.hooksPath pula as verificações. Corrija o que o hook acusou.")
            i += 2
        else:
            i += 1
    if i >= len(argv):
        return
    sub, resto = argv[i], argv[i + 1:]
    pula_hook = [v for v in variaveis if VAR_PULA_HOOK.match(v)]
    if sub in ("push", "commit") and pula_hook:
        raise Decisao("negar", f"{pula_hook[0]} pula as verificações. Corrija o que o hook acusou.")
    if sub == "push":
        if "--no-verify" in resto:
            raise Decisao("negar", "--no-verify pula as verificações. Corrija o que o hook acusou.")
        repo_explicito = any(a.startswith("--repo") for a in resto)
        posicionais = [a for a in resto if not a.startswith("-")]
        refs = posicionais if repo_explicito else posicionais[1:]
        forca = any(a in ("--force", "-f") or (a.startswith("-") and not a.startswith("--") and "f" in a)
                    for a in resto) or any(r.startswith("+") for r in refs)
        if forca:
            raise Decisao("negar", "push forçado reescreve histórico compartilhado. Em branch sua, use "
                                   "--force-with-lease; em branch protegida, nunca.")
        if "--mirror" in resto:
            raise Decisao("negar", "push --mirror sobrescreve todas as refs do remoto.")
        if any(a in ("--all", "--branches") for a in resto):
            raise Decisao("negar", "push --all envia todas as branches, inclusive as protegidas. Envie a sua.")
        if any(_alvo_protegido(r.lstrip(":"), protegidas, branch) for r in refs):
            raise Decisao("negar", "push direto (ou remoção) em branch protegida. Envie sua branch e abra um "
                                   "pull request.")
        if not refs and branch in protegidas:
            raise Decisao("negar", f"push a partir de '{branch}', que é protegida. Crie uma branch de trabalho "
                                   f"(git switch -c feat/<assunto>).")
    elif sub == "commit":
        curtas = [a for a in resto if a.startswith("-") and not a.startswith("--")]
        if "--no-verify" in resto or any("n" in a[1:] for a in curtas):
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
    args, i = [], 1
    while i < len(argv):  # opções globais antes do subcomando
        a = argv[i]
        if a in ("-R", "--repo", "--hostname") and not args:
            i += 2
            continue
        if (a.startswith("--repo=") or a.startswith("--hostname=")) and not args:
            i += 1
            continue
        args.append(a)
        i += 1
    texto = " ".join(args[:2])
    if texto in ("pr merge", "repo delete", "repo archive", "auth token") or args[:1] == ["secret"]:
        raise Decisao("negar", f"'gh {texto}' é decisão humana (merge, apagar, segredos).")
    if texto == "auth status" and any(a in ("-t", "--show-token") for a in args):
        raise Decisao("negar", "mostrar o token do gh expõe credencial.")
    if args[:1] == ["release"] and len(args) > 1 and args[1] in ("create", "delete", "edit"):
        raise Decisao("perguntar", "publicar ou alterar release é decisão humana.")
    if args[:1] == ["api"]:
        metodo = ""
        for j, a in enumerate(args):
            if a in ("-X", "--method") and j + 1 < len(args):
                metodo = args[j + 1].upper()
            elif a.startswith("--method="):
                metodo = a.split("=", 1)[1].upper()
            elif a.startswith("-X") and len(a) > 2:
                metodo = a[2:].upper()
        if metodo == "DELETE" or re.search(r"/merge(\b|$)", " ".join(args)):
            raise Decisao("negar", "gh api com DELETE ou merge é decisão humana.")


def regra_docker(argv: list[str]) -> None:
    texto = " ".join(argv[1:])
    if re.search(r"\b(system|volume|image|builder)\s+prune\b|\bvolume\s+rm\b", texto) or (
            re.search(r"\bcompose\b.*\bdown\b", texto) and re.search(r"(\s-v\b|--volumes)", " " + texto)):
        raise Decisao("perguntar", "apaga volumes ou imagens (dados de banco, caches). Confirme o alvo.")


def _nomes_citados(arg: str) -> list[str]:
    """O argumento, o valor depois de '=' e trechos entre aspas dentro dele (python -c "open('.env')")."""
    nomes = [arg, arg.split("=", 1)[-1]]
    nomes += re.findall(r"""['"]([^'"\s]+)['"]""", arg)
    nomes += re.findall(r"(?:^|[\s(,])([~\w./-]*\.env[\w.-]*)", arg)
    return nomes


def _glob_de_segredo(arg: str) -> bool:
    if not any(c in arg for c in "*?["):
        return False
    base = arg.rsplit("/", 1)[-1]
    if not re.sub(r"[*?\[\]]", "", base):
        return False  # '*' sozinho não diz nada
    return any(fnmatch.fnmatch(c, base) for c in CANDIDATOS_SEGREDO)


def regra_segredo(argv: list[str]) -> None:
    exe = argv[0].rsplit("/", 1)[-1]
    if exe == "printenv" or (exe in ("env", "export", "set") and len(argv) == 1) or \
            (exe in ("export", "declare", "typeset") and any(a in ("-p", "-x", "-px", "-xp") for a in argv[1:])):
        raise Decisao("negar", "despejo de variáveis de ambiente expõe credenciais. Peça o valor específico à pessoa.")
    if exe in SO_NOME:
        return
    for a in argv[1:]:
        if any(eh_segredo(n) for n in _nomes_citados(a)) or _glob_de_segredo(a):
            raise Decisao("negar", f"acesso a arquivo de segredo ('{a}'). Use o .env.example ou peça o valor à pessoa.")


def regra_escrita(argv: list[str], redir: list[tuple[str, str]], ctx: Contexto) -> bool:
    """Escrita em caminho protegido. Devolve True se o comando grava em arquivo."""
    grava = False
    alvos: list[str] = []
    for op, alvo in redir:
        if op.startswith("<"):
            if op in ("<", "<&") and eh_segredo(alvo):
                raise Decisao("negar", f"leitura de arquivo de segredo por redirecionamento ('{alvo}').")
            continue
        if op in (">&", "<&") and alvo.isdigit():
            continue
        if alvo not in ("/dev/null", "/dev/stdout", "/dev/stderr"):
            grava = True
            alvos.append(alvo)
    exe = argv[0].rsplit("/", 1)[-1] if argv else ""
    if exe in ESCRITORES:
        posicionais = [a for a in argv[1:] if not a.startswith("-")]
        if exe in ("sed", "perl") and not any(a.startswith("-i") or a == "--in-place" for a in argv[1:]):
            posicionais = []
        if exe == "dd":
            posicionais = [a.split("=", 1)[1] for a in argv[1:] if a.startswith("of=")]
        if exe in ("cp", "mv", "install", "ln"):
            posicionais = posicionais[-1:]
        if posicionais:
            grava = True
            alvos += posicionais
    for alvo in alvos:
        tipo = alvo_protegido(alvo, ctx.cfg, ctx.base)
        if tipo == "segredo":
            raise Decisao("negar", f"escrita em arquivo protegido ('{alvo}') pelo shell. Edite o modelo versionado "
                                   "(ex.: .env.example) ou peça à pessoa.")
        if tipo == "governanca":
            raise Decisao("perguntar", f"'{alvo}' governa os guardas e o gate do projeto. Confirme a mudança.")
    return grava


def _remoto_do_ssh(argv: list[str]) -> str:
    i = 1
    while i < len(argv) and argv[i].startswith("-"):
        opcao = argv[i]
        i += 2 if len(opcao) == 2 and opcao[1] in SSH_COM_ARG else 1
    return " ".join(argv[i + 1:]) if i < len(argv) else ""


def _script_do_shell(argv: list[str]) -> str | None:
    for k, a in enumerate(argv[1:], 1):
        if a == "--":
            continue
        if a.startswith("-") and not a.startswith("--") and "c" in a[1:]:
            return argv[k + 1] if k + 1 < len(argv) else ""
        if not a.startswith("-"):
            return None
    return None


def avaliar_simples(bloco: list[str], ctx: Contexto, anterior: list[str], veio_de_pipe: bool,
                    profundidade: int) -> tuple[list[str], bool]:
    argv, involucros, variaveis = limpar_prefixos(bloco)
    argv, redir = separar_redirecionamentos(argv)
    grava = regra_escrita(argv, redir, ctx) if (argv or redir) else False
    if not argv:
        return argv, grava
    exe = argv[0].rsplit("/", 1)[-1]
    if veio_de_pipe and exe in SHELLS and anterior[:1] and anterior[0].rsplit("/", 1)[-1] in ("curl", "wget"):
        raise Decisao("negar", "baixar e executar script direto no shell. Baixe, leia e só então execute.")
    if exe in SHELLS:
        script = _script_do_shell(argv)
        if script:
            avaliar(script, ctx, profundidade + 1)
    elif exe == "eval":
        avaliar(" ".join(argv[1:]), ctx, profundidade + 1)
    elif exe == "ssh":
        if any(h in " ".join(argv) for h in ctx.cfg["guardas"]["hosts_producao"]):
            raise Decisao("perguntar", "comando em host de produção. Produção só com pedido explícito.")
        remoto = _remoto_do_ssh(argv)
        if remoto:
            avaliar(remoto, ctx, profundidade + 1)
    elif exe == "scp" and any(h in " ".join(argv) for h in ctx.cfg["guardas"]["hosts_producao"]):
        raise Decisao("perguntar", "comando em host de produção. Produção só com pedido explícito.")
    elif exe == "rm":
        regra_rm(argv, ctx.cfg, via_xargs="xargs" in involucros)
    elif exe == "find":
        regra_find(argv, ctx.cfg)
    elif exe == "shred":
        raise Decisao("perguntar", "shred destrói o conteúdo do arquivo sem volta. Confirme o alvo.")
    elif exe == "git":
        regra_git(argv, ctx, variaveis)
    elif exe == "gh":
        regra_gh(argv)
    elif exe in ("docker", "podman"):
        regra_docker(argv)
    elif exe in CLIENTES_SQL and SQL_DESTRUTIVO.search(" ".join(argv[1:])):
        raise Decisao("perguntar", "SQL destrutivo (DROP/TRUNCATE). Confirme o banco alvo; em DEV prefira o "
                                   "script de reset do projeto.")
    regra_segredo(argv)
    return argv, grava


def _corpo_do_heredoc(consumidor: list[str], corpo: str, ctx: Contexto, profundidade: int) -> None:
    """O corpo é dado, exceto quando alimenta um shell (local ou remoto) ou um cliente SQL."""
    exe = consumidor[0].rsplit("/", 1)[-1] if consumidor else ""
    if (exe in SHELLS and _script_do_shell(consumidor) is None) or exe == "ssh":
        avaliar(corpo, ctx, profundidade + 1)
    elif exe in CLIENTES_SQL and SQL_DESTRUTIVO.search(corpo):
        raise Decisao("perguntar", "SQL destrutivo (DROP/TRUNCATE) no heredoc. Confirme o banco alvo.")


def avaliar(comando: str, ctx: Contexto, profundidade: int = 0) -> None:
    if profundidade > 4:
        return
    for interno in substituicoes(comando):
        avaliar(interno, ctx, profundidade + 1)
    linhas = logicas(comando)
    grava = False
    i = 0
    while i < len(linhas):
        tokens = tokenizar(linhas[i])
        i += 1
        heredocs: list[tuple[str, list[str]]] = []
        anterior: list[str] = []
        blocos = comandos_simples(tokens)
        for idx, bloco in enumerate(blocos):
            if len(bloco) == 1 and bloco[0] in SEPARADORES:
                continue
            for k, t in enumerate(bloco):
                if t == "<<" and k + 1 < len(bloco):
                    heredocs.append((bloco[k + 1].lstrip("-"), limpar_prefixos(bloco)[0]))
            veio_de_pipe = idx > 0 and blocos[idx - 1] == ["|"]
            argv, g = avaliar_simples(bloco, ctx, anterior, veio_de_pipe, profundidade)
            grava = grava or g
            anterior = argv
        for delimitador, consumidor in heredocs:
            corpo: list[str] = []
            while i < len(linhas) and linhas[i].strip() != delimitador:
                corpo.append(linhas[i])
                i += 1
            if i >= len(linhas):  # delimitador nunca fecha: o resto é comando, não dado
                avaliar("\n".join(corpo), ctx, profundidade + 1)
            i += 1
            _corpo_do_heredoc(consumidor, "\n".join(corpo), ctx, profundidade)
    if profundidade == 0:
        if grava:
            achados = nucleo.achar_segredos(comando, ctx.padroes)
            if achados:
                raise Decisao("negar", f"o comando grava texto que parece conter {achados[0][1]}. Use variável de "
                                       "ambiente ou dado fictício.")
        for extra in ctx.cfg["guardas"].get("comandos", []):
            try:
                if re.search(extra.get("regex", "(?!)"), comando):
                    raise Decisao(extra.get("decisao", "perguntar"), extra.get("motivo", "regra do projeto"))
            except re.error:
                continue


def main() -> None:
    dados = ler_entrada()
    ti = dados.get("tool_input") if isinstance(dados.get("tool_input"), dict) else {}
    comando = ti.get("command") if isinstance(ti.get("command"), str) else ""
    if not comando.strip():
        sys.exit(0)
    if len(comando) > LIMITE_COMANDO:
        decidir_pre("ask", f"comando com {len(comando)} caracteres, grande demais para analisar. Grave num "
                           "script, leia e então execute.")
    cfg = config(dados)
    base = raiz(dados)
    ctx = Contexto(cfg, base, nucleo.branch_atual(base))
    try:
        avaliar(comando, ctx)
    except Decisao as d:
        tipo = d.tipo
        if tipo == "negar" and cfg["guardas"].get("modo_bash") == "perguntar":
            tipo = "perguntar"
        decidir_pre("deny" if tipo == "negar" else "ask", d.motivo)
    sys.exit(0)


if __name__ == "__main__":
    main()
