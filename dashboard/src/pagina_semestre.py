"""
Tabelas e leituras da página "Planejado × realizado do semestre" do site, geradas na montagem do
site (`scripts/hook_mkdocs_semestre.py`) com os mesmos cálculos da aba do dashboard.

A página marca cada trecho com `<!-- gerado:nome -->`, e `blocos` devolve o Markdown de cada
nome. Os pontos entregues das tabelas são os das histórias aceitas; o modo com Aceitação PO
aparece ao lado no custo. Este módulo não depende do Streamlit.
"""

import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from . import data_layer, semestre
from .config import FUSO_BRASILIA, MODO_ACEITAS, MODO_ENTREGUES, RELEASES, RELEASES_DO_SEMESTRE
from .metrics import classificar_indice, compute_release_evm

NOMES = (
    "coleta", "custo", "desvios_custo", "tempo_releases", "tempo_sprints", "tempo_leitura",
    "desvios_tempo", "escopo", "desvios_escopo", "qualidade", "desvios_qualidade",
)
_MARCADOR = re.compile(r"<!-- gerado:(\w+) -->")

# Rótulo de cada fonte em desvios_semestre.json -> página do site. Fonte fora daqui sai sem link.
_PAGINAS = {
    "Ata 08": "../atas-reunioes/Ata-08-EPS-2026-10-02-PO.md",
    "Ata 11": "../atas-reunioes/Ata-11-EPS-2026-10-30-PO.md",
    "Ata 12": "../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md",
    "Ata 13": "../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md",
    "Ata 14": "../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md",
    "Plano de Custos": "../processo/plano_de_custos.md",
    "Plano de Gestão de Riscos": "../processo/riscos.md",
    "Decisões gerenciais da R3": "decisoes-gerenciais-r3.md",
    "Roadmap do Produto": "../processo/roadmap.md",
    "Qualidade do produto": "qualidade-do-produto.md",
}


def preencher(markdown: str, conteudo: Dict[str, str]) -> str:
    """Troca cada `<!-- gerado:nome -->` pelo bloco; marcador sem bloco fica como está."""
    return _MARCADOR.sub(lambda m: conteudo.get(m.group(1), m.group(0)), markdown)


# ---------------------------------------------------------------------------
# Formatos em português
# ---------------------------------------------------------------------------

def _decimal(valor: float, casas: int) -> str:
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _reais(valor: Optional[float]) -> str:
    return "N/A" if valor is None else f"R$ {_decimal(valor, 2)}"


def _indice(valor: Optional[float]) -> str:
    return "N/A" if valor is None else _decimal(valor, 2)


def _inteiro(valor: Optional[float]) -> str:
    return "n/m" if valor is None else f"{valor:.0f}"


def _dia(valor: Optional[date]) -> str:
    return "—" if valor is None else f"{valor:%d/%m}"


