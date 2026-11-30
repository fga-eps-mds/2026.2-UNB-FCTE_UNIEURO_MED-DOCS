import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import uso_de_ia  # noqa: E402
from src.config import RAW_DATA_DIR  # noqa: E402
from src.data_layer import get_uso_de_ia_data  # noqa: E402


def _saida(decisao="aceita", frente="analise_r2", area="metricas", saida="texto"):
    return {"decisao": decisao, "frente": frente, "area": area, "saida": saida}


class ValidasTest(unittest.TestCase):
    def test_descarta_decisao_desconhecida_linha_sem_texto_e_o_que_nao_e_dicionario(self):
        saidas = [_saida(), _saida(decisao="talvez"), _saida(saida=""), "linha solta", None]

        self.assertEqual(uso_de_ia.validas(saidas), [_saida()])

    def test_sem_lista_volta_vazio(self):
        self.assertEqual(uso_de_ia.validas(None), [])
        self.assertEqual(uso_de_ia.validas({"saidas": []}), [])


class ContagemTest(unittest.TestCase):
    def test_conta_cada_decisao_com_zero_para_a_que_nao_aparece(self):
        contagem = uso_de_ia.contar_por_decisao([_saida(), _saida(), _saida("rejeitada")])

        self.assertEqual(contagem, {"aceita": 2, "rejeitada": 1, "rejeitada_na_revisao": 0, "corrigida": 0})

    def test_separa_por_frente_na_ordem_conhecida_e_poe_a_frente_nova_no_fim(self):
        saidas = [_saida(frente="desenvolvimento"), _saida(frente="outra"), _saida(frente="analise_r2")]

        por_frente = uso_de_ia.contar_por_frente(saidas)

        self.assertEqual(list(por_frente), ["analise_r2", "desenvolvimento", "outra"])
        self.assertEqual(por_frente["outra"]["aceita"], 1)

    def test_taxa_de_rejeicao_conta_tudo_que_nao_foi_aceito_como_veio(self):
        contagem = {"aceita": 1, "rejeitada": 1, "rejeitada_na_revisao": 1, "corrigida": 1}

        self.assertEqual(uso_de_ia.taxa_de_rejeicao(contagem), 0.75)

    def test_sem_saidas_a_taxa_nao_e_medida(self):
        self.assertIsNone(uso_de_ia.taxa_de_rejeicao(uso_de_ia.contar_por_decisao([])))


class FiltroTest(unittest.TestCase):
    def setUp(self):
        self.saidas = [
            _saida("aceita", "analise_r2", "metricas"),
            _saida("rejeitada", "analise_r3", "decisoes"),
            _saida("rejeitada", "desenvolvimento", "codigo"),
        ]

    def test_sem_filtro_mostra_tudo(self):
        self.assertEqual(uso_de_ia.filtrar(self.saidas), self.saidas)

    def test_combina_os_filtros(self):
        self.assertEqual(uso_de_ia.filtrar(self.saidas, decisao="rejeitada", area="codigo"), [self.saidas[2]])
        self.assertEqual(uso_de_ia.filtrar(self.saidas, frente="analise_r2", decisao="rejeitada"), [])


class RastroTest(unittest.TestCase):
    def test_calcula_a_parte_de_commits_e_prs_com_a_marca(self):
        linhas = uso_de_ia.rastro({
            "APP": {"commits": 400, "commits_com_coautoria_ia": 4, "prs": 100, "prs_com_marca_ia": 1}
        })

        self.assertEqual(linhas[0]["repo"], "APP")
        self.assertAlmostEqual(linhas[0]["parte_commits"], 0.01)
        self.assertAlmostEqual(linhas[0]["parte_prs"], 0.01)

    def test_contagem_ausente_ou_total_zero_fica_sem_percentual(self):
        linhas = uso_de_ia.rastro({"DOCS": {"commits": 0, "commits_com_coautoria_ia": 0}, "IA": "sem dados"})

        self.assertEqual(len(linhas), 1)
        self.assertIsNone(linhas[0]["parte_commits"])
        self.assertIsNone(linhas[0]["parte_prs"])

    def test_sem_dados_volta_vazio(self):
        self.assertEqual(uso_de_ia.rastro(None), [])


class DadosTest(unittest.TestCase):
    def test_sem_o_arquivo_as_listas_voltam_vazias(self):
        with tempfile.TemporaryDirectory() as pasta:
            self.assertEqual(get_uso_de_ia_data(pasta), {"atualizado_em": None, "saidas": [], "rastro": []})

    def test_arquivo_que_nao_e_objeto_volta_vazio(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, "uso_de_ia.json"), "w", encoding="utf-8") as f:
                json.dump([1, 2], f)

            self.assertEqual(get_uso_de_ia_data(pasta)["saidas"], [])

    def test_o_arquivo_da_equipe_tem_as_17_saidas_validas(self):
        dados = get_uso_de_ia_data(RAW_DATA_DIR)

        self.assertEqual(len(dados["saidas"]), 17)
        self.assertEqual(
            uso_de_ia.contar_por_decisao(dados["saidas"]),
            {"aceita": 3, "rejeitada": 9, "rejeitada_na_revisao": 2, "corrigida": 3},
        )
        self.assertEqual({l["repo"] for l in dados["rastro"]}, {"APP", "DOCS"})

    def test_o_arquivo_da_equipe_so_usa_frentes_e_areas_conhecidas(self):
        saidas = get_uso_de_ia_data(RAW_DATA_DIR)["saidas"]

        self.assertTrue({s["frente"] for s in saidas} <= set(uso_de_ia.ROTULOS_FRENTE))
        self.assertTrue({s["area"] for s in saidas} <= set(uso_de_ia.ROTULOS_AREA))
        self.assertTrue(all(s.get("conferencia") and s.get("fonte") for s in saidas))


if __name__ == "__main__":
    unittest.main()
