"""
Planejado × realizado do semestre (R1 à R3), nas quatro dimensões do DA-R3.

- Custo: soma do Agile EVM das releases do semestre (`metrics.compute_release_evm`).
- Tempo: a release é realizada quando a tag dela é publicada no APP. A sprint do ZenHub tem
  datas fixas, então o que se mede é quando as histórias cotadas nela terminaram de ser aceitas.
- Escopo: histórias e pontos planejados, aceitos, em Aceitação PO e não concluídos.
- Qualidade: índice Q e cobertura da versão que representa cada release, contra as metas.

Uma história pertence à sprint em que foi cotada, a primeira em que aparece com estimativa, a
mesma regra do PRP (`metrics.pontos_distintos`) e do aceite tardio. Como no resto do painel,
valor sem dado é None, e não zero. Este módulo não depende do Streamlit.
"""

from datetime import date
from typing import Any, Dict, List, Optional

from .config import METAS_COBERTURA, RELEASES, RELEASES_DO_SEMESTRE, TAGS_DAS_RELEASES
from .metrics import _data_brasilia, release_da_sprint
from .qualidade import FAIXA_ADEQUADA

NAO_MEDIDA = "Não medida"
NO_PRAZO = "No prazo"
SEM_TAG = "Sem tag publicada"


# ---------------------------------------------------------------------------
# Custo
# ---------------------------------------------------------------------------

