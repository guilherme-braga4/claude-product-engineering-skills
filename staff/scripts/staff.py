#!/usr/bin/env python3
"""Staff: confere os reportes dos times contra os PRDs, calcula progresso e prazo,
gera o Roadmap e o reporte diário e serve o painel. Somente biblioteca padrão.

As regras de cálculo estão em references/progress-and-forecast.md e o formato dos
arquivos em references/report-contract.md. Este script não decide nada: ele conta.
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import shutil
import sqlite3
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve()
sys.path.insert(0, str(AQUI.parents[2] / "prd-from-discovery" / "scripts"))
from validate_prd import entries, sections  # noqa: E402

ESTADOS = ("prevista", "em_execucao", "concluida", "bloqueada", "descartada")
DEGRAUS = ("nao_iniciado", "em_desenvolvimento", "implementado", "homologado", "producao")
ROTULOS = {"nao_iniciado": "não iniciado", "em_desenvolvimento": "em desenvolvimento",
           "implementado": "implementado", "homologado": "homologado", "producao": "em produção"}
GORDURA_MINIMA = 0.10   # a gordura pode ser recalibrada, nunca zerada
JANELA_RITMO = 14       # dias observados para o ritmo real
MINIMO_RITMO = 3        # conclusões na janela para o ritmo ter base
DIAS_REPORTE_PARADO = 3


def sha256(dados):
    return hashlib.sha256(dados).hexdigest()


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def gravar_json(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def banco(pasta):
    con = sqlite3.connect(str(pasta / "staff.db"))
    con.executescript("""
        CREATE TABLE IF NOT EXISTS snapshot (data TEXT PRIMARY KEY, json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS degrau (
            requisito TEXT PRIMARY KEY, degrau TEXT NOT NULL, evidencia TEXT NOT NULL, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS decisao (
            id TEXT PRIMARY KEY, titulo TEXT NOT NULL, time TEXT, arquivo TEXT,
            estado TEXT NOT NULL, aberta_em TEXT NOT NULL, decidida_em TEXT, decisao TEXT);
    """)
    return con


def carregar_requisitos(pasta, projeto):
    """Lê RN, UC e RF de cada PRD oficial. Chave: '<prd>:<ID>'."""
    requisitos = {}
    for prd in projeto["prds"]:
        corpos = {n: linhas[0][1] for n, linhas in
                  sections((pasta / prd["arquivo"]).read_text(encoding="utf-8")).items()}
        for tipo, secao in (("RN", 3), ("UC", 4), ("RF", 5)):
            for ident, bloco in entries(corpos.get(secao, ""), tipo):
                moscow = re.search(r"\b(MUST|SHOULD|COULD|WON'T)\b", bloco.splitlines()[0])
                requisitos["%s:%s" % (prd["id"], ident)] = {
                    "prd": prd["id"], "id": ident, "tipo": tipo,
                    "moscow": moscow[1] if moscow and tipo == "RF" else None}
    return requisitos


def carregar_times(pasta):
    return [ler_json(arquivo) for arquivo in sorted((pasta / "times").glob("*.json"))]


def tarefas_ativas(time):
    return [t for t in time.get("tarefas", []) if t.get("estado") != "descartada"]


def conferir(projeto, requisitos, times, hoje):
    """Checagens de guardião. Erro impede o cálculo; aviso vai para o reporte."""
    problemas = []

    def problema(gravidade, time, mensagem):
        problemas.append({"gravidade": gravidade, "time": time, "mensagem": mensagem})

    ids_times = {t.get("time") for t in times}
    todas = {"%s:%s" % (t.get("time"), tarefa.get("id")) for t in times for tarefa in t.get("tarefas", [])}
    oficiais = {p["id"]: p["sha256"] for p in projeto["prds"]}
    sustentados = set()
    for time in times:
        nome = time.get("time") or "?"
        if not time.get("time") or not time.get("atualizado_em"):
            problema("erro", nome, "Faltam 'time' ou 'atualizado_em'.")
            continue
        parado = (hoje - datetime.date.fromisoformat(time["atualizado_em"])).days
        if parado > DIAS_REPORTE_PARADO:
            problema("aviso", nome, "Reporte parado há %s dias." % parado)
        for prd, digest in time.get("prds", {}).items():
            if oficiais.get(prd) != digest:
                problema("aviso", nome, "Trabalha em versão do PRD '%s' diferente da oficial." % prd)
        etapas = sorted(time.get("etapas", []), key=lambda e: e.get("ordem", 0))
        ids_etapas = {e.get("id") for e in etapas}
        if not etapas:
            problema("erro", nome, "Sem etapas: a previsão cobre o projeto inteiro desde o início.")
        elif etapas[-1].get("marco") != "producao" and time.get("producao_via") not in ids_times - {nome}:
            problema("erro", nome, "A última etapa não é produção e 'producao_via' não aponta outro time.")
        for tarefa in time.get("tarefas", []):
            rotulo = "Tarefa %s" % tarefa.get("id")
            if tarefa.get("estado") not in ESTADOS:
                problema("erro", nome, "%s: estado inválido." % rotulo)
            if tarefa.get("etapa") not in ids_etapas:
                problema("erro", nome, "%s: etapa inexistente." % rotulo)
            if tarefa.get("estado") == "descartada":
                continue
            faixa = tarefa.get("estimativa_dias")
            if not (isinstance(faixa, list) and len(faixa) == 2 and 0 < faixa[0] < faixa[1]):
                problema("erro", nome, "%s: estimativa precisa ser faixa [mín, máx] com mín < máx; "
                                       "estimativa cravada não é aceita." % rotulo)
            if tarefa.get("estado") == "concluida" and not (tarefa.get("concluida_em") and tarefa.get("evidencia")):
                problema("erro", nome, "%s: concluída sem data ou evidência." % rotulo)
            for ident in tarefa.get("sustenta", []):
                if ident not in requisitos:
                    problema("erro", nome, "%s: sustenta requisito inexistente (%s)." % (rotulo, ident))
                sustentados.add(ident)
            for dependencia in tarefa.get("depende_de", []):
                if dependencia not in todas:
                    problema("erro", nome, "%s: depende de tarefa inexistente (%s)." % (rotulo, dependencia))
    for chave, requisito in sorted(requisitos.items()):
        if chave not in sustentados and requisito["moscow"] != "WON'T":
            problema("aviso", "-", "Requisito sem dono: %s (nenhuma tarefa prevista o sustenta)." % chave)
    return problemas


def agendar(times, coluna):
    """Dias a partir de hoje em que cada tarefa começa e termina.

    coluna: 0 = mínimo, 1 = meio da faixa, 2 = máximo. Cada time tem 'paralelismo' raias
    (padrão 1); uma tarefa começa quando há raia livre e as dependências terminaram.
    """
    def duracao(tarefa):
        if tarefa["estado"] == "concluida":
            return 0.0
        minimo, maximo = tarefa["estimativa_dias"]
        return (minimo, (minimo + maximo) / 2.0, maximo)[coluna]

    raias, fila, agenda = {}, [], {}
    for time in times:
        raias[time["time"]] = [0.0] * max(1, int(time.get("paralelismo", 1)))
        ordem = {e["id"]: e.get("ordem", 0) for e in time["etapas"]}
        for tarefa in sorted(tarefas_ativas(time), key=lambda t: ordem[t["etapa"]]):
            fila.append((time["time"], tarefa))
    while fila:
        restantes = []
        for nome, tarefa in fila:
            dependencias = [d for d in tarefa.get("depende_de", []) if d in agenda or
                            any(d == "%s:%s" % (n, t["id"]) for n, t in fila)]
            if any(d not in agenda for d in dependencias):
                restantes.append((nome, tarefa))
                continue
            tempo = duracao(tarefa)
            if tempo == 0:
                inicio = 0.0
            else:
                livre = min(raias[nome])
                inicio = max([livre] + [agenda[d][1] for d in dependencias])
                raias[nome][raias[nome].index(livre)] = inicio + tempo
            agenda["%s:%s" % (nome, tarefa["id"])] = (inicio, inicio + tempo)
        if len(restantes) == len(fila):
            raise ValueError("Dependência circular entre tarefas: %s" %
                             ", ".join("%s:%s" % (n, t["id"]) for n, t in restantes))
        fila = restantes
    return agenda


def calcular(pasta, hoje):
    projeto = ler_json(pasta / "projeto.json")
    gordura = max(GORDURA_MINIMA, float(projeto.get("gordura", 0.30)))
    requisitos = carregar_requisitos(pasta, projeto)
    times = carregar_times(pasta)
    problemas = conferir(projeto, requisitos, times, hoje)
    estado = {"projeto": projeto["projeto"], "data": hoje.isoformat(), "gordura": gordura,
              "prds": [{k: p.get(k) for k in ("id", "versao", "sha256", "claro")} for p in projeto["prds"]],
              "problemas": problemas, "calculado": False}
    if any(p["gravidade"] == "erro" for p in problemas):
        return estado

    def data(dias):
        return (hoje + datetime.timedelta(days=math.ceil(dias * (1 + gordura)))).isoformat()

    # 1. PRD entregue: degrau de cada requisito.
    con = banco(pasta)
    registrados = dict(con.execute("SELECT requisito, degrau FROM degrau"))
    por_requisito = {}
    for time in times:
        for tarefa in tarefas_ativas(time):
            for ident in tarefa.get("sustenta", []):
                por_requisito.setdefault(ident, []).append((time["time"], tarefa["estado"]))
    lista = []
    for chave, requisito in sorted(requisitos.items()):
        situacoes = [s for _, s in por_requisito.get(chave, [])]
        if chave in registrados:
            degrau = registrados[chave]
        elif situacoes and all(s == "concluida" for s in situacoes):
            degrau = "implementado"
        elif any(s in ("concluida", "em_execucao") for s in situacoes):
            degrau = "em_desenvolvimento"
        else:
            degrau = "nao_iniciado"
        lista.append(dict(requisito, chave=chave, degrau=degrau,
                          times=sorted({n for n, _ in por_requisito.get(chave, [])})))
    escopo = [r for r in lista if r["tipo"] == "RF" and r["moscow"] != "WON'T"]
    must = [r for r in escopo if r["moscow"] == "MUST"]
    estado["requisitos"] = lista
    estado["prd"] = {
        "rf_producao": sum(r["degrau"] == "producao" for r in escopo), "rf_escopo": len(escopo),
        "must_producao": sum(r["degrau"] == "producao" for r in must), "must_escopo": len(must),
        "degraus": {d: sum(r["degrau"] == d for r in escopo) for d in DEGRAUS}}

    # 2 e 3. Etapas (peso = meio da faixa das tarefas) e tarefas por time; prazo declarado.
    agendas = [agendar(times, coluna) for coluna in (0, 1, 2)]
    desde = hoje - datetime.timedelta(days=JANELA_RITMO)
    dias_feitos = dias_totais = 0.0
    observados, sem_base = [], False
    estado["times"] = []
    for time in times:
        ativas = tarefas_ativas(time)
        etapas = []
        for etapa in sorted(time["etapas"], key=lambda e: e.get("ordem", 0)):
            dela = [t for t in ativas if t["etapa"] == etapa["id"]]
            peso = sum(sum(t["estimativa_dias"]) / 2.0 for t in dela)
            feito = sum(sum(t["estimativa_dias"]) / 2.0 for t in dela if t["estado"] == "concluida")
            abertas = ["%s:%s" % (time["time"], t["id"]) for t in dela if t["estado"] != "concluida"]
            dias_feitos, dias_totais = dias_feitos + feito, dias_totais + peso
            etapas.append({
                "id": etapa["id"], "nome": etapa["nome"], "dono": etapa.get("dono", "time"),
                "marco": etapa.get("marco"), "criterio_saida": etapa.get("criterio_saida", ""),
                "dias_concluidos": feito, "dias_totais": peso,
                "tarefas_concluidas": len(dela) - len(abertas), "tarefas_previstas": len(dela),
                "fechada": bool(dela) and not abertas and bool(etapa.get("evidencia")),
                "aguarda_criterio": bool(dela) and not abertas and not etapa.get("evidencia"),
                "inicio": data(min(agendas[0][i][0] for i in abertas)) if abertas else None,   # início mais cedo possível
                "fim": [data(max(a[i][1] for i in abertas)) for a in agendas] if abertas else None})
        feitas = [t for t in ativas if t["estado"] == "concluida"]
        recentes = [t for t in feitas if datetime.date.fromisoformat(t["concluida_em"]) > desde]
        restantes = len(ativas) - len(feitas)
        ritmo = len(recentes) / float(JANELA_RITMO) if len(recentes) >= MINIMO_RITMO else None
        if restantes and ritmo:
            observados.append(restantes / ritmo)
        elif restantes:
            sem_base = True
        estado["times"].append({
            "time": time["time"], "atualizado_em": time["atualizado_em"],
            "tarefas_concluidas": len(feitas), "tarefas_previstas": len(ativas),
            "em_execucao": [{"id": t["id"], "titulo": t["titulo"], "jira": t.get("jira", "")}
                            for t in ativas if t["estado"] == "em_execucao"],
            "concluidas": [{"id": t["id"], "titulo": t["titulo"], "concluida_em": t["concluida_em"]}
                           for t in feitas],
            "bloqueios": time.get("bloqueios", []), "ritmo_por_dia": ritmo, "etapas": etapas})
    todas_etapas = [e for t in estado["times"] for e in t["etapas"]]
    estado["etapas"] = {"dias_concluidos": dias_feitos, "dias_totais": dias_totais,
                        "fechadas": sum(e["fechada"] for e in todas_etapas), "total": len(todas_etapas)}
    base = [max([fim for _, fim in a.values()] or [0.0]) for a in agendas]
    estado["prazo"] = {
        "declarada": {"base_dias": base, "gordura": gordura, "producao_em": [data(d) for d in base]},
        "observada": None if sem_base or not observados else {
            "base_dias": max(observados), "gordura": gordura, "producao_em": data(max(observados))}}

    # Pendências do Guilherme: PRD sem gate, decisões abertas e bloqueios que esperam por ele.
    pendencias = ["PRD '%s' ainda não passou no gate de clareza." % p["id"]
                  for p in projeto["prds"] if not p.get("claro")]
    decisoes = [dict(zip(("id", "titulo", "time", "arquivo", "estado", "aberta_em"), linha)) for linha in
                con.execute("SELECT id, titulo, time, arquivo, estado, aberta_em FROM decisao ORDER BY aberta_em")]
    pendencias += ["Trade-off %s (%s): %s" % (d["id"], d["time"], d["titulo"])
                   for d in decisoes if d["estado"] == "pendente"]
    pendencias += ["Bloqueio do time %s: %s" % (t["time"], b.get("descricao", ""))
                   for t in estado["times"] for b in t["bloqueios"] if b.get("aguarda") == "guilherme"]
    estado.update(decisoes=decisoes, pendencias_guilherme=pendencias, calculado=True)
    con.close()
    return estado


def fracao(numerador, denominador):
    percentual = 100.0 * numerador / denominador if denominador else 0.0
    return "%g/%g (%.0f%%)" % (round(numerador, 1), round(denominador, 1), percentual)


def texto_prazo(prazo):
    declarada, observada = prazo["declarada"], prazo["observada"]
    linhas = ["- **Declarada pelos times:** base de %.0f a %.0f dias, gordura de %.0f%%, produção entre "
              "**%s e %s** (mais provável %s)." % (
                  declarada["base_dias"][0], declarada["base_dias"][2], 100 * declarada["gordura"],
                  declarada["producao_em"][0], declarada["producao_em"][2], declarada["producao_em"][1])]
    if observada:
        linhas.append("- **Observada pelo ritmo real:** base de %.0f dias, gordura de %.0f%%, produção por volta de "
                      "**%s**." % (observada["base_dias"], 100 * observada["gordura"], observada["producao_em"]))
    else:
        linhas.append("- **Observada pelo ritmo real:** sem base ainda (menos de %s conclusões em %s dias em "
                      "algum time)." % (MINIMO_RITMO, JANELA_RITMO))
    return linhas


def texto_numeros(estado):
    prd, etapas = estado["prd"], estado["etapas"]
    linhas = [
        "- **PRD entregue (RF em produção):** %s; MUST: %s." % (
            fracao(prd["rf_producao"], prd["rf_escopo"]), fracao(prd["must_producao"], prd["must_escopo"])),
        "  - Degraus dos RF no escopo: " + ", ".join("%s %s" % (ROTULOS[d], prd["degraus"][d]) for d in DEGRAUS) + ".",
        "- **Etapas do projeto:** %s em dias estimados; etapas fechadas: %s." % (
            fracao(etapas["dias_concluidos"], etapas["dias_totais"]), fracao(etapas["fechadas"], etapas["total"])),
        "- **Tarefas por time:** " + "; ".join(
            "%s %s" % (t["time"], fracao(t["tarefas_concluidas"], t["tarefas_previstas"]))
            for t in estado["times"]) + "."]
    return linhas


def texto_roadmap(estado):
    versoes = ", ".join("%s v%s" % (p["id"], p["versao"]) for p in estado["prds"])
    linhas = ["# Roadmap — %s" % estado["projeto"], "",
              "Gerado pelo staff em %s a partir de %s. Não edite à mão: mude a previsão do time e gere de novo." % (
                  estado["data"], versoes), "", "## Situação", ""] + texto_numeros(estado)
    linhas += ["", "## Previsão de produção", ""] + texto_prazo(estado["prazo"])
    linhas += ["", "## Etapas", "", "| Time | Etapa | Dono | Progresso | Início previsto | Fim previsto (com gordura) | Estado |",
               "|---|---|---|---|---|---|---|"]
    for time in estado["times"]:
        for etapa in time["etapas"]:
            situacao = ("fechada" if etapa["fechada"] else "aguarda critério de saída"
                        if etapa["aguarda_criterio"] else "aberta")
            fim = "%s a %s" % (etapa["fim"][0], etapa["fim"][2]) if etapa["fim"] else "-"
            linhas.append("| %s | %s%s | %s | %s | %s | %s | %s |" % (
                time["time"], etapa["nome"], " (%s)" % etapa["marco"] if etapa["marco"] else "",
                etapa["dono"], fracao(etapa["tarefas_concluidas"], etapa["tarefas_previstas"]),
                etapa["inicio"] or "-", fim, situacao))
    linhas += ["", "## Pendências do Guilherme", ""]
    linhas += ["- " + p for p in estado["pendencias_guilherme"]] or ["- Nenhuma."]
    return "\n".join(linhas) + "\n"


def texto_reporte(estado, anterior):
    desde = anterior["data"] if anterior else None
    linhas = ["# Reporte do staff — %s — %s" % (estado["projeto"], estado["data"]), ""]
    linhas += ["## Concluído desde %s" % (desde or "o início"), ""]
    feitas = ["- %s · %s: %s (%s)" % (t["time"], c["id"], c["titulo"], c["concluida_em"])
              for t in estado["times"] for c in t["concluidas"] if not desde or c["concluida_em"] >= desde]
    linhas += feitas or ["- Nada concluído no período."]
    linhas += ["", "## Números", ""] + texto_numeros(estado)
    linhas += ["", "## Previsão", ""] + texto_prazo(estado["prazo"])
    if anterior:
        antes, agora = anterior["prazo"]["declarada"]["producao_em"], estado["prazo"]["declarada"]["producao_em"]
        linhas.append("- A previsão declarada continua a mesma." if antes == agora else
                      "- **A previsão declarada mudou:** de %s–%s para %s–%s." % (antes[0], antes[2], agora[0], agora[2]))
    linhas += ["", "## Em execução agora", ""]
    linhas += ["- %s · %s: %s %s" % (t["time"], e["id"], e["titulo"], e["jira"])
               for t in estado["times"] for e in t["em_execucao"]] or ["- Nenhuma tarefa em execução."]
    linhas += ["", "## Precisa de você hoje", ""]
    linhas += ["- " + p for p in estado["pendencias_guilherme"]] or ["- Nada."]
    avisos = [p for p in estado["problemas"] if p["gravidade"] == "aviso"]
    if avisos:
        linhas += ["", "## Avisos do guardião do PRD", ""] + ["- [%s] %s" % (p["time"], p["mensagem"]) for p in avisos]
    prd = estado["prd"]
    linhas += ["", "## Linha para a daily", "",
               "%s: %s dos requisitos em produção; etapas em %s; produção prevista entre %s e %s (com gordura)." % (
                   estado["projeto"], fracao(prd["rf_producao"], prd["rf_escopo"]),
                   fracao(estado["etapas"]["dias_concluidos"], estado["etapas"]["dias_totais"]),
                   estado["prazo"]["declarada"]["producao_em"][0], estado["prazo"]["declarada"]["producao_em"][2])]
    return "\n".join(linhas) + "\n"


def exigir_calculo(estado):
    if not estado["calculado"]:
        for p in estado["problemas"]:
            print("%s [%s] %s" % (p["gravidade"].upper(), p["time"], p["mensagem"]), file=sys.stderr)
        sys.exit("Há erros nos reportes; nada foi calculado.")


def servir(pasta, porta):
    class Painel(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/api/state":
                corpo, tipo = json.dumps(calcular(pasta, datetime.date.today()), ensure_ascii=False).encode(), "application/json"
            else:
                corpo, tipo = (AQUI.parents[1] / "dashboard" / "index.html").read_bytes(), "text/html"
            self.send_response(200)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.end_headers()
            self.wfile.write(corpo)

        def log_message(self, *args):
            pass

    print("Painel do staff em http://127.0.0.1:%s" % porta)
    HTTPServer(("127.0.0.1", porta), Painel).serve_forever()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comando", choices=["init", "prd-add", "prd-check", "ingest", "calc", "roadmap",
                                            "report", "degrau", "decisao", "serve"])
    parser.add_argument("pasta", type=Path, help="repositório do staff do projeto")
    parser.add_argument("args", nargs="*")
    parser.add_argument("--projeto")
    parser.add_argument("--versao")
    parser.add_argument("--para", choices=["homologado", "producao"])
    parser.add_argument("--evidencia")
    parser.add_argument("--titulo")
    parser.add_argument("--time")
    parser.add_argument("--arquivo")
    parser.add_argument("--decisao")
    parser.add_argument("--hoje", type=datetime.date.fromisoformat, default=datetime.date.today())
    parser.add_argument("--port", type=int, default=4747)
    a = parser.parse_args(argv)
    pasta, hoje = a.pasta, a.hoje

    if a.comando == "init":
        for sub in ("prds", "times", "decisoes", "relatorios", "local"):
            (pasta / sub).mkdir(parents=True, exist_ok=True)
        if not (pasta / "projeto.json").exists():
            gravar_json(pasta / "projeto.json", {
                "projeto": a.projeto or pasta.name, "gordura": 0.30,
                "tetos": {"orquestradoras": 4, "executores": 8}, "prds": [], "times": []})
            (pasta / ".gitignore").write_text("local/\n", encoding="utf-8")
        banco(pasta).close()
        print("Repositório do staff pronto em %s" % pasta)
    elif a.comando == "prd-add":
        ident, origem = a.args[0], Path(a.args[1])
        destino = pasta / "prds" / ident / "PRD.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(origem), str(destino))
        projeto = ler_json(pasta / "projeto.json")
        projeto["prds"] = [p for p in projeto["prds"] if p["id"] != ident] + [{
            "id": ident, "versao": a.versao or "?", "sha256": sha256(destino.read_bytes()),
            "arquivo": "prds/%s/PRD.md" % ident, "claro": False}]   # versão nova refaz o gate de clareza
        gravar_json(pasta / "projeto.json", projeto)
        print("PRD %s registrado (sha256 %s)." % (ident, projeto["prds"][-1]["sha256"][:12]))
    elif a.comando == "prd-check":
        projeto = ler_json(pasta / "projeto.json")
        oficiais = {p["id"]: p for p in projeto["prds"]}
        for time in projeto["times"]:
            for copia in time.get("copias_prd", []):
                if copia.get("ref"):
                    saida = subprocess.run(["git", "-C", time["repo"], "show", "%s:%s" % (copia["ref"], copia["caminho"])],
                                           capture_output=True)
                    dados = saida.stdout if saida.returncode == 0 else None
                else:
                    arquivo = Path(time["repo"]) / copia["caminho"]
                    dados = arquivo.read_bytes() if arquivo.exists() else None
                situacao = ("não encontrada" if dados is None else "igual à oficial"
                            if sha256(dados) == oficiais[copia["prd"]]["sha256"] else "DIFERENTE da oficial")
                print("%s · %s · %s:%s → %s" % (time["id"], copia["prd"], copia.get("ref") or "working tree",
                                                copia["caminho"], situacao))
    elif a.comando == "ingest":
        estado = calcular(pasta, hoje)
        print(json.dumps(estado["problemas"], ensure_ascii=False, indent=2))
        return 0 if estado["calculado"] else 1
    elif a.comando in ("calc", "roadmap", "report"):
        estado = calcular(pasta, hoje)
        exigir_calculo(estado)
        con = banco(pasta)
        anterior = con.execute("SELECT json FROM snapshot WHERE data < ? ORDER BY data DESC LIMIT 1",
                               (estado["data"],)).fetchone()
        with con:
            con.execute("INSERT OR REPLACE INTO snapshot VALUES (?, ?)",
                        (estado["data"], json.dumps(estado, ensure_ascii=False)))
        con.close()
        if a.comando == "calc":
            print(json.dumps(estado, ensure_ascii=False, indent=2))
        elif a.comando == "roadmap":
            (pasta / "ROADMAP.md").write_text(texto_roadmap(estado), encoding="utf-8")
            print("Roadmap gravado em %s" % (pasta / "ROADMAP.md"))
        else:
            destino = pasta / "relatorios" / ("%s.md" % estado["data"])
            destino.write_text(texto_reporte(estado, json.loads(anterior[0]) if anterior else None), encoding="utf-8")
            print("Reporte gravado em %s" % destino)
    elif a.comando == "degrau":
        if not (a.para and a.evidencia and a.args):
            parser.error("degrau exige requisitos, --para e --evidencia")
        conhecidos = carregar_requisitos(pasta, ler_json(pasta / "projeto.json"))
        for chave in a.args:
            if chave not in conhecidos:
                parser.error("requisito inexistente: %s" % chave)
        con = banco(pasta)
        with con:
            con.executemany("INSERT OR REPLACE INTO degrau VALUES (?, ?, ?, ?)",
                            [(chave, a.para, a.evidencia, hoje.isoformat()) for chave in a.args])
        print("%s requisito(s) em '%s'." % (len(a.args), a.para))
    elif a.comando == "decisao":
        acao, ident = a.args[0], a.args[1]
        con = banco(pasta)
        with con:
            if acao == "abrir":
                con.execute("INSERT INTO decisao VALUES (?, ?, ?, ?, 'pendente', ?, NULL, NULL)",
                            (ident, a.titulo, a.time, a.arquivo, hoje.isoformat()))
            elif acao == "decidir" and a.decisao:
                con.execute("UPDATE decisao SET estado = 'decidida', decidida_em = ?, decisao = ? WHERE id = ?",
                            (hoje.isoformat(), a.decisao, ident))
            else:
                parser.error("use: decisao abrir <id> --titulo ... | decisao decidir <id> --decisao ...")
        print("Decisão %s: %s." % (ident, acao))
    elif a.comando == "serve":
        servir(pasta, a.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