def _lista(itens: List[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def _tabela(cabecalho: List[str], linhas: List[List[str]], direita: int = 0) -> str:
    """Tabela Markdown; as colunas a partir de `direita` (se maior que zero) ficam alinhadas à direita."""
    separador = ["---:" if direita and i >= direita else "---" for i in range(len(cabecalho))]
    todas = [cabecalho, separador] + linhas
    return "\n".join("| " + " | ".join(linha) + " |" for linha in todas)


# ---------------------------------------------------------------------------
# Blocos
# ---------------------------------------------------------------------------

def _custo(custo: Dict[str, Any], outro: Dict[str, Any], escopo: Dict[str, Any]) -> str:
    total = custo["total"]
    if not total:
        return "Nenhuma release do semestre começou."

    def _linha(rotulo, r):
        return [rotulo, _reais(r["bac"]), _reais(r["pv"]), _reais(r["ev"]), _reais(r["ac"]), _indice(r["spi"])]

    linhas = [_linha(r["id"], r) for r in custo["linhas"]]
    linhas.append([f"**{celula}**" for celula in _linha("Semestre", total)])
    texto = [_tabela(
        ["Release", "BAC", "PV (planejado)", "EV (realizado)", "AC (estimado)", "SPI e CPI"], linhas, direita=1)]

    r1 = next((r for r in custo["linhas"] if r["id"] == "R1"), None)
    pontos = escopo["total"]
    leitura = []
    if total["spi"] is not None:
        leitura.append(
            f"Pela faixa do [Plano de Custos](../processo/plano_de_custos.md), o SPI de {_indice(total['spi'])} "
            f"está em **{classificar_indice(total['spi']).lower()}**.")
    if r1 and pontos and pontos["pontos_planejados"] and total["bac"]:
        pontos_r1 = next(x["pontos_planejados"] for x in escopo["linhas"] if x["release"] == "R1")
        leitura.append(
            f"Esse número precisa ser lido junto com o escopo: a R1 concentra {r1['bac'] / total['bac']:.0%} do "
            f"orçamento do semestre, porque inclui a compra dos computadores, e {pontos_r1:.0f} dos "
            f"{pontos['pontos_planejados']:.0f} pontos planejados. Em pontos aceitos, o semestre entregou "
            f"{pontos['pontos_aceitos'] / pontos['pontos_planejados']:.0%} "
            f"({pontos['pontos_aceitos']:.0f} de {pontos['pontos_planejados']:.0f}).")
    if leitura:
        texto.append("**Interpretação.** " + " ".join(leitura))
    if outro:
        texto.append(
            f"Contando também as histórias em Aceitação PO, o EV do semestre é {_reais(outro['ev'])} e o SPI, "
            f"{_indice(outro['spi'])}. A release final fica fora do total.")
    return "\n\n".join(texto)


def _tempo_releases(linhas: List[Dict[str, Any]]) -> str:
    def _aceite(r):
        if r["historias"] is None:
            return "n/m"
        if r["aceite_completo"] is None:
            return f"{r['aceitas']} de {r['historias']} histórias aceitas"
        depois = r["aceite_dias_depois"]
        return f"{_dia(r['aceite_completo'])}, " + (f"{depois} dias depois" if depois else "no prazo")

    return _tabela(
        ["Release", "Planejada", "Publicada", "Publicação", "Aceite completo"],
        [[f"{r['release']} ({r['tag']})", _dia(r["planejada"]), _dia(r["publicada"]), r["situacao"], _aceite(r)]
         for r in linhas])


def _tempo_sprints(linhas: List[Dict[str, Any]]) -> str:
    def _aceitas(s):
        return f"{s['aceitas']} de {s['historias']}" if s["historias"] else "—"

    return _tabela(
        ["Sprint", "Release", "Período planejado", "Histórias aceitas", "Aceite completo", "Situação"],
        [[s["sprint"], "Release final" if s["release"] == "RF" else (s["release"] or "—"),
          f"{_dia(s['inicio'])} a {_dia(s['fim'])}", _aceitas(s), _dia(s["aceite_completo"]), s["situacao"]]
         for s in linhas])


def _tempo_leitura(linhas: List[Dict[str, Any]]) -> str:
    publicadas = [r for r in linhas if r["publicada"] is not None]
    if not publicadas:
        return ""
    no_prazo = [r["release"] for r in publicadas if r["desvio_dias"] <= 0]
    atrasadas = [r["release"] for r in publicadas if r["desvio_dias"] > 0]
    frases = []
    if no_prazo:
        frases.append(f"Saíram até o dia planejado: {_lista(no_prazo)}.")
    if atrasadas:
        frases.append(f"Saíram depois do dia planejado: {_lista(atrasadas)}.")
    depois = [f"a última história da {r['release']} foi aceita {r['aceite_dias_depois']} dias depois da data"
              for r in publicadas if r["aceite_dias_depois"]]
    if depois:
        texto = _lista(depois)
        frases.append(f"O atraso está no aceite: {texto}.")
    return "**Interpretação.** " + " ".join(frases)


def _escopo(escopo: Dict[str, Any]) -> str:
    total = escopo["total"]
    if not total:
        return "Nenhuma release do semestre começou."
    campos = [f"historias_{c}" for c in ("planejadas", "aceitas", "em_aceitacao", "nao_concluidas")]
    campos += [f"pontos_{c}" for c in ("planejados", "aceitos", "em_aceitacao", "nao_concluidos")]
    linhas = [[r["release"]] + [_inteiro(r[c]) for c in campos] for r in escopo["linhas"]]
    linhas.append(["**Semestre**"] + [f"**{_inteiro(total[c])}**" for c in campos])
    texto = [_tabela(
        ["Release", "Histórias planejadas", "Aceitas", "Em Aceitação PO", "Não concluídas",
         "Pontos planejados", "Aceitos", "Em Aceitação PO", "Não concluídos"], linhas, direita=1)]

    if total["historias_planejadas"]:
        planejadas, aceitas = total["historias_planejadas"], total["historias_aceitas"]
        frase = f"No semestre, {aceitas} das {planejadas} histórias foram aceitas"
        if total["historias_em_aceitacao"]:
            frase += (f", e outras {total['historias_em_aceitacao']} estão em Aceitação PO, entregues e sem o "
                      "aceite formal")
        frase += "."
        maior = max(escopo["linhas"], key=lambda r: r["pontos_planejados"] - r["pontos_aceitos"])
        if maior["pontos_planejados"] > maior["pontos_aceitos"]:
            frase += f" A maior diferença entre pontos planejados e aceitos está na {maior['release']}."
        texto.append("**Interpretação.** " + frase)
    return "\n\n".join(texto)


def _qualidade(por_repo: Dict[str, List[Dict[str, Any]]]) -> str:
    linhas = [linha for repo in por_repo.values() for linha in repo]
    if not linhas:
        return "Sem versões medidas em `analytics-raw-data/`."

    def _cobertura(r):
        return "n/m" if r["cobertura"] is None else f"{_decimal(r['cobertura'], 1)}%"

    def _meta(r):
        base = f"≥ {r['meta_cobertura']:.0f}%"
        if r["cobertura_atende"] is None:
            return base
        return base + (", atingida" if r["cobertura_atende"] else ", **não atingida**")

    tabela = _tabela(
        ["Repositório", "Release", "Versão medida", "Q (meta ≥ 0,80)", "Cobertura", "Meta de cobertura"],
        [[r["repositorio"], r["release"], r["versao"] or "n/m",
          "n/m" if r["q"] is None else _indice(r["q"]) + ("\\*" if r["q_parcial"] else ""),
          _cobertura(r), _meta(r)] for r in linhas])

    def _fora(campo):
        return [f"{r['repositorio']} na {r['release']}" for r in linhas if r[campo] is False]

    q_fora, cobertura_fora = _fora("q_atende"), _fora("cobertura_atende")
    leitura = (f"O índice Q ficou abaixo de 0,80 em: {_lista(q_fora)}." if q_fora
               else "O índice Q ficou na faixa adequada em todas as versões medidas.")
    leitura += (f" A cobertura ficou abaixo da meta em: {_lista(cobertura_fora)}." if cobertura_fora
                else " A cobertura atingiu a meta em todas as versões medidas.")
    return f"{tabela}\n\n\\* Índice parcial: calculado sem alguma métrica que não foi medida nessa versão." \
           f"\n\n**Interpretação.** {leitura}"


def _fonte(rotulo: str) -> str:
    """Link para a página da fonte; um complemento depois da vírgula ("seção 6") fica fora do link."""
    nome, virgula, resto = rotulo.partition(",")
    pagina = _PAGINAS.get(nome)
    return rotulo if not pagina else f"[{nome}]({pagina}){virgula}{resto}"


def _desvios(desvios: List[Dict[str, Any]], dimensao: str) -> str:
    def _celula(texto):
        return str(texto or "").replace("|", "\\|").replace("\n", " ")

    linhas = []
    for item in desvios:
        if item.get("dimensao") != dimensao:
            continue
        fontes = "; ".join(_fonte(f) for f in item.get("fontes") or [])
        causa = _celula(item.get("causa")) + (f" Fontes: {fontes}." if fontes else "")
        linhas.append([_celula(item.get("desvio")), causa])
    return _tabela(["Desvio", "Causa"], linhas) if linhas else "Sem desvio registrado nesta dimensão."


def blocos(hoje: Optional[date] = None) -> Dict[str, str]:
    """O Markdown de cada marcador da página, com os dados de `analytics-raw-data/`."""
    sprints, is_mock = data_layer.get_zenhub_sprints_data()
    if is_mock:
        aviso = "Sem os dados do ZenHub nesta montagem do site."
        return {nome: aviso for nome in NOMES}

    hoje = hoje or datetime.now(ZoneInfo(FUSO_BRASILIA)).date()
    releases = [r for r in RELEASES if r["id"] in RELEASES_DO_SEMESTRE]
    evm = compute_release_evm(sprints, releases, hoje, MODO_ACEITAS)["releases"]
    evm_entregues = compute_release_evm(sprints, releases, hoje, MODO_ENTREGUES)["releases"]
    lista = semestre.historias(sprints)
    dados = data_layer.get_semestre_data()
    escopo = semestre.escopo(evm, lista)
    datas = semestre.datas_das_releases(dados["publicacoes"], lista, hoje)
    coleta = data_layer.get_latest_collection_timestamp()

    return {
        "coleta": "data não registrada" if coleta is None
        else f"**{coleta.astimezone(ZoneInfo(FUSO_BRASILIA)):%d/%m/%Y}**",
        "custo": _custo(semestre.custo(evm), semestre.custo(evm_entregues)["total"], escopo),
        "desvios_custo": _desvios(dados["desvios"], "custo"),
        "tempo_releases": _tempo_releases(datas),
        "tempo_sprints": _tempo_sprints(semestre.datas_das_sprints(sprints, lista, hoje)),
        "tempo_leitura": _tempo_leitura(datas),
        "desvios_tempo": _desvios(dados["desvios"], "tempo"),
        "escopo": _escopo(escopo),
        "desvios_escopo": _desvios(dados["desvios"], "escopo"),
        "qualidade": _qualidade(dados["qualidade"]),
        "desvios_qualidade": _desvios(dados["desvios"], "qualidade"),
    }
