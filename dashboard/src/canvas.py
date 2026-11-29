"""
Canvas Analytics do DA-R3: a síntese do semestre no formato do Software Analytics Canvas.

O canvas segue Choma et al. (2019), "Towards an artifact to support agile teams in software
analytics activities" (SEKE 2019, DOI 10.18293/SEKE2019-146), leitura da aula de qualidade. Os
blocos e as perguntas-guia são os da Figura 1 do artigo, traduzidos em BLOCOS: questões-chave (Key
Issues), fontes de dados (Data Sources), coleta de dados (Data Gathering), achados (Insights),
limiares de qualidade (Quality Thresholds), implementação do analytics (Analytics Implementation) e
metas incrementais (Incremental Goals).

No dashboard, cada questão-chave vira um cartão com os blocos rotulados. Duas melhorias que o próprio
artigo registra, na sessão de design participativo (seção V), foram adotadas: o limiar de qualidade
tem mínimo e meta, e a implementação do analytics separa a fazer, em andamento, feito e impedimentos.

A parte escrita pela equipe (questões, fontes, metas, leituras e tarefas) fica em QUESTOES e
TAREFAS. Os achados são calculados aqui, com os mesmos dados que as outras abas já calculam:
nada é digitado à mão, e o que não foi medido aparece como não medido, nunca como zero.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .caracteristicas import COBERTURA_MINIMA, faixa_nota, letra
from .config import (
    FAIXAS_INDICE_EVM,
    FAIXAS_RISCO,
    METAS_COBERTURA,
    RELEASES_DO_SEMESTRE,
    TAGS_DAS_RELEASES,
)
from .metrics import classificar_indice
from .qualidade import FAIXA_ADEQUADA, FAIXA_ATENCAO
from .qualidade import faixa as faixa_qrapids


ADEQUADO = "Adequado"
ATENCAO = "Atenção"
CRITICO = "Crítico"
NAO_MEDIDA = "Não medida"

# Data em que a equipe revisou as leituras, as metas e as tarefas escritas abaixo.
REVISADO_EM = "29/11/2026"

SITE = "https://fga-eps-mds.github.io/2026.2-UNB-FCTE_UNIEURO_MED-DOCS"
DECISOES_R2 = f"{SITE}/metricas/decisoes-gerenciais-r2/"
DECISOES_R3 = f"{SITE}/metricas/decisoes-gerenciais-r3/"

_ELEVADO = next(minimo for minimo, _maximo, rotulo in FAIXAS_RISCO if rotulo == "Elevado")
_EVM_ADEQUADO, _EVM_ATENCAO = FAIXAS_INDICE_EVM

# ---------------------------------------------------------------------------
# Conteúdo do canvas, escrito pela equipe
# ---------------------------------------------------------------------------

# Blocos da Figura 1 do artigo: (nome, nome no artigo, pergunta-guia traduzida).
BLOCOS = (
    ("Questões-chave", "Key Issues",
     "O que queremos saber sobre o software, o processo e/ou os padrões de uso?"),
    ("Fontes de dados", "Data Sources",
     "Quais fontes de dados podem fornecer informação sobre as questões levantadas?"),
    ("Coleta de dados", "Data Gathering",
     "Como coletar e analisar os dados do software relacionados a esta questão?"),
    ("Achados", "Insights", "O que descobrimos com a análise?"),
    ("Limiares de qualidade", "Quality Thresholds",
     "Que parâmetros podemos estabelecer para avaliar a qualidade das nossas decisões?"),
    ("Implementação do analytics", "Analytics Implementation",
     "Como implementar as tarefas de analytics junto com as outras tarefas?"),
    ("Metas incrementais", "Incremental Goals",
     "Que metas incrementais podemos definir a partir dos achados da análise de dados?"),
)

def _virgula(valor: float) -> str:
    return f"{valor:.2f}".replace(".", ",")


_EVM = {"minimo": f"{_virgula(_EVM_ATENCAO)} (Atenção)", "meta": f"{_virgula(_EVM_ADEQUADO)} (Adequado)",
        "origem": "Plano de Custos, seção 6", "valores": (_EVM_ATENCAO, _EVM_ADEQUADO)}
_QRAPIDS = {"minimo": f"{_virgula(FAIXA_ATENCAO)} (Atenção)", "meta": f"{_virgula(FAIXA_ADEQUADA)} (Adequado)",
            "origem": "Plano de Qualidade, Tabela 3", "valores": (FAIXA_ATENCAO, FAIXA_ADEQUADA)}

# Cada questão-chave preenche os blocos do canvas. "destaque" é a série que dá a situação da questão
# (a cor do cartão). Cada meta é (rótulo, texto, link).
QUESTOES: List[Dict[str, Any]] = [
    {
        "id": "escopo",
        "area": "Escopo",
        "questao": "Entregamos as histórias que planejamos?",
        "fontes": ["ZenHub: histórias, estimativas, sprints e coluna Aceitação PO"],
        "coleta": "Coleta diária do ZenHub pela esteira. APC do Agile EVM por release: pontos aceitos ÷ pontos "
                  "planejados, com o aceite tardio contado na sprint em que a história foi cotada.",
        "limiar": _QRAPIDS,
        "destaque": 0,
        "metas": [("D-R2-01", "Levar o aceite pendente à reunião e registrar o risco R06", DECISOES_R2),
                  ("D-R3-01", "Fechar o escopo da R3 com o PO", DECISOES_R3),
                  ("D-R3-04", "Terminar o que está em revisão antes de começar história nova", DECISOES_R3)],
        "leitura": "A R1 e a R2 entregaram todo o escopo planejado, mas o aceite só veio em 11/11. Na R3, a "
                   "equipe planejou bem acima da velocidade, e a maior parte do que já foi entregue espera o "
                   "aceite do PO.",
    },
    {
        "id": "tempo",
        "area": "Tempo",
        "questao": "As releases saíram na data e no ritmo planejado?",
        "fontes": ["ZenHub: sprints e pontos", "GitHub: tags das releases do aplicativo"],
        "coleta": "SPI do Agile EVM por release (EV ÷ PV) e data da tag de cada release principal, comparada "
                  "com a data do cronograma.",
        "limiar": _EVM,
        "destaque": 0,
        "metas": [("D-R2-02", "Planejar a sprint pela capacidade real", DECISOES_R2),
                  ("D-R3-04", "Terminar o que está em revisão antes de começar história nova", DECISOES_R3)],
        "leitura": "As tags da R1 e da R2 saíram no dia previsto. O SPI da R3 está baixo porque quase nada foi "
                   "aceito; com as histórias em Aceitação PO ele sobe, mas continua abaixo do mínimo.",
    },
    {
        "id": "custo",
        "area": "Custo",
        "questao": "O custo está dentro do orçamento?",
        "fontes": ["Plano de Custos v2.0: orçamento (BAC) por release", "ZenHub: pontos entregues"],
        "coleta": "CPI do Agile EVM por release (EV ÷ AC). O custo real (AC) é estimado pelo PPC × BAC, porque "
                  "as horas da equipe não são apuradas.",
        "limiar": _EVM,
        "destaque": 0,
        "metas": [("Próximo passo", "Apurar as horas reais por sprint, para o CPI deixar de repetir o SPI", None)],
        "leitura": "Sem o custo real, o CPI repete o SPI e não mostra se a equipe gastou mais ou menos que o "
                   "previsto. O orçamento do semestre é de R$ 94.236,09.",
    },
    {
        "id": "qualidade",
        "area": "Qualidade do produto",
        "questao": "A qualidade interna do código se mantém?",
        "fontes": ["SonarCloud: medidas por arquivo e problemas abertos, do APP e da IA"],
        "coleta": "Q-Rapids do Plano de Qualidade: métricas m1 a m8 por arquivo, agregadas em fatores, "
                  "características e no índice Q, na versão de cada marco.",
        "limiar": _QRAPIDS,
        "destaque": 0,
        "metas": [("D-R2-03", "Comentar as regras de negócio", DECISOES_R2),
                  ("D-R2-04", "Corrigir os problemas abertos no SonarCloud", DECISOES_R2),
                  ("Próximo passo", "Corrigir os problemas novos do SonarCloud antes da v3.0.0", None)],
        "leitura": "O índice Q do aplicativo ficou na faixa adequada nas três releases. O ponto fraco é a "
                   "qualidade do código (QC), puxada pelos comentários, que segue na faixa de atenção.",
    },
    {
        "id": "seguranca",
        "area": "Segurança e confiabilidade",
        "questao": "O produto tem vulnerabilidades ou defeitos prováveis?",
        "fontes": ["SonarCloud: notas de segurança (CWE e OWASP) e de confiabilidade"],
        "coleta": "Nota de segurança e de confiabilidade do SonarCloud no fim de cada release, de A a E, por "
                  "repositório.",
        "limiar": {"minimo": "B (Atenção)", "meta": "A (Adequado)",
                   "origem": "Plano de Qualidade, faixas por característica", "valores": None},
        "destaque": 1,
        "metas": [("D-R3-03", "Priorizar a qualidade e o versionamento da IA", DECISOES_R3),
                  ("D-R2-04", "Corrigir os problemas abertos no SonarCloud", DECISOES_R2)],
        "leitura": "Na R2, a IA caiu para C em segurança e em confiabilidade; a correção priorizada devolveu as "
                   "duas notas para A na R3. O aplicativo ficou com A nas três releases.",
    },
    {
        "id": "testabilidade",
        "area": "Testabilidade",
        "questao": "Os testes dão confiança de que o produto funciona?",
        "fontes": ["SonarCloud: cobertura de testes", "Plano de Testes Funcionais: execução no tablet"],
        "coleta": "Cobertura do SonarCloud na versão que representa cada release, a mesma do índice Q. O "
                  "SonarCloud não separa os testes por nível (unidade, integração e sistema).",
        "limiar": {"minimo": f"{COBERTURA_MINIMA:.0f}% (Atenção)",
                   "meta": "85% na R1 e na R2; 90% na R3 (Adequado)",
                   "origem": "Mínimo do Plano de Qualidade; meta de cada release do cronograma da disciplina",
                   "valores": (COBERTURA_MINIMA, dict(METAS_COBERTURA))},
        "destaque": 0,
        "metas": [("D-R3-02", "Testar o APK instalado antes de entregar a R3", DECISOES_R3)],
        "leitura": "A cobertura do aplicativo ficou acima da meta nas três releases. Na IA, a R1 ficou em 0%, "
                   "porque a única versão medida até ali ainda não tinha testes. A cobertura mostra só que o "
                   "código é exercitado: as evidências de teste de sistema no tablet ainda não foram medidas.",
    },
    {
        "id": "processo",
        "area": "Processo e fluxo",
        "questao": "O fluxo de trabalho anda sem travar?",
        "fontes": ["GitHub Actions: execuções do pipeline", "ZenHub: pontos planejados e aceitos por sprint"],
        "coleta": "P1 (execuções do pipeline com sucesso) e índice de processo P do Q-Rapids, com os pontos "
                  "planejados por sprint comparados à velocidade.",
        "limiar": _QRAPIDS,
        "destaque": 1,
        "metas": [("D-R2-02", "Planejar a sprint pela capacidade real", DECISOES_R2),
                  ("D-R3-04", "Terminar o que está em revisão antes de começar história nova", DECISOES_R3)],
        "leitura": "O pipeline quase não quebra. O problema do fluxo está no planejamento: os pontos planejados "
                   "por sprint subiram muito mais que a velocidade, e o índice de processo caiu na R3.",
    },
    {
        "id": "riscos",
        "area": "Riscos",
        "questao": "Os riscos mais graves estão sob controle?",
        "fontes": ["Plano de Gestão de Riscos: revisões por sprint"],
        "coleta": "Severidade (probabilidade × impacto) de cada risco na última revisão de cada release, na "
                  "escala única do plano.",
        "limiar": {"minimo": "Todo risco Elevado com resposta registrada", "meta": "Nenhum risco Elevado",
                   "origem": "Plano de Gestão de Riscos, graus de risco", "valores": None},
        "destaque": 0,
        "metas": [("D-R2-01", "Levar o aceite pendente à reunião e registrar o risco R06", DECISOES_R2),
                  ("D-R3-05", "Responder ao R11 com o novo preparo da imagem", DECISOES_R3),
                  ("Próximo passo", "Revisar os riscos com os resultados da R3", None)],
        "leitura": "Na última revisão da R3 há três riscos elevados: o R01 (dificuldade com as tecnologias), o "
                   "R06 (falta de aceite), que se concretizou, e o R11 (precisão do modelo). O R06 e o R11 têm "
                   "resposta nas decisões, e o R11 precisa ser reavaliado depois da troca do preparo da imagem.",
    },
    {
        "id": "pessoas",
        "area": "Pessoas",
        "questao": "O trabalho está distribuído entre os integrantes?",
        "fontes": ["GitHub: autoria de commits, PRs e revisões (ainda não coletada)"],
        "coleta": "Ainda não coletada pela esteira.",
        "limiar": {"minimo": "Não definido", "meta": "Não definido", "origem": "—", "valores": None},
        "destaque": 0,
        "metas": [("Próximo passo", "Coletar a autoria de commits, PRs e revisões por integrante", None)],
        "leitura": "A avaliação da R2 apontou testes e revisões concentrados em poucos integrantes. Sem a coleta "
                   "por integrante, o dashboard não consegue mostrar se isso mudou.",
    },
]

# Bloco "Implementação do analytics": "a fazer" e "feito", como na Figura 1, mais "em andamento" e
# "impedimentos", da versão revisada no artigo. Cada tarefa é (referência, descrição).
TAREFAS: Dict[str, List[Tuple[str, str]]] = {
    "A fazer": [
        ("DOCS #143", "Retrospectiva crítica do uso de IA no projeto"),
        ("APP #144", "Executar os testes funcionais no tablet"),
    ],
    "Em andamento": [
        ("DOCS #141", "Planejado × realizado do semestre"),
        ("DOCS #140", "Canvas Analytics do semestre"),
        ("DOCS #138", "Relatório de Encerramento"),
    ],
    "Feito": [
        ("DOCS #116", "Ajustar o dashboard à avaliação da R2"),
        ("DOCS #133", "Plano de testes funcionais"),
        ("DOCS #142", "Decisões gerenciais da R3"),
    ],
    "Impedimentos": [
        ("Fluxo", "Throughput e lead time: a coleta não traz as datas de movimentação entre as colunas do ZenHub"),
        ("Custo", "As horas reais da equipe não são apuradas"),
        ("Testes", "O SonarCloud não separa os testes por nível"),
        ("Pessoas", "A autoria por integrante não é coletada"),
    ],
}

# ---------------------------------------------------------------------------
# Achados, calculados a partir dos dados
# ---------------------------------------------------------------------------


def _numero(valor: Optional[float], casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def _ponto(release: str, valor: Optional[float], texto: Optional[str], faixa: str,
           extra: Optional[str] = None) -> Dict[str, Any]:
    if valor is None and texto is None:
        return {"release": release, "valor": None, "texto": "n/m", "faixa": NAO_MEDIDA, "extra": extra}
    return {"release": release, "valor": valor, "texto": texto, "faixa": faixa, "extra": extra}


def _faixa_evm(valor: Optional[float]) -> str:
    return classificar_indice(valor) or NAO_MEDIDA


def _serie_evm(comparacao: List[Dict[str, Any]], campo: str, faixa_de) -> List[Dict[str, Any]]:
    """Índice do Agile EVM por release, só com as aceitas e, entre parênteses, com as em Aceitação PO."""
    por_release = {linha["id"]: linha for linha in comparacao or []}
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        linha = por_release.get(release)
        valor = linha["aceitas"].get(campo) if linha else None
        extra = None
        if linha:
            entregue = linha["entregues"].get(campo)
            if entregue is not None and valor is not None and abs(entregue - valor) >= 0.005:
                extra = f"{_numero(entregue)} com Aceitação PO"
        texto = None if valor is None else _numero(valor)
        pontos.append(_ponto(release, valor, texto, faixa_de(valor), extra))
    return pontos


def _datas_das_tags(avaliacoes_app: List[Dict[str, Any]]) -> Dict[str, datetime]:
    datas = {}
    for avaliacao in avaliacoes_app or []:
        for release, tag in TAGS_DAS_RELEASES.items():
            if avaliacao.get("versao") == tag and isinstance(avaliacao.get("momento"), datetime):
                datas.setdefault(release, avaliacao["momento"])
    return datas


def _com_data_da_tag(pontos: List[Dict[str, Any]], datas: Dict[str, datetime]) -> List[Dict[str, Any]]:
    for ponto in pontos:
        momento = datas.get(ponto["release"])
        rotulo = (f"tag {TAGS_DAS_RELEASES[ponto['release']]} em {momento:%d/%m}" if momento
                  else f"tag {TAGS_DAS_RELEASES[ponto['release']]} ainda não publicada")
        ponto["extra"] = f"{ponto['extra']}; {rotulo}" if ponto["extra"] else rotulo
    return pontos


def _serie_q(produto: Dict[str, Any], repo: str) -> List[Dict[str, Any]]:
    marcos = (produto or {}).get(repo, {}).get("marcos") or {}
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        avaliacao = marcos.get(release)
        q = (avaliacao or {}).get("agregacao", {}).get("Q", {})
        valor = q.get("valor")
        texto = None if valor is None else _numero(valor) + ("*" if q.get("parcial") else "")
        extra = f"versão {avaliacao['versao']}" if avaliacao and avaliacao.get("versao") else None
        pontos.append(_ponto(release, valor, texto, faixa_qrapids(valor), extra))
    return pontos


def _caracteristica(caracteristicas: Dict[str, Any], repo: str, release: str, chave: str) -> Dict[str, Any]:
    for item in (caracteristicas or {}).get(repo) or []:
        if item.get("release") == release:
            for c in item.get("caracteristicas") or []:
                if c.get("chave") == chave:
                    return c
    return {}


def _serie_nota(caracteristicas: Dict[str, Any], repo: str, chave: str) -> List[Dict[str, Any]]:
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        valor = _caracteristica(caracteristicas, repo, release, chave).get("valor")
        pontos.append(_ponto(release, valor, letra(valor), faixa_nota(valor)))
    return pontos


def _faixa_cobertura(valor: Optional[float], release: str) -> str:
    """Adequado a partir da meta do cronograma para a release; Atenção a partir do mínimo do Plano de Qualidade."""
    if valor is None:
        return NAO_MEDIDA
    if valor >= METAS_COBERTURA[release]:
        return ADEQUADO
    if valor >= COBERTURA_MINIMA:
        return ATENCAO
    return CRITICO


def _serie_cobertura(produto: Dict[str, Any], coberturas: Dict[str, Dict[str, float]],
                     repo: str) -> List[Dict[str, Any]]:
    """Cobertura da versão que representa cada release, a mesma do índice Q (`qualidade.por_marco`)."""
    marcos = (produto or {}).get(repo, {}).get("marcos") or {}
    da_versao = (coberturas or {}).get(repo) or {}
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        versao = (marcos.get(release) or {}).get("versao")
        valor = da_versao.get(versao) if versao else None
        texto = None if valor is None else f"{_numero(valor, 1)}%"
        extra = f"versão {versao}" if valor is not None else None
        pontos.append(_ponto(release, valor, texto, _faixa_cobertura(valor, release), extra))
    return pontos


def _serie_processo(processo: Dict[str, Any], comparativo: Dict[str, Any], campo: str) -> List[Dict[str, Any]]:
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        dados = (processo or {}).get(release) or {}
        valor = dados.get("P") if campo == "P" else (dados.get("indicadores") or {}).get(campo)
        extra = None
        if campo == "P":
            linha = (comparativo or {}).get(release) or {}
            planejados, velocidade = linha.get("planejados_por_sprint"), linha.get("velocidade")
            if planejados is not None and velocidade is not None:
                extra = (f"{_numero(planejados, 1).replace(',0', '')} pontos planejados por sprint, "
                         f"{_numero(velocidade, 1).replace(',0', '')} aceitos")
        texto = None if valor is None else _numero(valor) + ("*" if campo == "P" and dados.get("parcial") else "")
        pontos.append(_ponto(release, valor, texto, faixa_qrapids(valor), extra))
    return pontos


def _serie_riscos(historico: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Riscos de grau Elevado na última revisão de cada release do Plano de Gestão de Riscos."""
    revisoes = sorted((historico or {}).get("revisoes") or [], key=lambda r: r.get("data") or "")
    pontos = []
    for release in RELEASES_DO_SEMESTRE:
        da_release = [r for r in revisoes if r.get("release") == release]
        if not da_release:
            pontos.append(_ponto(release, None, None, NAO_MEDIDA))
            continue
        ultima = da_release[-1]
        elevados = sorted(
            risco for risco, nota in (ultima.get("riscos") or {}).items()
            if (nota.get("probabilidade") or 0) * (nota.get("impacto") or 0) >= _ELEVADO
        )
        quantidade = len(elevados)
        texto = f"{quantidade} {'elevado' if quantidade == 1 else 'elevados'}"
        extra = (", ".join(elevados) + f" · revisão de {ultima['data'][8:10]}/{ultima['data'][5:7]}"
                 if elevados else f"revisão de {ultima['data'][8:10]}/{ultima['data'][5:7]}")
        pontos.append(_ponto(release, float(quantidade), texto, ADEQUADO if quantidade == 0 else ATENCAO, extra))
    return pontos


