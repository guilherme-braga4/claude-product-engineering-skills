#!/usr/bin/env python3
"""Memória do projeto: registros e estado de cada time em um repositório Git.

O formato e as regras estão em ../references/record-contract.md.
Só a biblioteca padrão; compatível com Python 3.9.
"""
import argparse
import contextlib
import datetime
import json
import os
import re
import socket
import subprocess
import sys
import time as relogio
import unicodedata
from pathlib import Path

# tipo -> campos obrigatórios, além de título e corpo
TIPOS = {
    "decisao": ["decidido_por"],
    "constatacao": ["evidencia"],
    "suposicao": [],
    "pergunta": ["para"],
    "resposta": ["responde"],
}
OPCIONAIS = ["evidencia", "sobre", "substitui", "sustenta", "ocorrido_em"]
DESTINOS_FIXOS = ("guilherme",)     # destino de pergunta que não é um time: o usuário
SECOES_DO_ESTADO = ("## Foco", "## Próximo passo", "## Em andamento")
ID_DE_TIME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
COMMIT = re.compile(r"^memoria\(([a-z0-9-]+)\): ")


def falha(mensagem):
    sys.exit("ERRO: " + mensagem)


def slug(texto, limite=40):
    ascii_ = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_.lower()).strip("-")[:limite].strip("-") or "sem-titulo"


def git(pasta, *args):
    return subprocess.run(["git", "-C", str(pasta)] + list(args), capture_output=True, text=True)


def ultima_linha(texto):
    linhas = texto.strip().splitlines()
    return linhas[-1] if linhas else "sem detalhe"


# ---------- esta máquina ----------

def casa():
    return Path(os.environ.get("PROJECT_MEMORY_HOME", "~/.claude/project-memory")).expanduser()


def ler_config():
    arquivo = casa() / "config.json"
    return json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.exists() else {"projetos": {}}


