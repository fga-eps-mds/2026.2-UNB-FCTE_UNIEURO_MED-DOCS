"""
Hook do MkDocs (`hooks` no mkdocs.yml): preenche a página do planejado × realizado com os dados
de analytics-raw-data/ a cada montagem do site. O cálculo está em dashboard/src/pagina_semestre.py.
"""

import logging
import os
import sys

PAGINA = "metricas/planejado-x-realizado.md"
_DASHBOARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dashboard")
_log = logging.getLogger("mkdocs.hooks.semestre")


def on_page_markdown(markdown, page, **kwargs):
    if page.file.src_uri != PAGINA:
        return markdown
    if _DASHBOARD not in sys.path:
        sys.path.insert(0, _DASHBOARD)
    try:
        from src import pagina_semestre

        return pagina_semestre.preencher(markdown, pagina_semestre.blocos())
    except Exception:  # um .json malformado não pode impedir a publicação do resto do site
        _log.warning("Falha ao gerar o planejado × realizado", exc_info=True)
        return markdown + "\n\n!!! failure \"Tabelas indisponíveis\"\n    Os dados não puderam ser calculados.\n"
