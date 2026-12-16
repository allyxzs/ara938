import copy
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from governanca.core import CONSELHO_DEMO, auditar, grafico_svg, validar
from governanca.server import criar_servidor


def conselho_minimo(**extra):
    base = {
        "papeis": ["executor", "auditor"],
        "agentes": [
            {"nome": "Ada", "papeis": ["executor"]},
            {"nome": "Cora", "papeis": ["auditor"]},
        ],
        "permissoes": {"executor": ["publicar"]},
        "regras_aprovacao": [
            {"acao": "publicar", "aprovadores": ["auditor"], "quorum": 1}],
        "propostas": [
            {"id": "P-01", "acao": "publicar", "proponente": "Ada",
             "aprovacoes": ["Cora"]}],
    }
    base.update(extra)
    return base


class TestMatrizEQuemPode(unittest.TestCase):
    def test_demo_resumo_fixo(self):
        r = auditar()
        self.assertTrue(r["simulacao"])
        self.assertEqual(r["resumo"], {
            "n_papeis": 5, "n_agentes": 6, "n_acoes": 6, "n_conflitos": 5,
            "n_propostas": 6, "aprovadas": 2, "pendentes": 2, "rejeitadas": 2,
        })

    def test_matriz_demo(self):
        m = auditar()["matriz"]
        self.assertEqual(m["presidente"]["convocar_sessao"], "permitido")
        self.assertEqual(m["executor"]["gastar_orcamento"], "conflito")
        self.assertEqual(m["observador"]["publicar_relatorio"], "sem_regra")

    def test_quem_pode_executar_e_aprovar(self):
        q = auditar()["quem_pode"]["publicar_relatorio"]
        self.assertEqual(q["executar"], ["Ada", "Bento"])
        self.assertEqual(q["aprovar"], ["Marina", "Bento", "Cora"])
        self.assertEqual(q["quorum"], 2)
        self.assertIsNone(auditar()["quem_pode"]["convocar_sessao"]["quorum"])

    def test_deterministico(self):
        self.assertEqual(auditar(), auditar())
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("simulação", grafico_svg())


class TestConflitos(unittest.TestCase):
    def tipos(self, r):
        return [c["tipo"] for c in r["conflitos"]]

    def test_demo_tem_os_quatro_conflitos(self):
        tipos = self.tipos(auditar())
        for esperado in ("permite_e_proibe", "acao_sem_aprovador",
                         "quorum_impossivel", "segregacao_violada"):
            self.assertIn(esperado, tipos)

    def test_conselho_limpo_sem_conflitos(self):
        r = auditar(conselho_minimo())
        self.assertEqual(r["conflitos"], [])
        self.assertEqual(r["trilha"][0]["veredito"], "aprovada")

    def test_permite_e_proibe_via_regras_soltas(self):
        r = auditar(conselho_minimo(regras=[
            {"tipo": "proibe", "papel": "executor", "acao": "publicar"}]))
        self.assertIn("permite_e_proibe", self.tipos(r))
        self.assertEqual(r["matriz"]["executor"]["publicar"], "conflito")
        self.assertEqual(r["trilha"][0]["veredito"], "rejeitada")

    def test_acao_sem_aprovador(self):
        r = auditar(conselho_minimo(regras_aprovacao=[]))
        self.assertIn("acao_sem_aprovador", self.tipos(r))
        self.assertEqual(r["trilha"][0]["veredito"], "pendente")

    def test_aprovador_sem_agentes(self):
        dados = conselho_minimo()
        dados["papeis"].append("conselho")
        dados["regras_aprovacao"][0]["aprovadores"] = ["conselho"]
        self.assertIn("acao_sem_aprovador", self.tipos(auditar(dados)))

    def test_quorum_impossivel(self):
        dados = conselho_minimo()
        dados["regras_aprovacao"][0]["quorum"] = 3
        r = auditar(dados)
        self.assertIn("quorum_impossivel", self.tipos(r))
        self.assertEqual(r["trilha"][0]["veredito"], "pendente")

    def test_regra_duplicada_divergente(self):
        dados = conselho_minimo()
        dados["regras_aprovacao"].append(
            {"acao": "publicar", "aprovadores": ["executor"], "quorum": 2})
        self.assertIn("regra_duplicada", self.tipos(auditar(dados)))

    def test_agente_sem_papel(self):
        dados = conselho_minimo()
        dados["agentes"].append({"nome": "Eco", "papeis": []})
        self.assertIn("agente_sem_papel", self.tipos(auditar(dados)))


