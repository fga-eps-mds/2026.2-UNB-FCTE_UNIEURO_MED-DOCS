import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from streamlit.testing.v1 import AppTest  # noqa: E402

DASHBOARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dashboard.py")


class AbaSemestreTest(unittest.TestCase):
    """Renderiza o painel com os dados de analytics-raw-data e olha a aba do planejado × realizado."""

    @classmethod
    def setUpClass(cls):
        cls.app = AppTest.from_file(DASHBOARD, default_timeout=120)
        cls.app.run()
        cls.textos = " ".join([m.value for m in cls.app.markdown] + [c.value for c in cls.app.caption])

    def test_a_aba_abre_sem_erro(self):
        self.assertEqual([e.value for e in self.app.exception], [])

    def test_mostra_as_quatro_dimensoes(self):
        titulos = {m.value for m in self.app.markdown}

        for dimensao in ("Custo", "Tempo", "Escopo", "Qualidade"):
            self.assertIn(f"#### {dimensao}", titulos)

    def test_mostra_as_fontes_das_causas_sem_marca_de_rascunho(self):
        self.assertIn("Fontes: Ata 14", self.textos)
        self.assertNotIn("Rascunho", self.textos)

    def test_o_painel_nao_tem_o_registro_de_parecer(self):
        self.assertNotIn("Parecer", self.textos)
        self.assertEqual([t.label for t in self.app.text_area], [])

    def test_avisa_que_o_spi_em_reais_precisa_do_escopo_ao_lado(self):
        avisos = " ".join(w.value for w in self.app.warning)

        self.assertIn("Leia o SPI junto com o escopo", avisos)


if __name__ == "__main__":
    unittest.main()