def custo(releases_evm: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    EVM acumulado do semestre: soma BAC, PV, EV e AC das releases do semestre já iniciadas.

    SPI = ΣEV ÷ ΣPV e CPI = ΣEV ÷ ΣAC. Se uma release iniciada não tem EV (sem pontos
    planejados), o total de EV fica sem valor, para não somar a parte como se fosse o todo.
    """
    linhas = [r for r in releases_evm if r["id"] in RELEASES_DO_SEMESTRE and r["status"] != "Futura"]
    if not linhas:
        return {"linhas": [], "total": None}

    bac = sum(r["bac"] for r in linhas)
    pv = sum(r["pv"] for r in linhas)
    ac = sum(r["ac"] for r in linhas)
    ev = None if any(r["ev"] is None for r in linhas) else sum(r["ev"] for r in linhas)
    total = {
        "bac": round(bac, 2),
        "pv": round(pv, 2),
        "ac": round(ac, 2),
        "ev": None if ev is None else round(ev, 2),
        "spi": round(ev / pv, 2) if ev is not None and pv > 0 else None,
        "cpi": round(ev / ac, 2) if ev is not None and ac > 0 else None,
        "sv": None if ev is None else round(ev - pv, 2),
        "cv": None if ev is None else round(ev - ac, 2),
    }
    return {"linhas": linhas, "total": total}


# ---------------------------------------------------------------------------
# Histórias
# ---------------------------------------------------------------------------

def _estimativa(issue: Dict[str, Any]) -> float:
    return float(issue.get("estimativa") or 0.0)


def _detalhe_completo(sprints: List[Dict[str, Any]]) -> bool:
    """Contar histórias exige a lista inteira de issues, com id e estado, em toda sprint com pontos."""
    com_pontos = [s for s in sprints if float(s.get("total_points", 0.0)) > 0]
    for sprint in com_pontos:
        issues = sprint.get("issues")
        total = sprint.get("issues_total")
        if not isinstance(issues, list) or (total is not None and len(issues) < total):
            return False
        if any(i.get("id") is None or "fechada" not in i for i in issues):
            return False
    return bool(com_pontos)


def historias(sprints: List[Dict[str, Any]]) -> Optional[List[Dict[str, Any]]]:
    """
    Uma linha por história, com a sprint em que foi cotada, a release dessa sprint e a situação
    mais recente: `aceita` (fechada), `em_aceitacao` ou nenhuma das duas. Recebe as sprints em
    ordem cronológica, já marcadas por `aceitacao.marcar_aguardando`. Sem o detalhe das issues,
    devolve None.
    """
    if not _detalhe_completo(sprints):
        return None
    cotada: Dict[Any, int] = {}
    recente: Dict[Any, Dict[str, Any]] = {}
    for indice, sprint in enumerate(sprints):
        for issue in sprint.get("issues") or []:
            if _estimativa(issue) > 0:
                cotada.setdefault(issue["id"], indice)
            recente[issue["id"]] = issue
    aguardando = {i.get("id") for s in sprints for i in s.get("aguardando_issues", [])}

    resultado = []
    for id_, indice in cotada.items():
        issue = recente[id_]
        aceita = bool(issue.get("fechada"))
        resultado.append({
            "numero": issue.get("numero"),
            "indice_sprint": indice,
            "release": release_da_sprint(sprints[indice], RELEASES),
            "aceita": aceita,
            "aceita_em": _data_brasilia(issue.get("fechada_em")) if aceita else None,
            "em_aceitacao": not aceita and id_ in aguardando,
        })
    return resultado


def _ultimo_aceite(lista: List[Dict[str, Any]]) -> Optional[date]:
    """Data em que a última história da lista foi aceita; None enquanto alguma não foi (ou sem data)."""
    if not lista or any(not h["aceita"] or h["aceita_em"] is None for h in lista):
        return None
    return max(h["aceita_em"] for h in lista)


# ---------------------------------------------------------------------------
# Escopo
# ---------------------------------------------------------------------------

def _soma(linhas: List[Dict[str, Any]], campo: str) -> Optional[float]:
    valores = [linha[campo] for linha in linhas]
    return None if not valores or any(v is None for v in valores) else sum(valores)


def escopo(releases_evm: List[Dict[str, Any]], lista: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
    """
    Planejado × realizado de histórias e de pontos por release. Os pontos são os da aba de EVM
    (PRP, RPC aceito e em Aceitação PO), para os dois lugares nunca divergirem; as histórias
    vêm de `historias`.
    """
    linhas = []
    for r in releases_evm:
        if r["id"] not in RELEASES_DO_SEMESTRE or r["status"] == "Futura":
            continue
        da_release = None if lista is None else [h for h in lista if h["release"] == r["id"]]
        linha = {
            "release": r["id"],
            "pontos_planejados": r["prp"],
            "pontos_aceitos": r["rpc_aceito"],
            "pontos_em_aceitacao": r["rpc_aguardando"],
            "pontos_nao_concluidos": max(r["prp"] - r["rpc_aceito"] - r["rpc_aguardando"], 0.0),
            "historias_planejadas": None,
            "historias_aceitas": None,
            "historias_em_aceitacao": None,
            "historias_nao_concluidas": None,
        }
        if da_release is not None:
            aceitas = sum(h["aceita"] for h in da_release)
            em_aceitacao = sum(h["em_aceitacao"] for h in da_release)
            linha.update({
                "historias_planejadas": len(da_release),
                "historias_aceitas": aceitas,
                "historias_em_aceitacao": em_aceitacao,
                "historias_nao_concluidas": len(da_release) - aceitas - em_aceitacao,
            })
        linhas.append(linha)

    campos = [c for c in (linhas[0] if linhas else {}) if c.startswith(("pontos_", "historias_"))]
    total = {c: _soma(linhas, c) for c in campos} if linhas else None
    return {"linhas": linhas, "total": total}


# ---------------------------------------------------------------------------
# Tempo
# ---------------------------------------------------------------------------

def datas_das_releases(
    publicacoes: Optional[Dict[str, str]],
    lista: Optional[List[Dict[str, Any]]],
    hoje: date,
) -> List[Dict[str, Any]]:
    """
    Data planejada (fim da release em `RELEASES`) contra a publicação da tag no APP, e a data em
    que todas as histórias da release ficaram aceitas.

    `publicacoes` é {tag: data ISO}; None quando o arquivo não foi coletado, caso em que a
    publicação é "Não medida". `desvio_dias` positivo é atraso. Sem a tag publicada depois da
    data planejada, o atraso conta até hoje.
    """
    linhas = []
    for release in RELEASES:
        if release["id"] not in RELEASES_DO_SEMESTRE or date.fromisoformat(release["inicio"]) > hoje:
            continue
        planejada = date.fromisoformat(release["fim"])
        tag = TAGS_DAS_RELEASES[release["id"]]
        publicada = None if publicacoes is None else _data_brasilia(publicacoes.get(tag))
        desvio = None
        if publicacoes is None:
            situacao = NAO_MEDIDA
        elif publicada is not None:
            desvio = (publicada - planejada).days
            situacao = NO_PRAZO if desvio <= 0 else f"Atrasada {_dias(desvio)}"
        elif hoje <= planejada:
            situacao = SEM_TAG
        else:
            desvio = (hoje - planejada).days
            situacao = f"Não publicada, {_dias(desvio)} de atraso"

        da_release = [] if lista is None else [h for h in lista if h["release"] == release["id"]]
        aceite = _ultimo_aceite(da_release)
        linhas.append({
            "release": release["id"],
            "tag": tag,
            "planejada": planejada,
            "publicada": publicada,
            "desvio_dias": desvio,
            "situacao": situacao,
            "historias": None if lista is None else len(da_release),
            "aceitas": None if lista is None else sum(h["aceita"] for h in da_release),
            "aceite_completo": aceite,
            "aceite_dias_depois": None if aceite is None else max((aceite - planejada).days, 0),
        })
    return linhas


def _dias(quantidade: int) -> str:
    return "1 dia" if quantidade == 1 else f"{quantidade} dias"


def datas_das_sprints(
    sprints: List[Dict[str, Any]],
    lista: Optional[List[Dict[str, Any]]],
    hoje: date,
) -> List[Dict[str, Any]]:
    """
    Fim planejado de cada sprint com pontos contra a data em que as histórias cotadas nela
    terminaram de ser aceitas. Sprint sem pontos (preparação) ou que não começou fica de fora.
    """
    linhas = []
    for indice, sprint in enumerate(sprints):
        inicio = _data_brasilia(sprint.get("start_at"))
        fim = _data_brasilia(sprint.get("end_at"))
        if float(sprint.get("total_points", 0.0)) <= 0 or inicio is None or fim is None or inicio > hoje:
            continue
        da_sprint = None if lista is None else [h for h in lista if h["indice_sprint"] == indice]
        aceitas = None if da_sprint is None else sum(h["aceita"] for h in da_sprint)
        aceite = _ultimo_aceite(da_sprint or [])
        atraso = None

        if da_sprint is None:
            situacao = NAO_MEDIDA
        elif not da_sprint:
            situacao = "Sem história nova"
        elif aceite is not None:
            atraso = max((aceite - fim).days, 0)
            situacao = "No prazo" if atraso == 0 else f"{_dias(atraso)} depois do fim"
        elif hoje <= fim:
            situacao = "Em andamento"
        else:
            atraso = (hoje - fim).days
            situacao = f"Sem aceite há {_dias(atraso)}"

        linhas.append({
            "sprint": sprint.get("name", "Sprint"),
            "release": release_da_sprint(sprint, RELEASES),
            "inicio": inicio,
            "fim": fim,
            "historias": None if da_sprint is None else len(da_sprint),
            "aceitas": aceitas,
            "aceite_completo": aceite,
            "dias_depois_do_fim": atraso,
            "situacao": situacao,
        })
    return linhas


# ---------------------------------------------------------------------------
# Qualidade
# ---------------------------------------------------------------------------

def qualidade_por_release(
    marcos: Dict[str, Optional[Dict[str, Any]]],
    coberturas: Dict[str, Optional[float]],
    repositorio: str,
) -> List[Dict[str, Any]]:
    """
    Índice Q e cobertura da versão que representa cada release, contra as metas: Q na faixa
    Adequado (Plano de Qualidade) e a cobertura mínima do cronograma. `marcos` vem de
    `qualidade.por_marco` e `coberturas` é {versão: cobertura em %}.
    """
    linhas = []
    for release in RELEASES_DO_SEMESTRE:
        avaliacao = marcos.get(release)
        versao = avaliacao["versao"] if avaliacao else None
        indice = avaliacao["agregacao"]["Q"] if avaliacao else {"valor": None, "parcial": False}
        cobertura = coberturas.get(versao) if versao else None
        meta = METAS_COBERTURA[release]
        linhas.append({
            "repositorio": repositorio,
            "release": release,
            "versao": versao,
            "q": indice["valor"],
            "q_parcial": bool(indice.get("parcial")),
            "q_atende": None if indice["valor"] is None else indice["valor"] >= FAIXA_ADEQUADA,
            "cobertura": cobertura,
            "meta_cobertura": meta,
            "cobertura_atende": None if cobertura is None else cobertura >= meta,
        })
    return linhas