class TestTrilha(unittest.TestCase):
    def test_segregacao_violada_invalida_autoaprovacao(self):
        dados = conselho_minimo()
        dados["agentes"][0]["papeis"] = ["executor", "auditor"]
        dados["propostas"][0]["aprovacoes"] = ["Ada"]
        r = auditar(dados)
        item = r["trilha"][0]
        self.assertEqual(item["aprovacoes_validas"], [])
        self.assertIn("segregação", item["aprovacoes_invalidas"][0]["motivo"])
        self.assertEqual(item["veredito"], "pendente")
        self.assertIn("segregacao_violada", [c["tipo"] for c in r["conflitos"]])

    def test_aprovador_sem_papel_e_repetido_invalidos(self):
        dados = conselho_minimo()
        dados["propostas"][0]["aprovacoes"] = ["Ada", "Cora", "Cora"]
        item = auditar(dados)["trilha"][0]
        self.assertEqual(item["aprovacoes_validas"], ["Cora"])
        self.assertEqual(len(item["aprovacoes_invalidas"]), 2)
        self.assertEqual(item["veredito"], "aprovada")

    def test_proponente_sem_permissao_rejeitada(self):
        dados = conselho_minimo()
        dados["propostas"][0]["proponente"] = "Cora"
        dados["propostas"][0]["aprovacoes"] = ["Cora"]
        self.assertEqual(auditar(dados)["trilha"][0]["veredito"], "rejeitada")

    def test_trilha_registra_regra_e_responsaveis(self):
        item = auditar()["trilha"][0]
        self.assertEqual(item["id"], "P-01")
        self.assertEqual(item["proponente"], "Ada")
        self.assertEqual(item["aprovacoes_validas"], ["Marina", "Cora"])
        self.assertEqual(item["regra_aplicada"]["quorum"], 2)
        self.assertEqual(item["veredito"], "aprovada")


class TestValidacao(unittest.TestCase):
    def test_entradas_invalidas(self):
        casos = [
            {"papeis": []},
            conselho_minimo(papeis=["executor", "executor"]),
            conselho_minimo(agentes=[{"nome": "Ada", "papeis": ["fantasma"]}]),
            conselho_minimo(permissoes={"fantasma": ["publicar"]}),
            conselho_minimo(regras=[{"tipo": "talvez", "papel": "executor",
                                     "acao": "publicar"}]),
            conselho_minimo(regras_aprovacao=[
                {"acao": "publicar", "aprovadores": ["auditor"], "quorum": 0}]),
            conselho_minimo(propostas=[{"acao": "publicar",
                                        "proponente": "Ninguém"}]),
            conselho_minimo(propostas=[{"acao": "publicar", "proponente": "Ada",
                                        "aprovacoes": ["Ninguém"]}]),
            "não é objeto",
        ]
        for caso in casos:
            with self.assertRaises(ValueError, msg=repr(caso)):
                validar(caso)

    def test_vazio_vira_demo_sem_mutar_original(self):
        copia = copy.deepcopy(CONSELHO_DEMO)
        auditar({})
        self.assertEqual(CONSELHO_DEMO, copia)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, rota, dados):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{rota}",
            data=json.dumps(dados).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["status"], "ok")
        self.assertEqual(dados["agente"], "ara938")
        self.assertEqual(dados["nome"], "Governança de Agentes")
        self.assertEqual(dados["porta"], 9380)
        self.assertTrue(dados["simulacao"])

    def test_pagina_sala_de_conselho_rotulada(self):
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Sala de Conselho", html)
        self.assertIn("Simulação rotulada", html)
        self.assertIn("127.0.0.1:9380", html)

    def test_demo_e_auditar(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["resumo"]["n_conflitos"], 5)

        status, dados = self._post("/api/auditar", conselho_minimo())
        self.assertEqual(status, 200)
        self.assertEqual(dados["conflitos"], [])
        self.assertIn("Simulação rotulada", dados["aviso"])

    def test_auditar_invalido_400_e_rota_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/auditar", {"papeis": []})
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