def gravar_config(config):
    casa().mkdir(parents=True, exist_ok=True)
    (casa() / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def maquina():
    return ler_config().get("maquina") or slug(socket.gethostname().split(".")[0])


def registrar_projeto(pasta):
    pasta = pasta.resolve()
    if not (pasta / "memoria.json").exists():
        falha("%s não é uma memória de projeto (falta memoria.json)." % pasta)
    projeto = json.loads((pasta / "memoria.json").read_text(encoding="utf-8"))["projeto"]
    config = ler_config()
    config["projetos"][projeto] = str(pasta)
    gravar_config(config)
    relativo = str(pasta).replace(str(Path.home()), "~")
    if re.match(r"~/(Documents|Desktop)/", relativo) or "Mobile Documents" in relativo:
        print("ATENÇÃO: %s pode estar sob iCloud, que despeja arquivos e faz o git falhar. "
              "Prefira uma pasta fora de Documents e Desktop." % pasta)
    return projeto


# ---------- vínculo: quem é esta sessão ----------

def vinculo(sessao):
    """Projeto e time desta sessão: o vínculo da sessão ou, na falta dele, o do repositório."""
    arquivo = casa() / "sessoes" / ("%s.json" % sessao)
    if sessao and arquivo.exists():
        return json.loads(arquivo.read_text(encoding="utf-8"))
    aqui = Path.cwd()
    for pasta in [aqui] + list(aqui.parents):
        if (pasta / ".project-memory.json").exists():
            return json.loads((pasta / ".project-memory.json").read_text(encoding="utf-8"))
    return None


def exigir_vinculo(sessao):
    v = vinculo(sessao)
    if not v:
        falha("esta sessão não está vinculada a um time. Vincule com `vincular <projeto> <time>` "
              "depois de o usuário confirmar o time.")
    return v


def pasta_do_projeto(projeto):
    caminho = ler_config()["projetos"].get(projeto)
    if not caminho or not (Path(caminho) / "memoria.json").exists():
        falha("a memória do projeto %s não está registrada nesta máquina. Clone o repositório "
              "e rode `usar <pasta>`." % projeto)
    return Path(caminho)


def projeto_padrao(a):
    if a.projeto:
        return a.projeto
    v = vinculo(a.sessao)
    if v:
        return v["projeto"]
    projetos = ler_config()["projetos"]
    if len(projetos) == 1:
        return list(projetos)[0]
    falha("informe --projeto. Projetos nesta máquina: %s." % (", ".join(sorted(projetos)) or "nenhum"))


# ---------- leitura dos arquivos ----------

def montar(meta, corpo):
    cabecalho = ["%s: %s" % (chave, json.dumps(valor, ensure_ascii=False)) for chave, valor in meta.items()]
    return "\n".join(["---"] + cabecalho + ["---", "", corpo.strip(), ""])


def desmontar(arquivo):
    """Devolve (meta, corpo) de um arquivo de registro ou de estado."""
    return desmontar_texto(arquivo.read_text(encoding="utf-8"))


def desmontar_texto(texto):
    """Devolve (meta, corpo). Cada linha do cabeçalho é `chave: <valor em JSON>`."""
    linhas = texto.split("\n")
    if linhas[0] != "---" or "---" not in linhas[1:]:
        raise ValueError("sem cabeçalho")
    fim = linhas.index("---", 1)
    meta = {}
    for linha in linhas[1:fim]:
        chave, separador, valor = linha.partition(": ")
        if not separador:
            raise ValueError("linha de cabeçalho inválida: %s" % linha)
        meta[chave] = json.loads(valor)
    return meta, "\n".join(linhas[fim + 1:]).strip()


def times(pasta):
    """Times do projeto: {id: escopo}. Um time existe quando tem registro/<id>/_time.json."""
    achados = {}
    for arquivo in sorted(pasta.glob("registro/*/_time.json")):
        achados[arquivo.parent.name] = json.loads(arquivo.read_text(encoding="utf-8")).get("escopo", "")
    return achados


def registros(pasta):
    """Todos os registros legíveis, do mais antigo ao mais novo. Os ilegíveis ficam para o check."""
    lidos = []
    for arquivo in sorted(pasta.glob("registro/*/*.md"), key=lambda a: a.name):
        try:
            lidos.append(desmontar(arquivo)[0])
        except ValueError:
            pass
    return lidos


# ---------- git: atualizar e publicar ----------

@contextlib.contextmanager
def trava(pasta):
    """Uma operação por vez nesta máquina: várias sessões dividem o mesmo clone."""
    (pasta / "local").mkdir(exist_ok=True)
    with open(str(pasta / "local" / ".trava"), "w") as arquivo:
        try:
            import fcntl
            fcntl.flock(arquivo, fcntl.LOCK_EX)
        except ImportError:        # Windows: sem trava
            pass
        yield


def atualizar(pasta, nosso_vence=False):
    """Puxa do remote. Devolve None se a cópia está atualizada, ou o motivo de não estar."""
    if not git(pasta, "remote").stdout.strip():
        return "memória sem remote"
    if git(pasta, "rev-parse", "--abbrev-ref", "@{u}").returncode != 0:
        return None                 # nada foi publicado ainda: não há o que puxar
    r = git(pasta, "pull", "--rebase", "--autostash", "--quiet", *(["-X", "theirs"] if nosso_vence else []))
    if r.returncode == 0:
        return None
    gitdir = Path(git(pasta, "rev-parse", "--absolute-git-dir").stdout.strip())
    if (gitdir / "rebase-merge").exists() or (gitdir / "rebase-apply").exists():
        git(pasta, "rebase", "--abort")
        falha("conflito ao atualizar a memória; a cópia local voltou ao que era.\n" + r.stderr.strip())
    return "sem acesso ao remote (%s)" % ultima_linha(r.stderr)


def idade_da_copia(pasta):
    marca = Path(git(pasta, "rev-parse", "--absolute-git-dir").stdout.strip()) / "FETCH_HEAD"
    if not marca.exists():
        return "nunca atualizada"
    return "atualizada pela última vez em " + datetime.datetime.fromtimestamp(
        marca.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def publicar(pasta, caminhos, mensagem):
    """Commita só os caminhos dados e envia. Devolve a situação em uma linha."""
    git(pasta, "add", "--", *caminhos)
    autor = []
    if not git(pasta, "config", "user.name").stdout.strip():     # máquina nova, sem identidade no git
        autor = ["-c", "user.name=" + maquina(), "-c", "user.email=%s@project-memory.local" % maquina()]
    r = git(pasta, *(autor + ["commit", "--quiet", "-m", mensagem, "--"] + list(caminhos)))
    if r.returncode != 0:
        falha("o commit na memória falhou: " + ultima_linha(r.stderr or r.stdout))
    if not git(pasta, "remote").stdout.strip():
        return "gravado nesta máquina; a memória não tem remote, então nada foi publicado"
    motivo = None
    for _ in range(3):
        r = git(pasta, "push", "--quiet", "-u", "origin", "HEAD")
        if r.returncode == 0:
            return "publicado"
        # Outra máquina publicou antes: puxa e tenta de novo. Registros são arquivos novos e não
        # colidem; no estado do time, que é regravado inteiro, vale a versão desta gravação.
        motivo = atualizar(pasta, nosso_vence=True)
        if motivo:
            break
    return "gravado nesta máquina, NÃO publicado: %s. A próxima gravação envia junto." % (
        motivo or ultima_linha(r.stderr))


def gravar(pasta, time, resumo, escrever):
    """Puxa, escreve (a função devolve os caminhos alterados), commita e publica."""
    with trava(pasta):
        atualizar(pasta)
        caminhos = escrever()
        return publicar(pasta, caminhos, "memoria(%s): %s" % (time, resumo))


# ---------- registros ----------

def validar(reg, time, conhecidos, existentes):
    """Erros de um registro antes de gravar. `existentes` mapeia id -> meta."""
    erros = []
    tipo = reg.get("tipo")
    if tipo not in TIPOS:
        return ["tipo inválido: %r (use %s)" % (tipo, ", ".join(TIPOS))]
    permitidos = {"tipo", "titulo", "corpo"} | set(TIPOS[tipo]) | set(OPCIONAIS)
    for campo in sorted(set(reg) - permitidos):
        erros.append("campo %r não vale para %s" % (campo, tipo))
    for campo in ["titulo", "corpo"] + TIPOS[tipo]:
        if not str(reg.get(campo) or "").strip():
            erros.append("falta %r" % campo)
    if reg.get("para") and (reg["para"] == time or reg["para"] not in list(conhecidos) + list(DESTINOS_FIXOS)):
        erros.append("'para' deve ser outro time do projeto ou guilherme: %r" % reg["para"])
    if reg.get("sobre") and (reg["sobre"] == time or reg["sobre"] not in conhecidos):
        erros.append("'sobre' deve ser outro time do projeto: %r" % reg["sobre"])
    if reg.get("responde") and existentes.get(reg["responde"], {}).get("tipo") != "pergunta":
        erros.append("'responde' não aponta uma pergunta existente: %r" % reg["responde"])
    if reg.get("substitui") and existentes.get(reg["substitui"], {}).get("time") != time:
        erros.append("'substitui' só vale para registro do próprio time: %r" % reg["substitui"])
    if "sustenta" in reg and not (isinstance(reg["sustenta"], list)
                                  and all(isinstance(item, str) for item in reg["sustenta"])):
        erros.append("'sustenta' é uma lista de ids, como [\"app-b2c:RF01\"]")
    if reg.get("ocorrido_em"):
        try:
            datetime.date.fromisoformat(str(reg["ocorrido_em"])[:10])
        except ValueError:
            erros.append("'ocorrido_em' deve ser uma data ISO: %r" % reg["ocorrido_em"])
    return erros


def cmd_registrar(a):
    v = exigir_vinculo(a.sessao)
    pasta, time = pasta_do_projeto(v["projeto"]), v["time"]
    if a.lote:
        entrada = json.loads(Path(a.lote).read_text(encoding="utf-8"))
        if not isinstance(entrada, list) or not entrada:
            falha("o lote é uma lista JSON de registros.")
    else:
        reg = {"tipo": a.tipo, "titulo": a.titulo, "corpo": sys.stdin.read()}
        for campo in ("decidido_por", "evidencia", "para", "responde", "sobre", "substitui", "ocorrido_em"):
            if getattr(a, campo):
                reg[campo] = getattr(a, campo)
        if a.sustenta:
            reg["sustenta"] = [item.strip() for item in a.sustenta.split(",") if item.strip()]
        entrada = [reg]
    gravados = []

    def escrever():
        conhecidos = times(pasta)
        if time not in conhecidos:
            falha("o time %s não existe na memória de %s." % (time, v["projeto"]))
        existentes = dict((m.get("id"), m) for m in registros(pasta))
        erros = []
        for posicao, reg in enumerate(entrada, 1):
            if not isinstance(reg, dict):
                erros.append("registro %d: não é um objeto" % posicao)
                continue
            erros += ["registro %d (%s): %s" % (posicao, reg.get("titulo") or "sem título", erro)
                      for erro in validar(reg, time, conhecidos, existentes)]
        if erros:
            falha("nada foi gravado.\n- " + "\n- ".join(erros))
        agora = datetime.datetime.now().astimezone()
        caminhos = []
        for reg in entrada:
            base = "%s-%s-%s-%s" % (agora.strftime("%Y-%m-%d-%H%M"), maquina(), reg["tipo"], slug(reg["titulo"]))
            ident, n = base, 2
            while (pasta / "registro" / time / (ident + ".md")).exists():
                ident, n = "%s-%d" % (base, n), n + 1
            meta = {"id": ident, "tipo": reg["tipo"], "time": time, "titulo": reg["titulo"].strip(),
                    "data": agora.isoformat(timespec="seconds"), "maquina": maquina(), "sessao": a.sessao or ""}
            meta.update((campo, reg[campo]) for campo in TIPOS[reg["tipo"]] + OPCIONAIS if reg.get(campo))
            arquivo = pasta / "registro" / time / (ident + ".md")
            with open(str(arquivo), "x", encoding="utf-8") as saida:      # "x": nunca sobrescreve
                saida.write(montar(meta, reg["corpo"]))
            caminhos.append(str(arquivo.relative_to(pasta)))
            gravados.append(ident)
        return caminhos

    resumo = "%s %s" % (entrada[0].get("tipo"), entrada[0].get("titulo")) if len(entrada) == 1 \
        else "%d registros" % len(entrada)
    situacao = gravar(pasta, time, resumo, escrever)
    for ident in gravados:
        print("registro/%s/%s.md" % (time, ident))
    print("Situação: " + situacao)


def cmd_estado(a):
    v = exigir_vinculo(a.sessao)
    pasta, time = pasta_do_projeto(v["projeto"]), v["time"]
    corpo = sys.stdin.read().strip()
    faltam = [secao for secao in SECOES_DO_ESTADO if secao not in corpo]
    if faltam:
        falha("o estado precisa das seções %s. Faltam: %s." % (", ".join(SECOES_DO_ESTADO), ", ".join(faltam)))

    def escrever():
        if time not in times(pasta):
            falha("o time %s não existe na memória de %s." % (time, v["projeto"]))
        meta = {"time": time, "atualizado_em": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                "maquina": maquina(), "sessao": a.sessao or ""}
        (pasta / "estado").mkdir(exist_ok=True)
        (pasta / "estado" / (time + ".md")).write_text(montar(meta, corpo), encoding="utf-8")
        return ["estado/%s.md" % time]

    print("estado/%s.md\nSituação: %s" % (time, gravar(pasta, time, "estado", escrever)))


# ---------- leitura ----------

def linha_do_registro(meta, substituidos):
    extras = ""
    if meta.get("sobre"):
        extras += " [sobre %s]" % meta["sobre"]
    if meta.get("para"):
        extras += " [para %s]" % meta["para"]
    if meta["id"] in substituidos:
        extras += " [SUBSTITUÍDO por %s]" % substituidos[meta["id"]]
    return "- %s · %s%s\n  %s" % (meta["tipo"], meta["titulo"], extras, meta["id"])


def cmd_ler(a):
    projeto = projeto_padrao(a)
    pasta = pasta_do_projeto(projeto)
    with trava(pasta):
        motivo = atualizar(pasta)
    if motivo == "memória sem remote":
        print("Memória %s: só nesta máquina (sem remote)." % projeto)
    elif motivo:
        print("ATENÇÃO: memória %s NÃO atualizada: %s. Cópia local %s." % (projeto, motivo, idade_da_copia(pasta)))
    else:
        print("Memória %s: atualizada agora." % projeto)
    problemas = conferir(pasta)
    if problemas:
        print("ATENÇÃO: %d problema(s) de integridade; rode `check` antes de confiar na leitura." % len(problemas))

    todos = registros(pasta)
    respondidas = set(m["responde"] for m in todos if m.get("responde"))
    substituidos = dict((m["substitui"], m["id"]) for m in todos if m.get("substitui"))
    abertas = [m for m in todos if m["tipo"] == "pergunta" and m["id"] not in respondidas
               and m["id"] not in substituidos]

    if a.registro:
        achados = list(pasta.glob("registro/*/%s.md" % a.registro))
        if not achados:
            falha("registro não encontrado: %s" % a.registro)
        print("\n" + achados[0].read_text(encoding="utf-8"))
        return

    if not a.time:
        print("\nTimes:")
        for time, escopo in times(pasta).items():
            arquivo = pasta / "estado" / (time + ".md")
            quando = "sem estado gravado"
            if arquivo.exists():
                meta = desmontar(arquivo)[0]
                quando = "estado de %s (máquina %s)" % (meta["atualizado_em"][:16].replace("T", " "), meta["maquina"])
            print("- %s: %s · %d registros · %d perguntas abertas para ele\n  %s" % (
                time, quando, len([m for m in todos if m["time"] == time]),
                len([m for m in abertas if m.get("para") == time]), escopo))
        for destino in DESTINOS_FIXOS:
            para_ele = [m for m in abertas if m.get("para") == destino]
            if para_ele:
                print("\nPerguntas abertas para %s:" % destino)
                print("\n".join("%s (de %s)" % (linha_do_registro(m, {}), m["time"]) for m in para_ele))
        return

    if a.time not in times(pasta):
        falha("o time %s não existe na memória de %s. Times: %s." % (a.time, projeto, ", ".join(times(pasta))))
    arquivo = pasta / "estado" / (a.time + ".md")
    print("\n=== Estado de %s ===" % a.time)
    print(arquivo.read_text(encoding="utf-8") if arquivo.exists() else "Sem estado gravado.")
    for titulo, lista in (("Perguntas abertas para %s" % a.time, [m for m in abertas if m.get("para") == a.time]),
                          ("Perguntas abertas de %s" % a.time, [m for m in abertas if m["time"] == a.time])):
        print("=== %s ===" % titulo)
        print("\n".join("%s (de %s)" % (linha_do_registro(m, {}), m["time"]) for m in lista) or "Nenhuma.")
    do_time = [m for m in todos if (m["time"] == a.time or m.get("sobre") == a.time)
               and (not a.tipo or m["tipo"] == a.tipo) and (not a.desde or m["data"][:10] >= a.desde)]
    print("=== Registros de %s e sobre ele (%d; mostrando os %d mais recentes) ===" % (
        a.time, len(do_time), min(len(do_time), a.limite)))
    for meta in reversed(do_time[-a.limite:]):
        autor = "" if meta["time"] == a.time else " (afirmado por %s)" % meta["time"]
        print(linha_do_registro(meta, substituidos) + autor)
    print("\nPara o texto de um registro: ler --registro <id>")


# ---------- conferência ----------

def conferir(pasta):
    """Problemas de integridade da memória, como lista de frases."""
    problemas = []
    conhecidos = times(pasta)
    for nome in conhecidos:
        if not ID_DE_TIME.match(nome):
            problemas.append("time com id inválido: %s" % nome)
    existentes = dict((m.get("id"), m) for m in registros(pasta))
    for arquivo in sorted(pasta.glob("registro/*/*.md")):
        onde, time = str(arquivo.relative_to(pasta)), arquivo.parent.name
        try:
            meta, corpo = desmontar(arquivo)
        except ValueError as erro:
            problemas.append("%s: ilegível (%s)" % (onde, erro))
            continue
        if time not in conhecidos:
            problemas.append("%s: pasta de um time que não existe" % onde)
        if meta.get("time") != time:
            problemas.append("%s: o cabeçalho diz time %r, mas está na pasta de %s" % (onde, meta.get("time"), time))
        if meta.get("id") != arquivo.stem:
            problemas.append("%s: o id do cabeçalho não bate com o nome do arquivo" % onde)
        reg = dict((campo, valor) for campo, valor in meta.items()
                   if campo not in ("id", "time", "data", "maquina", "sessao"))
        reg["corpo"] = corpo
        problemas += ["%s: %s" % (onde, erro) for erro in validar(reg, time, conhecidos, existentes)]
    for arquivo in sorted(pasta.glob("estado/*.md")):
        try:
            dono = desmontar(arquivo)[0].get("time")
        except ValueError:
            dono = None
        if arquivo.stem not in conhecidos or dono != arquivo.stem:
            problemas.append("estado/%s: não corresponde a um time do projeto" % arquivo.name)

    # Histórico: cada commit da memória toca um time só, pelo script, e registro não muda depois de criado.
    saida = git(pasta, "log", "--name-status", "--no-renames", "--pretty=format:\x01%h\x02%s").stdout
    for bloco in saida.split("\x01")[1:]:
        cabeca, _, resto = bloco.partition("\n")
        commit, _, assunto = cabeca.partition("\x02")
        tocados, alterados = set(), []
        for linha in resto.splitlines():
            status, _, caminho = linha.partition("\t")
            partes = caminho.split("/")
            if partes[0] == "registro" and len(partes) == 3:
                tocados.add(partes[1])
                if status in ("M", "D") and partes[2] != "_time.json":
                    alterados.append(caminho)
            elif partes[0] == "estado" and len(partes) == 2:
                tocados.add(partes[1][:-3])
        if not tocados:
            continue
        autor = COMMIT.match(assunto)
        if len(tocados) > 1:
            problemas.append("commit %s tocou mais de um time: %s" % (commit, ", ".join(sorted(tocados))))
        elif not autor:
            problemas.append("commit %s alterou a memória de %s fora do script" % (commit, list(tocados)[0]))
        elif autor.group(1) not in tocados:
            problemas.append("commit %s é do time %s, mas alterou a memória de %s" % (
                commit, autor.group(1), list(tocados)[0]))
        for caminho in alterados:
            problemas.append("commit %s alterou ou apagou um registro já gravado: %s" % (commit, caminho))
    return problemas


def cmd_check(a):
    pasta = pasta_do_projeto(projeto_padrao(a))
    with trava(pasta):
        motivo = atualizar(pasta)
    if motivo and motivo != "memória sem remote":
        print("ATENÇÃO: conferindo a cópia local; %s." % motivo)
    problemas = conferir(pasta)
    if problemas:
        print("%d problema(s):\n- %s" % (len(problemas), "\n- ".join(problemas)))
        sys.exit(1)
    print("Memória íntegra: %d times, %d registros." % (len(times(pasta)), len(registros(pasta))))


# ---------- preparo, times e vínculo ----------

def cmd_init(a):
    pasta = Path(a.pasta)
    (pasta / "local").mkdir(parents=True, exist_ok=True)
    if not (pasta / ".git").exists():
        git(pasta, "init", "--quiet")
        git(pasta, "symbolic-ref", "HEAD", "refs/heads/main")
    ignorar = pasta / ".gitignore"
    linhas = ignorar.read_text(encoding="utf-8").splitlines() if ignorar.exists() else []
    if "local/" not in linhas:
        ignorar.write_text("\n".join(linhas + ["local/"]) + "\n", encoding="utf-8")
    if not (pasta / "memoria.json").exists():
        (pasta / "memoria.json").write_text(
            json.dumps({"projeto": a.projeto or pasta.resolve().name}, ensure_ascii=False) + "\n", encoding="utf-8")
        with trava(pasta):
            situacao = publicar(pasta, ["memoria.json", ".gitignore"], "memoria: projeto criado")
        print("Situação: " + situacao)
    print("Memória do projeto %s pronta em %s" % (registrar_projeto(pasta), pasta.resolve()))


def cmd_usar(a):
    print("Projeto %s registrado nesta máquina." % registrar_projeto(Path(a.pasta)))


def cmd_projetos(a):
    projetos = ler_config()["projetos"]
    print("Máquina: %s" % maquina())
    print("\n".join("- %s: %s" % par for par in sorted(projetos.items())) or "Nenhum projeto registrado nesta máquina.")


def cmd_maquina(a):
    if a.nome:
        config = ler_config()
        config["maquina"] = slug(a.nome)
        gravar_config(config)
    print("Máquina: %s" % maquina())


def cmd_times(a):
    projeto = projeto_padrao(a)
    pasta = pasta_do_projeto(projeto)
    with trava(pasta):
        atualizar(pasta)
    print("\n".join("- %s: %s" % par for par in times(pasta).items()) or "O projeto %s ainda não tem times." % projeto)


def cmd_time_add(a):
    pasta = pasta_do_projeto(projeto_padrao(a))
    if not ID_DE_TIME.match(a.time) or a.time in DESTINOS_FIXOS:
        falha("id de time inválido: use minúsculas, dígitos e hífen, e não use guilherme, que é o usuário.")
    if not (a.escopo or "").strip():
        falha("informe --escopo: uma linha dizendo o que é e o que não é deste time.")

    def escrever():
        if a.time in times(pasta):
            falha("o time %s já existe." % a.time)
        arquivo = pasta / "registro" / a.time / "_time.json"
        arquivo.parent.mkdir(parents=True)
        arquivo.write_text(json.dumps({"id": a.time, "escopo": a.escopo.strip(),
                                       "criado_em": datetime.date.today().isoformat()},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return [str(arquivo.relative_to(pasta))]

    print("Time %s criado. Situação: %s" % (a.time, gravar(pasta, a.time, "time criado", escrever)))


def linha_do_vinculo(v):
    return "Memória: %s · time %s · máquina %s" % (v["projeto"], v["time"], maquina())


def cmd_vincular(a):
    pasta = pasta_do_projeto(a.projeto_alvo)
    with trava(pasta):
        atualizar(pasta)
    if a.time not in times(pasta):
        falha("o time %s não existe na memória de %s. Times: %s. Criar um time é decisão do usuário "
              "(`time-add`)." % (a.time, a.projeto_alvo, ", ".join(times(pasta)) or "nenhum"))
    v = {"projeto": a.projeto_alvo, "time": a.time}
    if a.repo:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        raiz = Path(r.stdout.strip()) if r.returncode == 0 else Path.cwd()
        (raiz / ".project-memory.json").write_text(json.dumps(v, ensure_ascii=False) + "\n", encoding="utf-8")
        print("Vínculo do repositório gravado em %s. Ele só vale em outras máquinas e worktrees "
              "depois de commitado." % (raiz / ".project-memory.json"))
    if a.sessao:
        (casa() / "sessoes").mkdir(parents=True, exist_ok=True)
        (casa() / "sessoes" / ("%s.json" % a.sessao)).write_text(json.dumps(v) + "\n", encoding="utf-8")
    elif not a.repo:
        falha("sem id de sessão (CLAUDE_CODE_SESSION_ID). Passe --sessao <id> ou use --repo.")
    print(linha_do_vinculo(v))


def cmd_quem(a):
    v = vinculo(a.sessao)
    if not v:
        print("Sem vínculo: esta sessão ainda não é de nenhum time.")
        sys.exit(1)
    print(linha_do_vinculo(v))
    print("Pasta da memória: %s" % pasta_do_projeto(v["projeto"]))


# ---------- vigia: o que chegou do remote para este time ----------

def novidades(pasta, time, visto, novo, tudo=False):
    """Linhas de aviso para o que entrou no remote entre os commits `visto` e `novo`.

    Para um time: pergunta para ele, resposta a uma pergunta dele e registro sobre ele.
    Com `tudo` (o staff): todo registro novo e todo estado regravado de outro time.
    """
    avisos = []
    saida = git(pasta, "diff", "--name-status", "--no-renames", visto, novo, "--", "registro", "estado").stdout
    for linha in saida.splitlines():
        status, _, caminho = linha.partition("\t")
        partes = caminho.split("/")
        if partes[0] == "estado" and len(partes) == 2 and status != "D":
            dono = partes[1][:-3]
            if tudo and dono != time:
                avisos.append("MEMÓRIA: estado de %s atualizado" % dono)
            continue
        if not (status == "A" and len(partes) == 3 and partes[2].endswith(".md")) or partes[1] == time:
            continue
        try:
            meta = desmontar_texto(git(pasta, "show", "%s:%s" % (novo, caminho)).stdout)[0]
        except ValueError:
            continue
        if meta.get("para") == time:
            motivo = "para %s" % time
        elif meta.get("sobre") == time:
            motivo = "sobre %s" % time
        elif meta.get("responde") and (pasta / "registro" / time / (meta["responde"] + ".md")).exists():
            motivo = "responde a uma pergunta de %s" % time
        elif tudo:
            motivo = "para %s" % meta["para"] if meta.get("para") else "novo"
        else:
            continue
        avisos.append("MEMÓRIA: %s de %s (%s) · %s · %s" % (
            meta.get("tipo"), meta.get("time"), motivo, meta.get("titulo"), meta.get("id")))
    return avisos


def cmd_vigiar(a):
    """Fica olhando o remote e escreve uma linha por novidade para este time. Não lê nem grava a memória."""
    v = exigir_vinculo(a.sessao)
    pasta, time = pasta_do_projeto(v["projeto"]), v["time"]
    visto = git(pasta, "rev-parse", "@{u}").stdout.strip()
    if not visto:
        falha("a memória de %s ainda não tem remote publicado; não há o que vigiar." % v["projeto"])
    falhas, voltas = 0, 0
    while True:
        if git(pasta, "fetch", "--quiet").returncode != 0:
            falhas += 1
            if falhas == 5:         # silêncio não é "sem novidade": avisa uma vez que está cego
                print("MEMÓRIA: sem acesso ao remote; o vigia de %s não está enxergando novidades" % time, flush=True)
        else:
            falhas = 0
            novo = git(pasta, "rev-parse", "@{u}").stdout.strip()
            if novo and novo != visto:
                for aviso in novidades(pasta, time, visto, novo, a.tudo):
                    print(aviso, flush=True)
                visto = novo
        voltas += 1
        if a.voltas and voltas >= a.voltas:
            return
        relogio.sleep(a.intervalo)


def cmd_staff(a):
    """Diz se o staff do projeto roda nesta máquina, para o callback das orquestradoras."""
    pasta = pasta_do_projeto(projeto_padrao(a))
    arquivo = pasta / "local" / "staff.json"
    if a.marcar:
        ident = a.id or os.environ.get("CLAUDE_CODE_HOST_SESSION_ID")
        if not ident:
            falha("sem id da sessão do staff. Passe --id <local_…>.")
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text(json.dumps({"sessao": ident, "desde": datetime.date.today().isoformat()}) + "\n",
                           encoding="utf-8")
    elif a.limpar and arquivo.exists():
        arquivo.unlink()
    if arquivo.exists():
        print("Staff nesta máquina: %s" % json.loads(arquivo.read_text(encoding="utf-8"))["sessao"])
    else:
        print("Sem staff nesta máquina.")


def main(argv=None):
    comum = argparse.ArgumentParser(add_help=False)
    comum.add_argument("--projeto", help="projeto; por padrão, o do vínculo ou o único desta máquina")
    comum.add_argument("--sessao", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help=argparse.SUPPRESS)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("init", parents=[comum], help="cria a memória de um projeto")
    p.add_argument("pasta")
    p = sub.add_parser("usar", parents=[comum], help="registra nesta máquina um clone da memória")
    p.add_argument("pasta")
    sub.add_parser("projetos", parents=[comum], help="projetos registrados nesta máquina")
    p = sub.add_parser("maquina", parents=[comum], help="mostra ou define o nome desta máquina")
    p.add_argument("nome", nargs="?")
    sub.add_parser("times", parents=[comum], help="times do projeto")
    p = sub.add_parser("time-add", parents=[comum], help="cria um time (decisão do usuário)")
    p.add_argument("time")
    p.add_argument("--escopo")
    p = sub.add_parser("vincular", parents=[comum], help="vincula esta sessão a um time")
    p.add_argument("projeto_alvo", metavar="projeto")
    p.add_argument("time")
    p.add_argument("--repo", action="store_true", help="grava também o vínculo do repositório atual")
    sub.add_parser("quem", parents=[comum], help="mostra o vínculo desta sessão")
    p = sub.add_parser("registrar", parents=[comum], help="grava um registro (corpo pela entrada padrão)")
    p.add_argument("tipo", nargs="?", choices=sorted(TIPOS))
    p.add_argument("--titulo")
    p.add_argument("--lote", help="arquivo JSON com uma lista de registros")
    for campo in ("decidido-por", "evidencia", "para", "responde", "sobre", "substitui", "sustenta", "ocorrido-em"):
        p.add_argument("--" + campo)
    sub.add_parser("estado", parents=[comum], help="regrava o estado do time (corpo pela entrada padrão)")
    p = sub.add_parser("ler", parents=[comum], help="atualiza e lê a memória")
    p.add_argument("time", nargs="?")
    p.add_argument("--registro", help="id de um registro, para ler o texto inteiro")
    p.add_argument("--tipo", choices=sorted(TIPOS))
    p.add_argument("--desde", help="AAAA-MM-DD")
    p.add_argument("--limite", type=int, default=20)
    sub.add_parser("check", parents=[comum], help="confere a integridade da memória")
    p = sub.add_parser("vigiar", parents=[comum], help="avisa, uma linha por novidade, o que chegou do remote para este time")
    p.add_argument("--tudo", action="store_true", help="todo registro e estado de outros times (staff)")
    p.add_argument("--intervalo", type=int, default=90, help="segundos entre as consultas ao remote")
    p.add_argument("--voltas", type=int, default=0, help=argparse.SUPPRESS)
    p = sub.add_parser("staff", parents=[comum], help="staff nesta máquina, para o callback")
    p.add_argument("--marcar", action="store_true")
    p.add_argument("--limpar", action="store_true")
    p.add_argument("--id")

    a = parser.parse_args(argv)
    if a.comando == "registrar" and not a.lote and not (a.tipo and a.titulo):
        falha("informe o tipo e --titulo, ou --lote <arquivo>.")
    globals()["cmd_" + a.comando.replace("-", "_")](a)


if __name__ == "__main__":
    main()
