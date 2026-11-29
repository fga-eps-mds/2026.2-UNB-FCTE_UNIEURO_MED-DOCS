"""
Apresentação do Canvas Analytics (src/canvas.py) em HTML, para a aba do dashboard.

Uma legenda com os blocos do canvas e as perguntas-guia do artigo, um cartão por questão-chave com os
blocos rotulados e, no fim, o bloco de implementação do analytics (as tarefas).

O HTML sai numa linha só: o `st.markdown` trataria uma linha indentada como bloco de código. Todo
texto passa por `html.escape`, e o cifrão vira entidade, porque o Streamlit o leria como fórmula. As
cores de texto herdam o tema (claro ou escuro); só as faixas têm cor própria.
"""

import html
from typing import Any, Dict, List, Tuple

from .canvas import ADEQUADO, ATENCAO, BLOCOS, CRITICO, NAO_MEDIDA
from .config import THEME_COLORS

COR_DA_FAIXA = {
    ADEQUADO: THEME_COLORS["secondary"],
    ATENCAO: THEME_COLORS["warning"],
    CRITICO: THEME_COLORS["danger"],
    NAO_MEDIDA: "#94A3B8",
}

# Índices dos blocos em BLOCOS.
QUESTOES_CHAVE, FONTES, COLETA, ACHADOS, LIMIARES, IMPLEMENTACAO, METAS = range(7)

ESTILO = (
    "<style>"
    ".sac-legenda{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:6px 0 14px}"
    ".sac-legenda div{border:1px dashed rgba(128,128,128,.45);border-radius:8px;padding:6px 9px;font-size:.8rem}"
    ".sac-legenda b{display:block}"
    ".sac-legenda i{opacity:.75}"
    ".sac-cartao{border:1px solid rgba(128,128,128,.35);border-top-width:5px;border-radius:12px;"
    "padding:12px 14px;margin:0 0 12px;background:rgba(128,128,128,.06);color:inherit;font-size:.88rem;"
    "line-height:1.45}"
    ".sac-topo{display:flex;justify-content:space-between;align-items:center;gap:8px}"
    ".sac-area{font-size:.76rem;text-transform:uppercase;letter-spacing:.05em;opacity:.8}"
    ".sac-questao{display:block;font-size:1.02rem;font-weight:700;margin:2px 0 10px}"
    ".sac-bloco{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.04em;opacity:.7;"
    "margin-bottom:3px}"
    ".sac-achados{border-radius:8px;background:rgba(128,128,128,.08);padding:8px 10px;margin-bottom:10px}"
    ".sac-grade{display:grid;grid-template-columns:1fr 1fr;gap:10px 16px}"
    ".sac-grade ul{margin:0;padding-left:16px}.sac-grade li{margin:1px 0}"
    ".sac-faixa{display:inline-block;border-radius:999px;padding:1px 10px;font-size:.75rem;font-weight:700;"
    "color:#0F172A}"
    ".sac-serie{margin-bottom:6px}.sac-nome{font-weight:600;margin-right:6px}"
    ".sac-ponto{display:inline-block;border-left:5px solid;border-radius:4px;padding:0 7px;margin:2px 4px 2px 0;"
    "background:rgba(128,128,128,.14);font-variant-numeric:tabular-nums}"
    ".sac-extra{display:block;font-size:.78rem;opacity:.8}"
    ".sac-leitura{margin-top:6px;font-style:italic}"
    ".sac-origem{font-size:.76rem;opacity:.75}"
    ".sac-tarefas{display:grid;grid-template-columns:1fr 1fr;gap:10px}"
    ".sac-tarefas>div{border:1px solid rgba(128,128,128,.35);border-radius:10px;padding:10px 12px;"
    "background:rgba(128,128,128,.06);font-size:.86rem}"
    ".sac-tarefas ul{margin:0;padding-left:16px}"
    ".sac-coluna{font-weight:700;font-size:.92rem;margin-bottom:6px}"
    ".sac-titulo{font-weight:700;font-size:1.35rem;line-height:1.3;margin:14px 0 6px;color:inherit}"
    ".sac-subtitulo{font-weight:700;font-size:1.1rem;margin:22px 0 6px;color:inherit}"
    ".sac-resumo{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0 12px}"
    ".sac-resumo>div{border:1px solid rgba(128,128,128,.35);border-left-width:6px;border-radius:10px;"
    "padding:8px 12px;background:rgba(128,128,128,.06)}"
    ".sac-resumo b{display:block;font-size:1.5rem;line-height:1.2}.sac-resumo span{font-size:.8rem;opacity:.8}"
    "@media (max-width:640px){.sac-grade,.sac-tarefas,.sac-legenda,.sac-resumo{grid-template-columns:1fr}}"
    "</style>"
)


def _texto(valor: Any) -> str:
    return html.escape(str(valor)).replace("$", "&#36;")


def _cor(faixa: str) -> str:
    return COR_DA_FAIXA.get(faixa, COR_DA_FAIXA[NAO_MEDIDA])


def _faixa(faixa: str) -> str:
    return f'<span class="sac-faixa" style="background:{_cor(faixa)}">{_texto(faixa)}</span>'