def _sem_medida() -> List[Dict[str, Any]]:
    return [_ponto(release, None, None, NAO_MEDIDA) for release in RELEASES_DO_SEMESTRE]


def montar(
    comparacao_evm: List[Dict[str, Any]],
    qrapids: Dict[str, Any],
    caracteristicas: Dict[str, Any],
    riscos_historico: Dict[str, Any],
    coberturas: Optional[Dict[str, Dict[str, float]]] = None,
) -> List[Dict[str, Any]]:
    """
    As questões do canvas com os achados de cada release.

    `comparacao_evm` é o EVM nos dois modos (`metrics.comparar_modos`); `qrapids`, o retorno de
    `get_qrapids_data` no modo "somente aceitas"; `caracteristicas`, o de `get_caracteristicas_data`;
    `riscos_historico`, o de `get_risks_history`; `coberturas`, o de `get_coberturas_por_versao`
    ({repositório: {versão: cobertura em %}}), lido na versão de cada release, como o índice Q. Cada questão ganha `series`, uma lista de
    {nome, valores (limiar numérico ou None), pontos}, e `situacao`, a faixa da última medida da série
    em destaque.
    """
    produto = (qrapids or {}).get("produto") or {}
    processo = (qrapids or {}).get("processo") or {}
    comparativo = (qrapids or {}).get("comparativo") or {}
    datas = _datas_das_tags(produto.get("APP", {}).get("avaliacoes"))

    series = {
        "escopo": [("APC", _serie_evm(comparacao_evm, "apc", faixa_qrapids))],
        "tempo": [("SPI", _com_data_da_tag(_serie_evm(comparacao_evm, "spi", _faixa_evm), datas))],
        "custo": [("CPI (custo real estimado)", _serie_evm(comparacao_evm, "cpi", _faixa_evm))],
        "qualidade": [("Índice Q do APP", _serie_q(produto, "APP")), ("Índice Q da IA", _serie_q(produto, "IA"))],
        "seguranca": [
            ("Segurança do APP", _serie_nota(caracteristicas, "APP", "seguranca")),
            ("Segurança da IA", _serie_nota(caracteristicas, "IA", "seguranca")),
            ("Confiabilidade do APP", _serie_nota(caracteristicas, "APP", "confiabilidade")),
            ("Confiabilidade da IA", _serie_nota(caracteristicas, "IA", "confiabilidade")),
        ],
        "testabilidade": [("Cobertura do APP", _serie_cobertura(produto, coberturas, "APP")),
                          ("Cobertura da IA", _serie_cobertura(produto, coberturas, "IA"))],
        "processo": [("Sucesso do pipeline (P1)", _serie_processo(processo, comparativo, "P1")),
                     ("Índice de processo (P)", _serie_processo(processo, comparativo, "P"))],
        "riscos": [("Riscos de grau Elevado", _serie_riscos(riscos_historico))],
        "pessoas": [("Contribuição por integrante", _sem_medida())],
    }

    resultado = []
    for questao in QUESTOES:
        das_series = [
            {"nome": nome, "valores": questao["limiar"]["valores"], "pontos": pontos}
            for nome, pontos in series[questao["id"]]
        ]
        medidos = [p for p in das_series[questao["destaque"]]["pontos"] if p["faixa"] != NAO_MEDIDA]
        resultado.append({**questao, "series": das_series,
                          "situacao": medidos[-1]["faixa"] if medidos else NAO_MEDIDA})
    return resultado


def resumo(questoes: List[Dict[str, Any]]) -> Dict[str, int]:
    """Quantas questões estão em cada faixa na última medida, para o topo do canvas."""
    contagem = {ADEQUADO: 0, ATENCAO: 0, CRITICO: 0, NAO_MEDIDA: 0}
    for questao in questoes:
        contagem[questao["situacao"]] = contagem.get(questao["situacao"], 0) + 1
    return contagem

