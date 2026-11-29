"""
Testes do Canvas Analytics do DA-R3 (src/canvas.py e src/canvas_html.py).

Uso, a partir da pasta dashboard/:
    python3 -m unittest discover tests
"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import canvas  # noqa: E402
from src.config import RELEASES_DO_SEMESTRE  # noqa: E402
from src.canvas_html import html_das_tarefas, html_do_canvas, html_do_resumo  # noqa: E402
from src.qualidade import BRASILIA  # noqa: E402


def linha_evm(release, aceitas, entregues=None):
    entregues = aceitas if entregues is None else entregues
    return {
        "id": release,
        "aceitas": {"apc": aceitas, "spi": aceitas, "cpi": aceitas},
        "entregues": {"apc": entregues, "spi": entregues, "cpi": entregues},
    }


def avaliacao(versao, q, parcial=False, momento=None):
    return {"versao": versao, "momento": momento or datetime(2026, 9, 28, 1, 0, tzinfo=BRASILIA),
            "agregacao": {"Q": {"valor": q, "parcial": parcial}}}


def caracteristica(release, seguranca=1.0, confiabilidade=1.0, cobertura=95.0):
    return {"release": release, "caracteristicas": [
        {"chave": "seguranca", "valor": seguranca},
        {"chave": "confiabilidade", "valor": confiabilidade},
        {"chave": "testabilidade", "valor": cobertura},
    ]}


def revisao(release, data, riscos):
    return {"release": release, "data": data,
            "riscos": {r: {"probabilidade": p, "impacto": i} for r, (p, i) in riscos.items()}}


COMPARACAO = [linha_evm("R1", 1.0), linha_evm("R2", 1.0), linha_evm("R3", 0.05, 0.42)]
V1 = avaliacao("v1.0.0", 0.91, parcial=True, momento=datetime(2026, 9, 28, 1, 40, tzinfo=BRASILIA))
V2 = avaliacao("v2.0.0", 0.96, momento=datetime(2026, 10, 26, 2, 10, tzinfo=BRASILIA))
V3 = avaliacao("v2.1.27", 0.95, momento=datetime(2026, 11, 28, 23, 0, tzinfo=BRASILIA))
QRAPIDS = {
    "produto": {
        "APP": {"avaliacoes": [V1, V2, V3], "marcos": {"R1": V1, "R2": V2, "R3": V3}},
        "IA": {"avaliacoes": [], "marcos": {"R1": None, "R2": avaliacao("v2.0.0", 0.90, parcial=True)}},
    },
    "processo": {
        "R1": {"P": 0.98, "parcial": False, "indicadores": {"P1": 0.94}},
        "R2": {"P": 0.89, "parcial": False, "indicadores": {"P1": 0.99}},
        "R3": {"P": 0.69, "parcial": False, "indicadores": {"P1": 0.97}},
    },
    "comparativo": {
        "R1": {"planejados_por_sprint": 21.0, "velocidade": 21.0},
        "R2": {"planejados_por_sprint": 50.5, "velocidade": 20.0},
        "R3": {"planejados_por_sprint": 136.5, "velocidade": 4.0},
    },
}
CARACTERISTICAS = {
    "APP": [caracteristica("R1", cobertura=None), caracteristica("R2", cobertura=98.3),
            caracteristica("R3", cobertura=85.0)],
    "IA": [caracteristica("R1"), caracteristica("R2", seguranca=3.0, confiabilidade=3.0),
           caracteristica("R3", cobertura=70.0)],
}
COBERTURAS = {"APP": {"v1.0.0": 96.0, "v2.0.0": 98.3, "v2.1.27": 85.0}, "IA": {"v2.0.0": 70.0}}
RISCOS = {"revisoes": [
    revisao("R3", "2026-11-08", {"R01": (3, 5), "R06": (5, 4), "R11": (5, 4), "R12": (3, 3)}),
    revisao("R3", "2026-11-01", {"R01": (3, 5), "R06": (2, 3)}),
    revisao("R2", "2026-10-25", {"R01": (3, 4), "R11": (4, 4)}),
]}


def montar(comparacao=COMPARACAO, qrapids=QRAPIDS, caracteristicas=CARACTERISTICAS, riscos=RISCOS,
           coberturas=COBERTURAS):
    return {q["id"]: q for q in canvas.montar(comparacao, qrapids, caracteristicas, riscos, coberturas)}


def pontos(questao, serie=0):
    return {p["release"]: p for p in questao["series"][serie]["pontos"]}


class AchadosTest(unittest.TestCase):

    def test_escopo_conta_as_aceitas_e_mostra_as_em_aceitacao_quando_diferem(self):
        escopo = pontos(montar()["escopo"])

        self.assertEqual(escopo["R1"]["texto"], "1,00")
        self.assertIsNone(escopo["R1"]["extra"])
        self.assertEqual(escopo["R3"]["texto"], "0,05")
        self.assertEqual(escopo["R3"]["faixa"], canvas.CRITICO)
        self.assertEqual(escopo["R3"]["extra"], "0,42 com Aceitação PO")

    def test_sem_dado_a_release_aparece_como_nao_medida_e_nunca_como_zero(self):
        escopo = pontos(montar(comparacao=[])["escopo"])

        for release in RELEASES_DO_SEMESTRE:
            self.assertIsNone(escopo[release]["valor"])
            self.assertEqual(escopo[release]["texto"], "n/m")
            self.assertEqual(escopo[release]["faixa"], canvas.NAO_MEDIDA)

    def test_tempo_usa_as_faixas_do_plano_de_custos_e_a_data_da_tag(self):
        tempo = pontos(montar()["tempo"])

        self.assertEqual(tempo["R1"]["faixa"], canvas.ADEQUADO)
        self.assertEqual(tempo["R1"]["extra"], "tag v1.0.0 em 28/09")
        self.assertEqual(tempo["R2"]["extra"], "tag v2.0.0 em 26/10")
        self.assertEqual(tempo["R3"]["extra"], "0,42 com Aceitação PO; tag v3.0.0 ainda não publicada")

    def test_spi_entre_80_e_89_fica_em_atencao(self):
        tempo = pontos(montar(comparacao=[linha_evm("R3", 0.85)])["tempo"])

        self.assertEqual(tempo["R3"]["faixa"], canvas.ATENCAO)

    def test_indice_q_parcial_ganha_asterisco_e_marco_sem_versao_fica_nao_medido(self):
        qualidade = montar()["qualidade"]
        app, ia = pontos(qualidade, 0), pontos(qualidade, 1)

        self.assertEqual(app["R1"]["texto"], "0,91*")
        self.assertEqual(app["R2"]["texto"], "0,96")
        self.assertEqual(app["R3"]["extra"], "versão v2.1.27")
        self.assertEqual(ia["R1"]["faixa"], canvas.NAO_MEDIDA)
        self.assertEqual(ia["R2"]["texto"], "0,90*")
        self.assertEqual(ia["R3"]["texto"], "n/m")

    def test_notas_do_sonarcloud_viram_letra_e_faixa(self):
        seguranca = montar()["seguranca"]
        ia = pontos(seguranca, 1)

        self.assertEqual(ia["R1"]["texto"], "A")
        self.assertEqual(ia["R2"]["texto"], "C")
        self.assertEqual(ia["R2"]["faixa"], canvas.CRITICO)
        self.assertEqual([s["nome"] for s in seguranca["series"]],
                         ["Segurança do APP", "Segurança da IA", "Confiabilidade do APP", "Confiabilidade da IA"])

    def test_cobertura_e_a_da_versao_de_cada_release_contra_a_meta_do_cronograma(self):
        testabilidade = montar()["testabilidade"]
        app, ia = pontos(testabilidade, 0), pontos(testabilidade, 1)

        self.assertEqual(app["R1"]["texto"], "96,0%")
        self.assertEqual(app["R1"]["extra"], "versão v1.0.0")
        self.assertEqual(app["R2"]["texto"], "98,3%")
        self.assertEqual(app["R2"]["faixa"], canvas.ADEQUADO)
        # 85% atinge a meta da R1 e da R2, mas não a de 90% da R3: fica em Atenção (acima dos 80%).
        self.assertEqual(app["R3"]["faixa"], canvas.ATENCAO)
        self.assertEqual(ia["R1"]["faixa"], canvas.NAO_MEDIDA)  # marco sem versão medida
        self.assertEqual(ia["R2"]["faixa"], canvas.CRITICO)

    def test_a_meta_de_cobertura_e_a_mesma_do_planejado_x_realizado(self):
        limiar = {q["id"]: q["limiar"] for q in canvas.QUESTOES}["testabilidade"]

        self.assertEqual(limiar["valores"], (80.0, {"R1": 85.0, "R2": 85.0, "R3": 90.0}))
        cobertura_85 = montar(coberturas={"APP": {"v1.0.0": 85.0, "v2.0.0": 85.0, "v2.1.27": 85.0}})
        faixas = [p["faixa"] for p in cobertura_85["testabilidade"]["series"][0]["pontos"]]
        self.assertEqual(faixas, [canvas.ADEQUADO, canvas.ADEQUADO, canvas.ATENCAO])

    def test_sem_a_cobertura_da_versao_a_release_fica_nao_medida(self):
        testabilidade = montar(coberturas={})["testabilidade"]

        self.assertTrue(all(p["texto"] == "n/m" for s in testabilidade["series"] for p in s["pontos"]))

    def test_processo_mostra_o_pipeline_o_indice_e_o_planejado_contra_a_velocidade(self):
        processo = montar()["processo"]
        p1, p = pontos(processo, 0), pontos(processo, 1)

        self.assertEqual(p1["R2"]["texto"], "0,99")
        self.assertEqual(p["R3"]["faixa"], canvas.ATENCAO)
        self.assertEqual(p["R1"]["extra"], "21 pontos planejados por sprint, 21 aceitos")
        self.assertEqual(p["R3"]["extra"], "136,5 pontos planejados por sprint, 4 aceitos")

    def test_riscos_contam_os_elevados_da_ultima_revisao_de_cada_release(self):
        riscos = pontos(montar()["riscos"])

        self.assertEqual(riscos["R1"]["faixa"], canvas.NAO_MEDIDA)
        self.assertEqual(riscos["R2"]["texto"], "1 elevado")
        self.assertEqual(riscos["R2"]["extra"], "R11 · revisão de 25/10")
        # A revisão de 08/11 é a última da R3; 3 × 3 = 9 é Médio e não entra.
        self.assertEqual(riscos["R3"]["texto"], "3 elevados")
        self.assertEqual(riscos["R3"]["extra"], "R01, R06, R11 · revisão de 08/11")

    def test_release_sem_risco_elevado_fica_adequada(self):
        riscos = pontos(montar(riscos={"revisoes": [revisao("R1", "2026-09-27", {"R01": (2, 5)})]})["riscos"])

        self.assertEqual(riscos["R1"]["texto"], "0 elevados")
        self.assertEqual(riscos["R1"]["faixa"], canvas.ADEQUADO)

    def test_pessoas_aparece_como_nao_medida(self):
        pessoas = montar()["pessoas"]

        self.assertEqual(pessoas["situacao"], canvas.NAO_MEDIDA)
        self.assertTrue(all(p["texto"] == "n/m" for p in pessoas["series"][0]["pontos"]))

    def test_a_situacao_e_a_faixa_da_ultima_medida_da_serie_principal(self):
        questoes = montar()

        self.assertEqual(questoes["escopo"]["situacao"], canvas.CRITICO)
        # No processo, a série principal é o índice P (0,69, Atenção), e não o P1 (0,97).
        self.assertEqual(questoes["processo"]["situacao"], canvas.ATENCAO)
        # Na segurança, é a nota da IA, que é a que variou no semestre.
        self.assertEqual(questoes["seguranca"]["series"][questoes["seguranca"]["destaque"]]["nome"],
                         "Segurança da IA")
        resumo = canvas.resumo(list(questoes.values()))
        self.assertEqual(sum(resumo.values()), len(canvas.QUESTOES))


class ConteudoDoCanvasTest(unittest.TestCase):

    def test_toda_questao_preenche_os_blocos_do_canvas(self):
        for questao in canvas.QUESTOES:
            with self.subTest(questao=questao["id"]):
                self.assertTrue(questao["questao"].endswith("?"))
                self.assertTrue(questao["fontes"])
                self.assertTrue(questao["coleta"])
                self.assertTrue(questao["metas"])
                self.assertTrue(questao["leitura"])
                self.assertTrue(questao["limiar"]["minimo"] and questao["limiar"]["meta"])

    def test_metas_que_sao_decisoes_apontam_para_a_pagina_da_release(self):
        for questao in canvas.QUESTOES:
            for rotulo, _texto, link in questao["metas"]:
                if rotulo.startswith("D-R2"):
                    self.assertEqual(link, canvas.DECISOES_R2)
                elif rotulo.startswith("D-R3"):
                    self.assertEqual(link, canvas.DECISOES_R3)
                else:
                    self.assertIsNone(link)

    def test_limiares_numericos_seguem_os_planos(self):
        limiares = {q["id"]: q["limiar"]["valores"] for q in canvas.QUESTOES}

        self.assertEqual(limiares["tempo"], (0.80, 0.90))
        self.assertEqual(limiares["custo"], (0.80, 0.90))
        self.assertEqual(limiares["qualidade"], (0.60, 0.80))
        self.assertEqual(limiares["testabilidade"][0], 80.0)

    def test_os_blocos_sao_os_sete_da_figura_1_do_artigo(self):
        self.assertEqual([original for _nome, original, _pergunta in canvas.BLOCOS], [
            "Key Issues", "Data Sources", "Data Gathering", "Insights", "Quality Thresholds",
            "Analytics Implementation", "Incremental Goals",
        ])
        self.assertTrue(all(pergunta.endswith("?") for _nome, _original, pergunta in canvas.BLOCOS))

    def test_tarefas_seguem_as_quatro_colunas_da_versao_revisada(self):
        self.assertEqual(list(canvas.TAREFAS), ["A fazer", "Em andamento", "Feito", "Impedimentos"])


class HtmlDoCanvasTest(unittest.TestCase):

    def test_mostra_os_blocos_dos_cartoes_e_as_questoes(self):
        pagina = html_do_canvas(list(montar().values()))

        for nome, original, pergunta in canvas.BLOCOS:
            if original == "Analytics Implementation":
                continue  # fica na seção de tarefas, fora dos cartões
            self.assertIn(nome, pagina)
            self.assertIn(original, pagina)
            self.assertIn(pergunta, pagina)
        for questao in canvas.QUESTOES:
            self.assertIn(questao["questao"], pagina)

    def test_sai_numa_linha_so_para_o_markdown_nao_virar_bloco_de_codigo(self):
        self.assertNotIn("\n", html_do_canvas(list(montar().values())))

    def test_escapa_o_texto_e_o_cifrao(self):
        questao = dict(montar()["custo"], leitura="<script>x</script> R$ 10")

        pagina = html_do_canvas([questao])

        self.assertNotIn("<script>", pagina)
        self.assertIn("&lt;script&gt;", pagina)
        self.assertIn("R&#36; 10", pagina)

    def test_tarefas_e_resumo(self):
        tarefas = html_das_tarefas(canvas.TAREFAS)
        resumo = html_do_resumo({canvas.ADEQUADO: 4, canvas.CRITICO: 3}, 9)

        for coluna in canvas.TAREFAS:
            self.assertIn(coluna, tarefas)
        self.assertIn("4 de 9", resumo)
        self.assertIn("0 de 9", resumo)


class AbaDoCanvasTest(unittest.TestCase):
    """Renderiza o painel de verdade, com os dados de analytics-raw-data, e olha a aba do canvas."""

    @classmethod
    def setUpClass(cls):
        from streamlit.testing.v1 import AppTest

        dashboard = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dashboard.py")
        cls.app = AppTest.from_file(dashboard, default_timeout=120)
        cls.app.run()

    def test_a_aba_abre_sem_erro_e_e_a_primeira(self):
        self.assertEqual([e.value for e in self.app.exception], [])
        self.assertEqual(self.app.tabs[0].label, "Canvas Analytics")

    def test_mostra_as_questoes_e_as_tarefas(self):
        junto = " ".join(m.value for m in self.app.markdown)

        self.assertIn("Canvas Analytics do semestre", junto)
        for questao in canvas.QUESTOES:
            self.assertIn(questao["questao"], junto)
        self.assertIn("Impedimentos", junto)
        self.assertIn("Implementação do analytics (Analytics Implementation)", junto)


if __name__ == "__main__":
    unittest.main()
