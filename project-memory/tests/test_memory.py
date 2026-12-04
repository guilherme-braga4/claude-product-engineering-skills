import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import memory  # noqa: E402

ESTADO = "## Foco\nTela de recarga\n\n## Próximo passo\nIntegrar o endpoint\n\n## Em andamento\nNada\n"


def git(pasta, *args):
    r = subprocess.run(["git", "-C", str(pasta)] + list(args), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


class Maquina:
    """Uma máquina de mentira: configuração própria e um clone próprio da memória."""

    def __init__(self, raiz, nome):
        self.raiz, self.nome = raiz, nome
        self.casa, self.clone, self.sessao = raiz / nome / "casa", raiz / nome / "memoria", "sessao-" + nome

    def rodar(self, *args, entrada="", cwd=None, sessao=None):
        ambiente = {"PROJECT_MEMORY_HOME": str(self.casa), "CLAUDE_CODE_SESSION_ID": sessao or self.sessao,
                    "CLAUDE_CODE_HOST_SESSION_ID": "local_" + self.nome}
        saida, antes = io.StringIO(), os.getcwd()
        os.chdir(str(cwd or self.raiz))
        try:
            with mock.patch.dict(os.environ, ambiente), mock.patch("sys.stdin", io.StringIO(entrada)), \
                    contextlib.redirect_stdout(saida):
                memory.main([str(a) for a in args])
            return 0, saida.getvalue()
        except SystemExit as fim:
            return (fim.code if isinstance(fim.code, int) else 1), saida.getvalue() + str(fim.code or "")
        finally:
            os.chdir(antes)


class MemoriaEntreMaquinas(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name).resolve()
        self.remoto = self.raiz / "remoto.git"
        subprocess.run(["git", "init", "--quiet", "--bare", str(self.remoto)], check=True)
        git(self.remoto, "symbolic-ref", "HEAD", "refs/heads/main")

        self.a, self.b = Maquina(self.raiz, "valeti"), Maquina(self.raiz, "pessoal")
        self.a.rodar("maquina", "valeti")
        self.a.rodar("init", self.a.clone, "--projeto", "demo")
        git(self.a.clone, "remote", "add", "origin", str(self.remoto))
        self.a.rodar("time-add", "front-end", "--escopo", "App do motorista")
        self.a.rodar("time-add", "ux-ui", "--escopo", "Protótipo e Product Design")
        self.b.clone.parent.mkdir(parents=True)
        subprocess.run(["git", "clone", "--quiet", str(self.remoto), str(self.b.clone)], check=True)
        self.b.rodar("maquina", "pessoal")
        self.b.rodar("usar", self.b.clone)
        self.a.rodar("vincular", "demo", "front-end")
        self.b.rodar("vincular", "demo", "ux-ui")

    def arquivos(self, maquina, time):
        return sorted(p.name for p in (maquina.clone / "registro" / time).glob("*.md"))

    def decidir(self, maquina, titulo="Usar cache local"):
        return maquina.rodar("registrar", "decisao", "--titulo", titulo, "--decidido-por", "guilherme",
                             entrada="Motivo da decisão.")

    def atrasada(self):
        """Faz a próxima gravação pular o pull inicial, como se a outra máquina publicasse logo depois dele."""
        real, chamadas = memory.atualizar, []

        def falso(pasta, nosso_vence=False):
            chamadas.append(1)
            return None if len(chamadas) == 1 else real(pasta, nosso_vence)
        return mock.patch.object(memory, "atualizar", falso)

    # ----- vínculo -----

    def test_vinculo_mostra_projeto_time_e_maquina(self):
        codigo, saida = self.a.rodar("quem")
        self.assertEqual(codigo, 0)
        self.assertIn("Memória: demo · time front-end · máquina valeti", saida)

    def test_time_que_nao_existe_nao_vincula(self):
        codigo, saida = self.a.rodar("vincular", "demo", "frontend", sessao="outra")
        self.assertEqual(codigo, 1)
        self.assertIn("não existe", saida)
        self.assertEqual(self.a.rodar("quem", sessao="outra")[0], 1)

    def test_sessao_sem_vinculo_nao_grava(self):
        codigo, saida = self.a.rodar("registrar", "suposicao", "--titulo", "X", entrada="corpo", sessao="outra")
        self.assertEqual(codigo, 1)
        self.assertIn("não está vinculada", saida)

    def test_vinculo_do_repositorio_vale_para_sessao_nova_e_subpasta(self):
        repo = self.raiz / "app"
        (repo / "src").mkdir(parents=True)
        self.a.rodar("vincular", "demo", "front-end", "--repo", cwd=repo, sessao="s1")
        self.assertEqual(json.loads((repo / ".project-memory.json").read_text()),
                         {"projeto": "demo", "time": "front-end"})
        codigo, saida = self.a.rodar("quem", cwd=repo / "src", sessao="sessao-nova")
        self.assertIn("time front-end", saida)

    def test_vinculo_da_sessao_vence_o_do_repositorio(self):
        repo = self.raiz / "app"
        repo.mkdir()
        self.a.rodar("vincular", "demo", "front-end", "--repo", cwd=repo, sessao="s1")
        self.a.rodar("vincular", "demo", "ux-ui", cwd=repo, sessao="s2")
        self.assertIn("time ux-ui", self.a.rodar("quem", cwd=repo, sessao="s2")[1])

    def test_id_de_time_invalido_e_duplicado(self):
        self.assertEqual(self.a.rodar("time-add", "Front End", "--escopo", "x")[0], 1)
        self.assertEqual(self.a.rodar("time-add", "guilherme", "--escopo", "x")[0], 1)
        self.assertEqual(self.a.rodar("time-add", "front-end", "--escopo", "x")[0], 1)
        self.assertEqual(self.a.rodar("time-add", "api")[0], 1)       # sem escopo

    # ----- registros -----

    def test_registro_cai_na_pasta_do_time_e_chega_na_outra_maquina(self):
        codigo, saida = self.decidir(self.a)
        self.assertEqual(codigo, 0, saida)
        self.assertIn("Situação: publicado", saida)
        self.assertEqual(len(self.arquivos(self.a, "front-end")), 1)
        self.assertEqual(self.arquivos(self.a, "ux-ui"), [])
        meta, corpo = memory.desmontar(self.a.clone / "registro" / "front-end" / self.arquivos(self.a, "front-end")[0])
        self.assertEqual((meta["time"], meta["maquina"], meta["sessao"]), ("front-end", "valeti", "sessao-valeti"))
        self.assertEqual(corpo, "Motivo da decisão.")
        codigo, saida = self.b.rodar("ler", "front-end")
        self.assertIn("atualizada agora", saida)
        self.assertIn("decisao · Usar cache local", saida)

    def test_campos_obrigatorios_por_tipo(self):
        casos = [
            ("constatacao", ["--titulo", "Sem prova"], "falta 'evidencia'"),
            ("decisao", ["--titulo", "Sem dono"], "falta 'decidido_por'"),
            ("pergunta", ["--titulo", "Sem destino"], "falta 'para'"),
            ("pergunta", ["--titulo", "Destino errado", "--para", "backend"], "'para' deve ser"),
            ("pergunta", ["--titulo", "Para si mesmo", "--para", "front-end"], "'para' deve ser"),
            ("resposta", ["--titulo", "Sem pergunta", "--responde", "nao-existe"], "'responde' não aponta"),
            ("suposicao", ["--titulo", "Campo alheio", "--para", "ux-ui"], "não vale para suposicao"),
            ("suposicao", ["--titulo", "Sobre ninguém", "--sobre", "backend"], "'sobre' deve ser"),
        ]
        for tipo, args, esperado in casos:
            codigo, saida = self.a.rodar("registrar", tipo, *args, entrada="corpo")
            self.assertEqual(codigo, 1, args)
            self.assertIn(esperado, saida)
        codigo, saida = self.a.rodar("registrar", "suposicao", "--titulo", "Sem corpo", entrada="  ")
        self.assertIn("falta 'corpo'", saida)
        self.assertEqual(self.arquivos(self.a, "front-end"), [])

    def test_pergunta_fica_aberta_ate_a_resposta(self):
        self.a.rodar("registrar", "pergunta", "--titulo", "Qual o token de cor?", "--para", "ux-ui", entrada="Preciso do hex.")
        ident = self.arquivos(self.a, "front-end")[0][:-3]
        codigo, saida = self.b.rodar("ler", "ux-ui")
        aberta = saida.split("=== Perguntas abertas para ux-ui ===")[1].split("===")[0]
        self.assertIn("Qual o token de cor?", aberta)
        self.assertIn("1 perguntas abertas para ele", self.b.rodar("ler")[1])
        codigo, saida = self.b.rodar("registrar", "resposta", "--titulo", "Token primário", "--responde", ident, entrada="#00AA55")
        self.assertEqual(codigo, 0, saida)
        codigo, saida = self.a.rodar("ler", "ux-ui")
        self.assertIn("Nenhuma.", saida.split("=== Perguntas abertas para ux-ui ===")[1].split("===")[0])

    def test_afirmacao_sobre_outro_time_fica_na_memoria_de_quem_afirma(self):
        self.a.rodar("registrar", "constatacao", "--titulo", "Protótipo sem tela de erro", "--sobre", "ux-ui",
                     "--evidencia", "figma: fluxo de recarga", entrada="Não achei a tela.")
        self.assertEqual(len(self.arquivos(self.a, "front-end")), 1)
        self.assertEqual(self.arquivos(self.a, "ux-ui"), [])
        saida = self.b.rodar("ler", "ux-ui")[1]
        self.assertIn("Protótipo sem tela de erro [sobre ux-ui]", saida)
        self.assertIn("(afirmado por front-end)", saida)

    def test_substituir_so_registro_do_proprio_time(self):
        self.decidir(self.a)
        ident = self.arquivos(self.a, "front-end")[0][:-3]
        codigo, saida = self.b.rodar("registrar", "decisao", "--titulo", "Outra", "--decidido-por", "time",
                                     "--substitui", ident, entrada="corpo")
        self.assertEqual(codigo, 1)
        self.assertIn("'substitui' só vale", saida)
        codigo, saida = self.a.rodar("registrar", "decisao", "--titulo", "Usar cache remoto", "--decidido-por", "guilherme",
                                     "--substitui", ident, entrada="Mudou.")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("SUBSTITUÍDO por", self.a.rodar("ler", "front-end")[1])
        self.assertEqual(len(self.arquivos(self.a, "front-end")), 2)       # o antigo continua lá

    def test_mesmo_titulo_no_mesmo_minuto_nao_sobrescreve(self):
        self.decidir(self.a)
        self.decidir(self.a)
        self.assertEqual(len(self.arquivos(self.a, "front-end")), 2)

    def test_lote_grava_tudo_ou_nada_em_um_commit(self):
        lote = self.raiz / "lote.json"
        bons = [{"tipo": "decisao", "titulo": "Um", "corpo": "c", "decidido_por": "guilherme", "ocorrido_em": "2026-11-20"},
                {"tipo": "suposicao", "titulo": "Dois", "corpo": "c", "sustenta": ["app:RF01"]}]
        lote.write_text(json.dumps(bons + [{"tipo": "constatacao", "titulo": "Três", "corpo": "c"}]))
        codigo, saida = self.a.rodar("registrar", "--lote", lote)
        self.assertEqual(codigo, 1)
        self.assertIn("registro 3 (Três): falta 'evidencia'", saida)
        self.assertEqual(self.arquivos(self.a, "front-end"), [])
        lote.write_text(json.dumps(bons))
        antes = git(self.a.clone, "rev-list", "--count", "HEAD")
        codigo, saida = self.a.rodar("registrar", "--lote", lote)
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(len(self.arquivos(self.a, "front-end")), 2)
        self.assertEqual(int(git(self.a.clone, "rev-list", "--count", "HEAD")), int(antes) + 1)

    # ----- duas máquinas ao mesmo tempo -----

    def test_duas_maquinas_publicam_sem_perder_nada(self):
        self.decidir(self.a)
        with self.atrasada():
            codigo, saida = self.b.rodar("registrar", "suposicao", "--titulo", "Fonte é Inter", entrada="A confirmar.")
        self.assertIn("Situação: publicado", saida)
        self.a.rodar("ler")
        for maquina in (self.a, self.b):
            self.assertEqual(len(self.arquivos(maquina, "front-end")), 1)
            self.assertEqual(len(self.arquivos(maquina, "ux-ui")), 1)
        self.assertEqual(self.a.rodar("check")[0], 0)

    def test_estado_exige_secoes_e_vale_a_ultima_gravacao(self):
        codigo, saida = self.a.rodar("estado", entrada="## Foco\nSó isso")
        self.assertEqual(codigo, 1)
        self.assertIn("Faltam: ## Próximo passo, ## Em andamento", saida)
        self.b.rodar("vincular", "demo", "front-end", sessao="s-front")      # o mesmo time nas duas máquinas
        self.assertEqual(self.a.rodar("estado", entrada=ESTADO)[0], 0)
        self.b.rodar("ler")
        self.a.rodar("estado", entrada=ESTADO.replace("Tela de recarga", "Versão da Valeti"))
        with self.atrasada():
            codigo, saida = self.b.rodar("estado", entrada=ESTADO.replace("Tela de recarga", "Versão do pessoal"),
                                         sessao="s-front")
        self.assertIn("Situação: publicado", saida)
        codigo, saida = self.a.rodar("ler", "front-end")
        self.assertIn("Versão do pessoal", saida)
        self.assertNotIn("Versão da Valeti", saida)
        self.assertIn('maquina: "pessoal"', saida)
        self.assertEqual(self.a.rodar("check")[0], 0)

    def test_sem_rede_grava_local_avisa_e_publica_depois(self):
        git(self.a.clone, "remote", "set-url", "origin", str(self.raiz / "fora-do-ar.git"))
        codigo, saida = self.decidir(self.a, "Offline")
        self.assertEqual(codigo, 0)
        self.assertIn("NÃO publicado", saida)
        self.assertIn("NÃO atualizada", self.a.rodar("ler")[1])
        git(self.a.clone, "remote", "set-url", "origin", str(self.remoto))
        self.assertIn("Situação: publicado", self.decidir(self.a, "De volta")[1])
        self.b.rodar("ler")
        self.assertEqual(len(self.arquivos(self.b, "front-end")), 2)

    # ----- conferência -----

    def test_check_aponta_registro_em_pasta_errada_e_commit_manual(self):
        self.decidir(self.a)
        self.assertEqual(self.a.rodar("check")[0], 0)
        nome = self.arquivos(self.a, "front-end")[0]
        errado = self.a.clone / "registro" / "ux-ui" / nome
        errado.write_text((self.a.clone / "registro" / "front-end" / nome).read_text())
        git(self.a.clone, "add", "-A")
        git(self.a.clone, "commit", "--quiet", "-m", "na mão")
        codigo, saida = self.a.rodar("check")
        self.assertEqual(codigo, 1)
        self.assertIn("o cabeçalho diz time 'front-end', mas está na pasta de ux-ui", saida)
        self.assertIn("fora do script", saida)
        self.assertIn("problema(s) de integridade", self.a.rodar("ler")[1])

    def test_check_aponta_registro_alterado_depois_de_gravado(self):
        self.decidir(self.a)
        arquivo = self.a.clone / "registro" / "front-end" / self.arquivos(self.a, "front-end")[0]
        arquivo.write_text(arquivo.read_text().replace("Motivo", "Outro motivo"))
        git(self.a.clone, "commit", "--quiet", "-am", "memoria(front-end): ajuste")
        codigo, saida = self.a.rodar("check")
        self.assertEqual(codigo, 1)
        self.assertIn("alterou ou apagou um registro já gravado", saida)

    # ----- vigia -----

    def test_vigia_avisa_so_o_que_e_para_o_time(self):
        self.a.rodar("registrar", "pergunta", "--titulo", "Qual o token?", "--para", "ux-ui", entrada="corpo")
        pergunta = self.arquivos(self.a, "front-end")[0][:-3]
        self.b.rodar("ler")                                    # a máquina pessoal já viu a pergunta
        self.assertEqual(self.a.rodar("vigiar", "--voltas", "1", "--intervalo", "0")[1], "")   # nada novo
        # o ux-ui responde, afirma algo sobre o front-end e decide algo que é só dele
        self.b.rodar("registrar", "resposta", "--titulo", "Token primário", "--responde", pergunta, entrada="#0A5")
        self.b.rodar("registrar", "constatacao", "--titulo", "Front usa cor antiga", "--sobre", "front-end",
                     "--evidencia", "print", entrada="corpo")
        self.b.rodar("registrar", "decisao", "--titulo", "Fonte Inter", "--decidido-por", "guilherme", entrada="corpo")
        self.b.rodar("estado", entrada=ESTADO)
        visto = git(self.a.clone, "rev-parse", "@{u}").strip()
        git(self.a.clone, "fetch", "--quiet")
        novo = git(self.a.clone, "rev-parse", "@{u}").strip()
        do_time = memory.novidades(self.a.clone, "front-end", visto, novo)
        self.assertEqual(len(do_time), 2)
        self.assertIn("resposta de ux-ui (responde a uma pergunta de front-end) · Token primário", "\n".join(do_time))
        self.assertIn("constatacao de ux-ui (sobre front-end) · Front usa cor antiga", "\n".join(do_time))
        tudo = memory.novidades(self.a.clone, "staff", visto, novo, tudo=True)
        self.assertEqual(len(tudo), 4)
        self.assertIn("MEMÓRIA: estado de ux-ui atualizado", tudo)
        # o que o próprio time grava não vira aviso para ele
        self.assertEqual(memory.novidades(self.b.clone, "ux-ui", visto, novo), [])

    def test_vigia_em_execucao_emite_o_que_chega_e_nao_repete(self):
        self.b.rodar("registrar", "pergunta", "--titulo", "Qual o endpoint?", "--para", "front-end", entrada="corpo")
        codigo, saida = self.a.rodar("vigiar", "--voltas", "2", "--intervalo", "0")
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(saida.count("pergunta de ux-ui (para front-end) · Qual o endpoint?"), 1)

    # ----- staff nesta máquina -----

    def test_staff_marcado_fica_so_nesta_maquina(self):
        self.assertIn("Sem staff nesta máquina", self.a.rodar("staff")[1])
        self.assertIn("Staff nesta máquina: local_valeti", self.a.rodar("staff", "--marcar")[1])
        self.assertEqual(git(self.a.clone, "status", "--porcelain"), "")
        self.assertIn("Sem staff nesta máquina", self.b.rodar("staff")[1])
        self.assertIn("Sem staff nesta máquina", self.a.rodar("staff", "--limpar")[1])


if __name__ == "__main__":
    unittest.main()
