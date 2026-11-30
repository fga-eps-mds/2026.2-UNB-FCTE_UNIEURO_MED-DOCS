"""
Retrospectiva do uso de IA generativa (#143, DA-R3).

As saídas vêm de `analytics-raw-data/uso_de_ia.json`, mantido à mão pela equipe. Este módulo só
conta e filtra: não inventa saída nem decisão que o arquivo não tenha.
"""
from typing import Any, Dict, List, Optional

ROTULOS_DECISAO = {
    "aceita": "Aceita",
    "rejeitada": "Rejeitada",
    "rejeitada_na_revisao": "Rejeitada na revisão",
    "corrigida": "Corrigida",
}

ROTULOS_FRENTE = {
    "analise_r2": "Análise da R2",
    "analise_r3": "Análise da R3",
    "desenvolvimento": "Desenvolvimento",
}

ROTULOS_AREA = {
    "metricas": "Métricas",
    "decisoes": "Decisões gerenciais",
    "codigo": "Código",
    "revisao": "Revisão de PR",
    "documentacao": "Documentação",
}


def validas(saidas: Any) -> List[Dict[str, Any]]:
    """Só as saídas com uma decisão conhecida e um texto: uma linha incompleta não entra na contagem."""
    if not isinstance(saidas, list):
        return []
    return [
        s for s in saidas
        if isinstance(s, dict) and s.get("decisao") in ROTULOS_DECISAO and s.get("saida")
    ]


def contar_por_decisao(saidas: List[Dict[str, Any]]) -> Dict[str, int]:
    """Quantas saídas de cada decisão, com zero para a decisão que não aparece."""
    contagem = {decisao: 0 for decisao in ROTULOS_DECISAO}
    for s in saidas:
        contagem[s["decisao"]] += 1
    return contagem


def contar_por_frente(saidas: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    """Decisões de cada frente de uso, na ordem de ROTULOS_FRENTE e depois a das frentes novas."""
    frentes = list(ROTULOS_FRENTE) + sorted(
        {s.get("frente") for s in saidas if s.get("frente") not in ROTULOS_FRENTE} - {None}
    )
    resultado = {}
    for frente in frentes:
        da_frente = [s for s in saidas if s.get("frente") == frente]
        if da_frente:
            resultado[frente] = contar_por_decisao(da_frente)
    return resultado


def filtrar(
    saidas: List[Dict[str, Any]],
    frente: Optional[str] = None,
    area: Optional[str] = None,
    decisao: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """As saídas que batem com os filtros; um filtro None não restringe."""
    return [
        s for s in saidas
        if (frente is None or s.get("frente") == frente)
        and (area is None or s.get("area") == area)
        and (decisao is None or s.get("decisao") == decisao)
    ]


def taxa_de_rejeicao(contagem: Dict[str, int]) -> Optional[float]:
    """Parte das saídas que a equipe não aceitou como veio (rejeitada, na revisão ou corrigida)."""
    total = sum(contagem.values())
    if not total:
        return None
    return (total - contagem.get("aceita", 0)) / total


def rastro(dados: Any) -> List[Dict[str, Any]]:
    """
    Commits e PRs com a marca da IA em cada repositório. Uma contagem ausente ou zerada no total
    fica sem percentual, em vez de virar 0%.
    """
    if not isinstance(dados, dict):
        return []
    linhas = []
    for repo, valores in dados.items():
        if not isinstance(valores, dict):
            continue

        def _parte(marcados, total):
            if not isinstance(marcados, int) or not isinstance(total, int) or total <= 0:
                return None
            return marcados / total

        linhas.append({
            "repo": repo,
            "commits": valores.get("commits"),
            "commits_ia": valores.get("commits_com_coautoria_ia"),
            "parte_commits": _parte(valores.get("commits_com_coautoria_ia"), valores.get("commits")),
            "prs": valores.get("prs"),
            "prs_ia": valores.get("prs_com_marca_ia"),
            "parte_prs": _parte(valores.get("prs_com_marca_ia"), valores.get("prs")),
        })
    return linhas
