import copy
import datetime
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import staff  # noqa: E402

HOJE = datetime.date(2026, 12, 10)

PRD = """# PRD: Exemplo

## 3. REGRAS DE NEGÓCIO (BUSINESS RULES)

- **RN01:** Regra um.

## 4. CASOS DE USO DE PRODUTO

### UC01: Caso um

## 5. REQUISITOS FUNCIONAIS (RF)

- **RF01 — MUST — `[NOVO]`:** Primeiro.
- **RF02 — SHOULD — `[NOVO]`:** Segundo.
- **RF03 — WON'T — `[NOVO]`:** Fora do escopo.
"""

API = {
    "time": "api", "atualizado_em": "2026-12-09", "producao_via": "front",
    "etapas": [{"id": "E1", "nome": "Endpoints", "ordem": 1, "dono": "time",
                "criterio_saida": "Contrato publicado", "evidencia": "commit abc"}],
    "tarefas": [
        {"id": "T1", "etapa": "E1", "titulo": "Endpoint A", "sustenta": ["app:RF01", "app:RN01", "app:UC01"],
         "estado": "concluida", "estimativa_dias": [1, 3], "concluida_em": "2026-12-08", "evidencia": "c1"},
        {"id": "T2", "etapa": "E1", "titulo": "Endpoint B", "sustenta": ["app:RF02"],
         "estado": "prevista", "estimativa_dias": [2, 4]},
    ],
}

FRONT = {
    "time": "front", "atualizado_em": "2026-12-09",
    "etapas": [
        {"id": "E1", "nome": "Telas", "ordem": 1, "dono": "time", "criterio_saida": "Telas aprovadas"},
        {"id": "E2", "nome": "Release", "ordem": 2, "dono": "guilherme", "marco": "producao",
         "criterio_saida": "Publicado"},
    ],
    "tarefas": [
        {"id": "T1", "etapa": "E1", "titulo": "Tela A", "sustenta": ["app:RF01"],
         "estado": "em_execucao", "estimativa_dias": [1, 3], "depende_de": ["api:T2"]},
        {"id": "T2", "etapa": "E2", "titulo": "Publicar", "sustenta": [],
         "estado": "prevista", "estimativa_dias": [1, 2], "depende_de": ["front:T1"]},
    ],
    "bloqueios": [{"descricao": "Aprovar layout", "aguarda": "guilherme"}],
}


class StaffTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name) / "exemplo-staff"
        staff.main(["init", str(self.pasta), "--projeto", "exemplo"])
        origem = Path(self.tmp.name) / "PRD.md"
        origem.write_text(PRD, encoding="utf-8")
        staff.main(["prd-add", str(self.pasta), "app", str(origem), "--versao", "1.0"])
        self.gravar(API, FRONT)

    def tearDown(self):
        self.tmp.cleanup()

    def gravar(self, *times):
        for time in times:
            staff.gravar_json(self.pasta / "times" / ("%s.json" % time["time"]), time)

    def calcular(self):
        return staff.calcular(self.pasta, HOJE)

    def erros(self, estado):
        return [p["mensagem"] for p in estado["problemas"] if p["gravidade"] == "erro"]

    def test_tres_numeros(self):
        estado = self.calcular()
        self.assertTrue(estado["calculado"], estado["problemas"])
        # RF03 é WON'T e fica fora do denominador; nada está em produção.
        self.assertEqual((estado["prd"]["rf_producao"], estado["prd"]["rf_escopo"]), (0, 2))
        self.assertEqual((estado["prd"]["must_producao"], estado["prd"]["must_escopo"]), (0, 1))
        # RF01 depende de api:T1 (concluída) e front:T1 (em execução): ainda em desenvolvimento.
        degraus = {r["chave"]: r["degrau"] for r in estado["requisitos"]}
        self.assertEqual(degraus["app:RF01"], "em_desenvolvimento")
        self.assertEqual(degraus["app:RN01"], "implementado")
        self.assertEqual(degraus["app:RF02"], "nao_iniciado")
        # Pesos pelo meio da faixa: api 2+3, front 2+1.5; concluído só api:T1 (2).
        self.assertEqual(estado["etapas"]["dias_concluidos"], 2.0)
        self.assertEqual(estado["etapas"]["dias_totais"], 8.5)
        tarefas = {t["time"]: (t["tarefas_concluidas"], t["tarefas_previstas"]) for t in estado["times"]}
        self.assertEqual(tarefas, {"api": (1, 2), "front": (0, 2)})

    def test_producao_registrada_conta_como_entregue(self):
        staff.main(["degrau", str(self.pasta), "app:RF01", "--para", "producao", "--evidencia", "release 1.0"])
        estado = self.calcular()
        self.assertEqual((estado["prd"]["rf_producao"], estado["prd"]["must_producao"]), (1, 1))

    def test_prazo_segue_dependencias_e_aplica_gordura(self):
        estado = self.calcular()
        # Caminho: api:T2 (2/3/4) → front:T1 (1/2/3) → front:T2 (1/1.5/2).
        self.assertEqual(estado["prazo"]["declarada"]["base_dias"], [4.0, 6.5, 9.0])
        # Gordura de 30%: 4 → 5.2 → 6 dias; 9 → 11.7 → 12 dias.
        self.assertEqual(estado["prazo"]["declarada"]["producao_em"][0], "2026-12-16")
        self.assertEqual(estado["prazo"]["declarada"]["producao_em"][2], "2026-12-22")
        self.assertIsNone(estado["prazo"]["observada"])   # sem conclusões suficientes

    def test_gordura_nunca_zera(self):
        projeto = staff.ler_json(self.pasta / "projeto.json")
        projeto["gordura"] = 0
        staff.gravar_json(self.pasta / "projeto.json", projeto)
        self.assertEqual(self.calcular()["gordura"], staff.GORDURA_MINIMA)

    def test_estimativa_cravada_e_recusada(self):
        api = copy.deepcopy(API)
        api["tarefas"][1]["estimativa_dias"] = [3, 3]
        self.gravar(api)
        estado = self.calcular()
        self.assertFalse(estado["calculado"])
        self.assertTrue(any("cravada" in m for m in self.erros(estado)))

    def test_ultima_etapa_precisa_ser_producao(self):
        front = copy.deepcopy(FRONT)
        del front["etapas"][1]["marco"]
        self.gravar(front)
        self.assertTrue(any("produção" in m for m in self.erros(self.calcular())))

    def test_requisito_inexistente_e_dependencia_inexistente(self):
        api = copy.deepcopy(API)
        api["tarefas"][1]["sustenta"] = ["app:RF99"]
        api["tarefas"][1]["depende_de"] = ["dados:X"]
        self.gravar(api)
        erros = self.erros(self.calcular())
        self.assertTrue(any("RF99" in m for m in erros))
        self.assertTrue(any("dados:X" in m for m in erros))

    def test_avisos_requisito_sem_dono_versao_do_prd_e_reporte_parado(self):
        api = copy.deepcopy(API)
        api["tarefas"][1]["sustenta"] = []
        api["prds"] = {"app": "hash-antigo"}
        api["atualizado_em"] = "2026-12-01"
        self.gravar(api)
        estado = self.calcular()
        avisos = [p["mensagem"] for p in estado["problemas"] if p["gravidade"] == "aviso"]
        self.assertTrue(any("app:RF02" in m for m in avisos))
        self.assertFalse(any("app:RF03" in m for m in avisos))   # WON'T não precisa de dono
        self.assertTrue(any("diferente da oficial" in m for m in avisos))
        self.assertTrue(any("parado" in m for m in avisos))

    def test_pendencias_do_guilherme(self):
        staff.main(["decisao", str(self.pasta), "abrir", "D-001", "--titulo", "Cache", "--time", "api"])
        pendencias = " ".join(self.calcular()["pendencias_guilherme"])
        for trecho in ("gate de clareza", "D-001", "Aprovar layout"):
            self.assertIn(trecho, pendencias)

    def test_roadmap_e_reporte_sao_gerados(self):
        staff.main(["roadmap", str(self.pasta), "--hoje", HOJE.isoformat()])
        staff.main(["report", str(self.pasta), "--hoje", HOJE.isoformat()])
        roadmap = (self.pasta / "ROADMAP.md").read_text(encoding="utf-8")
        reporte = (self.pasta / "relatorios" / "2026-12-10.md").read_text(encoding="utf-8")
        self.assertIn("Release (producao)", roadmap)
        self.assertIn("gordura de 30%", roadmap)
        self.assertIn("Linha para a daily", reporte)
        self.assertIn("api · T1: Endpoint A", reporte)
        json.dumps(self.calcular())   # o estado servido ao painel é serializável


if __name__ == "__main__":
    unittest.main()