def _nome(indice: int) -> str:
    return BLOCOS[indice][0]


def _lista(itens: List[str]) -> str:
    return "<ul>" + "".join(f"<li>{item}</li>" for item in itens) + "</ul>"


def _serie(serie: Dict[str, Any]) -> str:
    pontos, extras = [], []
    for ponto in serie["pontos"]:
        pontos.append(
            f'<span class="sac-ponto" style="border-left-color:{_cor(ponto["faixa"])}" '
            f'title="{_texto(ponto["faixa"])}">{_texto(ponto["release"])} <b>{_texto(ponto["texto"])}</b></span>'
        )
        if ponto.get("extra"):
            extras.append(f'<span class="sac-extra">{_texto(ponto["release"])}: {_texto(ponto["extra"])}</span>')
    return (f'<div class="sac-serie"><span class="sac-nome">{_texto(serie["nome"])}</span>'
            f'{"".join(pontos)}{"".join(extras)}</div>')


def _meta(rotulo: str, texto: str, link: Any) -> str:
    referencia = (f'<a href="{_texto(link)}" target="_blank">{_texto(rotulo)}</a>' if link
                  else f"<b>{_texto(rotulo)}</b>")
    return f"{referencia}: {_texto(texto)}"


def _bloco(indice: int, conteudo: str) -> str:
    return f'<div><span class="sac-bloco">{_texto(_nome(indice))}</span>{conteudo}</div>'


def _cartao(questao: Dict[str, Any]) -> str:
    limiar = questao["limiar"]
    achados = ("".join(_serie(s) for s in questao["series"])
               + f'<div class="sac-leitura">{_texto(questao["leitura"])}</div>')
    grade = "".join([
        _bloco(FONTES, _lista([_texto(f) for f in questao["fontes"]])),
        _bloco(COLETA, _texto(questao["coleta"])),
        _bloco(METAS, _lista([_meta(*meta) for meta in questao["metas"]])),
        _bloco(LIMIARES, f'<div><b>Mínimo:</b> {_texto(limiar["minimo"])}</div>'
                         f'<div><b>Meta:</b> {_texto(limiar["meta"])}</div>'
                         f'<div class="sac-origem">{_texto(limiar["origem"])}</div>'),
    ])
    return (
        f'<div class="sac-cartao" style="border-top-color:{_cor(questao["situacao"])}">'
        f'<div class="sac-topo"><span class="sac-area">{_texto(questao["area"])}</span>'
        f'{_faixa(questao["situacao"])}</div>'
        f'<span class="sac-bloco">{_texto(_nome(QUESTOES_CHAVE))}</span>'
        f'<span class="sac-questao">{_texto(questao["questao"])}</span>'
        f'<div class="sac-achados"><span class="sac-bloco">{_texto(_nome(ACHADOS))}</span>{achados}</div>'
        f'<div class="sac-grade">{grade}</div>'
        "</div>"
    )


def html_do_canvas(questoes: List[Dict[str, Any]]) -> str:
    """A legenda dos blocos do canvas e um cartão por questão-chave, com os blocos rotulados."""
    blocos_dos_cartoes = (QUESTOES_CHAVE, FONTES, COLETA, ACHADOS, METAS, LIMIARES)
    legenda = "".join(
        f"<div><b>{_texto(BLOCOS[i][0])} <i>({_texto(BLOCOS[i][1])})</i></b>{_texto(BLOCOS[i][2])}</div>"
        for i in blocos_dos_cartoes
    )
    cartoes = "".join(_cartao(q) for q in questoes)
    return f'{ESTILO}<div class="sac-legenda">{legenda}</div>{cartoes}'


def html_das_tarefas(tarefas: Dict[str, List[Tuple[str, str]]]) -> str:
    """O bloco de implementação do analytics: a fazer, em andamento, feito e impedimentos."""
    colunas = "".join(
        f'<div><div class="sac-coluna">{_texto(coluna)}</div>'
        + _lista([f"<b>{_texto(ref)}</b>: {_texto(texto)}" for ref, texto in itens])
        + "</div>"
        for coluna, itens in tarefas.items()
    )
    return f'{ESTILO}<div class="sac-tarefas">{colunas}</div>'


def html_do_titulo(texto: str, subtitulo: bool = False) -> str:
    """Título da aba com a cor do tema, claro ou escuro (o estilo global do painel fixa a dos títulos)."""
    classe = "sac-subtitulo" if subtitulo else "sac-titulo"
    return f'{ESTILO}<div class="{classe}">{_texto(texto)}</div>'


def html_do_resumo(contagem: Dict[str, int], total: int) -> str:
    """Quantas questões estão em cada faixa na última medida."""
    caixas = "".join(
        f'<div style="border-left-color:{COR_DA_FAIXA[faixa]}"><b>{contagem.get(faixa, 0)} de {total}</b>'
        f"<span>{_texto(faixa)}</span></div>"
        for faixa in (ADEQUADO, ATENCAO, CRITICO, NAO_MEDIDA)
    )
    return f'{ESTILO}<div class="sac-resumo">{caixas}</div>'
