import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from streamlit.testing.v1 import AppTest  # noqa: E402

DASHBOARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dashboard.py")


def _textos(app):
    return " ".join([m.value for m in app.markdown] + [c.value for c in app.caption])


class AbaUsoDeIaTest(unittest.TestCase):
    """Renderiza o painel com os dados de analytics-raw-data e olha a aba da retrospectiva de IA (#143)."""

    @classmethod
    def setUpClass(cls):
        cls.app = AppTest.from_file(DASHBOARD, default_timeout=120)
        cls.app.run()
        cls.textos = _textos(cls.app)

    def test_a_aba_abre_sem_erro(self):
        self.assertEqual([e.value for e in self.app.exception], [])
        self.assertIn("Uso de IA", [t.label for t in self.app.tabs])

    def test_mostra_o_total_e_cada_decisao(self):
        self.assertIn("Retrospectiva do Uso de IA", self.textos)
        for rotulo in ("Saídas registradas", "Aceita", "Rejeitada na revisão", "Corrigida"):
            self.assertIn(rotulo, self.textos)

    def test_cada_saida_vira_um_cartao_com_a_fonte(self):
        cartoes = [m.value for m in self.app.markdown if "**Saída da IA:**" in m.value]

        self.assertEqual(len(cartoes), 17)
        self.assertIn("Fonte: docs/metricas/decisoes-gerenciais-r3.md", self.textos)

    def test_sem_pedido_registrado_o_cartao_diz_isso(self):
        self.assertIn("**Pedido:** não registrado", self.textos)
        self.assertIn('**Pedido:** "Rode a formatação"', self.textos)

    def test_o_cifrao_do_eac_nao_vira_formula(self):
        self.assertIn("R\\$ 262.877,30", self.textos)

    def test_o_filtro_de_decisao_mostra_so_as_corrigidas(self):
        app = AppTest.from_file(DASHBOARD, default_timeout=120)
        app.run()
        app.selectbox(key="ia_decisao").select("Corrigida").run()

        cartoes = [m.value for m in app.markdown if "**Saída da IA:**" in m.value]
        self.assertEqual(len(cartoes), 3)
        self.assertTrue(all("Corrigida" in c for c in cartoes))

    def test_avisa_que_o_rastro_formal_subestima_o_uso(self):
        avisos = " ".join(i.value for i in self.app.info)

        self.assertIn("O rastro formal subestima o uso", avisos)


if __name__ == "__main__":
    unittest.main()
