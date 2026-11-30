import os
import re
import sys
import unittest
from datetime import date
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import data_layer, pagina_semestre  # noqa: E402

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "docs")
PAGINA = os.path.join(DOCS, "metricas", "planejado-x-realizado.md")


class PaginaSemestreTest(unittest.TestCase):
    """A página do site com os dados de analytics-raw-data."""

    @classmethod
    def setUpClass(cls):
        with open(PAGINA, encoding="utf-8") as arquivo:
            cls.original = arquivo.read()
        cls.blocos = pagina_semestre.blocos(date(2026, 12, 1))
        cls.pagina = pagina_semestre.preencher(cls.original, cls.blocos)

    def test_todo_marcador_da_pagina_tem_um_bloco(self):
        marcadores = set(re.findall(r"<!-- gerado:(\w+) -->", self.original))

        self.assertEqual(marcadores, set(pagina_semestre.NOMES))
        self.assertEqual(set(self.blocos), set(pagina_semestre.NOMES))
        self.assertNotIn("<!-- gerado:", self.pagina)

    def test_os_links_das_fontes_existem(self):
        for destino in re.findall(r"\]\(([^)#]+\.md)", "\n".join(self.blocos.values())):
            self.assertTrue(os.path.exists(os.path.join(DOCS, "metricas", destino)), destino)

    def test_traz_as_releases_do_semestre_e_o_total(self):
        for nome in ("custo", "escopo"):
            for rotulo in ("| R1 |", "| R2 |", "| R3 |", "**Semestre**"):
                self.assertIn(rotulo, self.blocos[nome], nome)

    def test_sem_dados_do_zenhub_nao_mostra_numero_de_exemplo(self):
        with mock.patch.object(data_layer, "get_zenhub_sprints_data", return_value=([], True)):
            blocos = pagina_semestre.blocos()

        self.assertEqual(set(blocos.values()), {"Sem os dados do ZenHub nesta montagem do site."})


class FormatosTest(unittest.TestCase):
    def test_valores_em_portugues(self):
        self.assertEqual(pagina_semestre._reais(62746.77), "R$ 62.746,77")
        self.assertEqual(pagina_semestre._indice(0.84), "0,84")
        self.assertEqual(pagina_semestre._lista(["R1", "R2", "R3"]), "R1, R2 e R3")

    def test_fonte_com_complemento_liga_so_o_nome(self):
        self.assertEqual(pagina_semestre._fonte("Plano de Custos, seção 6"),
                         "[Plano de Custos](../processo/plano_de_custos.md), seção 6")
        self.assertEqual(pagina_semestre._fonte("Aba Agile EVM e Velocity"), "Aba Agile EVM e Velocity")

    def test_marcador_desconhecido_fica_como_esta(self):
        self.assertEqual(pagina_semestre.preencher("<!-- gerado:outro -->", {}), "<!-- gerado:outro -->")


if __name__ == "__main__":
    unittest.main()
