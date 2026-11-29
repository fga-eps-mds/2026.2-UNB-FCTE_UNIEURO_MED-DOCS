import json
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import data_layer, semestre, templates  # noqa: E402

HOJE = date(2026, 11, 29)


def _issue(id_, estimativa, fechada_em=None):
    return {"id": id_, "numero": id_, "estimativa": estimativa,
            "fechada": fechada_em is not None, "fechada_em": fechada_em, "coluna": None}


def _sprint(nome, inicio, fim, issues, aguardando=()):
    return {
        "name": nome, "start_at": f"{inicio}T03:59:00Z", "end_at": f"{fim}T02:59:00Z",
        "total_points": float(sum(i["estimativa"] or 0 for i in issues)),
        "issues": issues, "issues_total": len(issues),
        "aguardando_issues": [{"id": i} for i in aguardando],
    }


def _sprints():
    # A história 1 é cotada na Sprint 1 e aceita em novembro; a 3 espera o aceite; a 4 está aberta.
    return [
        _sprint("Sprint 1", "2026-09-14", "2026-09-28", [_issue(1, 5, "2026-11-11T01:00:00Z")]),
        _sprint("Sprint 2", "2026-09-28", "2026-10-12", [_issue(2, 3, "2026-10-05T12:00:00Z")]),
        _sprint("Sprint 5", "2026-11-09", "2026-11-23",
                [_issue(3, 8), _issue(4, 13)], aguardando=(3,)),
        _sprint("Sprint 6", "2026-11-23", "2026-12-07", [_issue(4, 13)]),
    ]


def _evm(id_, status="Concluída", pv=100.0, ev=100.0, prp=10.0, aceito=10.0, aguardando=0.0):
    return {"id": id_, "status": status, "bac": 100.0, "pv": pv, "ev": ev, "ac": pv,
            "prp": prp, "rpc_aceito": aceito, "rpc_aguardando": aguardando}


class CustoTest(unittest.TestCase):
    def test_soma_as_releases_do_semestre_e_deixa_a_final_de_fora(self):
        total = semestre.custo([_evm("R1"), _evm("R2"), _evm("R3", "Em andamento", ev=10.0), _evm("RF")])["total"]

        self.assertEqual((total["bac"], total["pv"], total["ev"], total["ac"]), (300.0, 300.0, 210.0, 300.0))
        self.assertEqual((total["spi"], total["cpi"], total["sv"]), (0.7, 0.7, -90.0))

    def test_release_sem_ev_deixa_o_total_sem_indice(self):
        total = semestre.custo([_evm("R1"), _evm("R2", ev=None)])["total"]

        self.assertIsNone(total["ev"])
        self.assertIsNone(total["spi"])
        self.assertEqual(total["pv"], 200.0)

    def test_release_futura_nao_entra(self):
        self.assertIsNone(semestre.custo([_evm("R1", "Futura")])["total"])


class HistoriasTest(unittest.TestCase):
    def test_cada_historia_fica_na_sprint_em_que_foi_cotada(self):
        lista = {h["numero"]: h for h in semestre.historias(_sprints())}

        self.assertEqual(len(lista), 4)
        self.assertEqual((lista[1]["release"], lista[2]["release"], lista[4]["release"]), ("R1", "R2", "R3"))
        self.assertTrue(lista[3]["em_aceitacao"])
        self.assertFalse(lista[4]["aceita"])
        # 11/11 à 01:00 UTC ainda é 10/11 em Brasília.
        self.assertEqual(lista[1]["aceita_em"], date(2026, 11, 10))

    def test_sem_o_estado_das_issues_nao_conta_historia(self):
        sprints = _sprints()
        del sprints[0]["issues"][0]["fechada"]

        self.assertIsNone(semestre.historias(sprints))

    def test_lista_incompleta_nao_conta_historia(self):
        sprints = _sprints()
        sprints[0]["issues_total"] = 5

        self.assertIsNone(semestre.historias(sprints))


class EscopoTest(unittest.TestCase):
    def test_conta_historias_e_pontos_por_release_e_no_total(self):
        releases = [_evm("R1", prp=5.0, aceito=5.0), _evm("R2", prp=3.0, aceito=3.0),
                    _evm("R3", "Em andamento", prp=21.0, aceito=0.0, aguardando=8.0)]

        resultado = semestre.escopo(releases, semestre.historias(_sprints()))

        r3 = resultado["linhas"][2]
        self.assertEqual((r3["historias_planejadas"], r3["historias_aceitas"],
                          r3["historias_em_aceitacao"], r3["historias_nao_concluidas"]), (2, 0, 1, 1))
        self.assertEqual(r3["pontos_nao_concluidos"], 13.0)
        self.assertEqual(resultado["total"]["historias_planejadas"], 4)
        self.assertEqual(resultado["total"]["pontos_planejados"], 29.0)

    def test_sem_historias_os_pontos_continuam_e_as_historias_ficam_sem_valor(self):
        resultado = semestre.escopo([_evm("R1")], None)

        self.assertIsNone(resultado["total"]["historias_planejadas"])
        self.assertEqual(resultado["total"]["pontos_planejados"], 10.0)


class TempoTest(unittest.TestCase):
    PUBLICACOES = {"v1.0.0": "2026-09-28T04:40:16Z", "v2.0.0": "2026-10-29T12:00:00Z"}

    def test_release_no_prazo_atrasada_e_sem_tag(self):
        linhas = semestre.datas_das_releases(self.PUBLICACOES, semestre.historias(_sprints()), HOJE)

        self.assertEqual([x["situacao"] for x in linhas], ["No prazo", "Atrasada 3 dias", "Sem tag publicada"])
        self.assertEqual(linhas[0]["aceite_completo"], date(2026, 11, 10))
        self.assertEqual(linhas[0]["aceite_dias_depois"], 43)
        # A R3 tem história sem aceite: não há data de aceite completo.
        self.assertIsNone(linhas[2]["aceite_completo"])

    def test_tag_nao_publicada_depois_da_data_conta_o_atraso(self):
        linhas = semestre.datas_das_releases(self.PUBLICACOES, None, date(2026, 12, 2))

        self.assertEqual(linhas[2]["situacao"], "Não publicada, 2 dias de atraso")

    def test_sem_o_arquivo_de_releases_a_publicacao_nao_e_medida(self):
        linhas = semestre.datas_das_releases(None, None, HOJE)

        self.assertEqual({x["situacao"] for x in linhas}, {"Não medida"})

    def test_sprints_mostram_o_aceite_depois_do_fim(self):
        linhas = {x["sprint"]: x for x in semestre.datas_das_sprints(_sprints(), semestre.historias(_sprints()), HOJE)}

        # As datas do ZenHub terminam às 02:59 UTC: o fim é o dia anterior em Brasília.
        self.assertEqual(linhas["Sprint 1"]["fim"], date(2026, 9, 27))
        self.assertEqual(linhas["Sprint 1"]["dias_depois_do_fim"], 44)
        self.assertEqual(linhas["Sprint 2"]["situacao"], "No prazo")
        self.assertEqual(linhas["Sprint 5"]["situacao"], "Sem aceite há 7 dias")
        self.assertTrue(linhas["Sprint 6"]["situacao"].startswith("Sem história nova"))

    def test_sprint_sem_pontos_ou_futura_fica_de_fora(self):
        sprints = [_sprint("Preparação", "2026-08-17", "2026-08-31", []),
                   _sprint("Futura", "2026-12-07", "2026-12-21", [_issue(9, 3)])]

        self.assertEqual(semestre.datas_das_sprints(sprints, None, HOJE), [])


class QualidadeTest(unittest.TestCase):
    def test_compara_com_as_metas_e_nao_trata_falta_de_dado_como_zero(self):
        marcos = {"R1": {"versao": "v1.0.0", "agregacao": {"Q": {"valor": 0.75, "parcial": True}}},
                  "R2": {"versao": "v2.0.0", "agregacao": {"Q": {"valor": 0.9, "parcial": False}}},
                  "R3": None}

        linhas = semestre.qualidade_por_release(marcos, {"v1.0.0": 86.0, "v2.0.0": 84.0}, "APP")

        self.assertEqual([x["q_atende"] for x in linhas], [False, True, None])
        self.assertEqual([x["cobertura_atende"] for x in linhas], [True, False, None])
        self.assertIsNone(linhas[2]["cobertura"])


class TabelasTest(unittest.TestCase):
    def test_escopo_sai_em_uma_tabela_de_historias_e_outra_de_pontos(self):
        escopo = semestre.escopo([_evm("R1", prp=5.0, aceito=5.0)], semestre.historias(_sprints()))

        historias = templates.tabela_escopo_semestre(escopo, "historias")
        pontos = templates.tabela_escopo_semestre(escopo, "pontos")

        self.assertEqual(list(historias["Release"]), ["R1", "Semestre"])
        self.assertEqual(historias["Planejadas"][0], "1")
        self.assertEqual(pontos["Planejados"][0], "5")

    def test_sprint_mostra_periodo_planejado_e_aceitas(self):
        linhas = semestre.datas_das_sprints(_sprints(), semestre.historias(_sprints()), HOJE)

        tabela = templates.tabela_datas_sprints(linhas)

        self.assertEqual(tabela["Planejado"][0], "14/09 a 27/09")
        self.assertEqual(tabela["Aceitas"][0], "1 de 1")


class DadosDoSemestreTest(unittest.TestCase):
    def test_pasta_vazia_nao_inventa_dado(self):
        with tempfile.TemporaryDirectory() as pasta:
            dados = data_layer.get_semestre_data(pasta)

        self.assertIsNone(dados["publicacoes"])
        self.assertEqual(dados["qualidade"], {"APP": [], "IA": []})
        self.assertEqual(dados["desvios"], [])

    def test_arquivo_de_desvios_malformado_volta_vazio(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, "desvios_semestre.json"), "w", encoding="utf-8") as arquivo:
                json.dump({"desvios": "texto"}, arquivo)

            self.assertEqual(data_layer.get_semestre_data(pasta)["desvios"], [])


if __name__ == "__main__":
    unittest.main()
