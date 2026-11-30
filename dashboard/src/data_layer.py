import os
import json
import glob
import statistics
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
from . import aceitacao, caracteristicas, processo, qualidade, semestre, uso_de_ia
from .config import MODO_PADRAO, RAW_DATA_DIR, RELEASES


def load_json_file(file_path: str) -> Any:
    """Lê um arquivo JSON com codificação UTF-8."""
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[DATA LAYER] Falha ao ler {file_path}: {e}")
        return None


ARQUIVO_ACEITACAO_MANUAL = "aceitacao_po_manual.json"


def get_zenhub_sprints_data() -> Tuple[List[Dict[str, Any]], bool]:
    """
    Carrega dados das sprints do ZenHub ou dados estruturados mock de fallback.
    Retorna uma tupla (dados, is_mock).

    Cada sprint real traz também `aguardando_pontos` e `aguardando_issues`: as histórias
    entregues que estão na coluna Aceitação PO (ver aceitacao.py), contadas uma vez só. Os pontos
    de uma história que o PO aceitou depois do fim da sprint voltam para a sprint de origem
    (`aceitos_depois_issues`).
    """
    zh_path = os.path.join(RAW_DATA_DIR, "zenhub_analytics.json")
    data = load_json_file(zh_path)

    if data and isinstance(data, dict):
        sprints = data.get("sprints_velocity", {})
        if sprints:
            result = []
            for name, info in sprints.items():
                sprint = {
                    "name": name,
                    "delivered_sp": float(info.get("delivered_story_points", info.get("delivered_sp", 0.0))),
                    "points_added": float(info.get("points_added", 0.0)),
                    "total_points": float(info.get("total_points", 0.0)),
                    "status": info.get("state", "CLOSED").upper(),
                    "start_at": info.get("start_at"),
                    "end_at": info.get("end_at"),
                }
                # Detalhe por issue (id e estimativa), presente só quando a coleta o obteve.
                if isinstance(info.get("issues"), list):
                    sprint["issues"] = info["issues"]
                    sprint["issues_total"] = info.get("issues_total")
                result.append(sprint)
            manual = aceitacao.numeros_manuais(
                load_json_file(os.path.join(RAW_DATA_DIR, ARQUIVO_ACEITACAO_MANUAL))
            )
            aceitacao.marcar_aguardando(result, manual=manual, coletada=data.get("colunas_coletadas"))
            aceitacao.atribuir_aceites_tardios(result)
            return result, False

    # Dados mock de exemplo: sprints de 14 dias com datas, para que o EVM por release
    # consiga atribuir cada sprint a uma release mesmo sem o arquivo real.
    def _exemplo(nome, entregues, total, inicio, fim, status):
        return {
            "name": nome, "delivered_sp": entregues, "points_added": 0.0,
            "total_points": total,
            "status": status, "start_at": inicio, "end_at": fim,
            "aguardando_pontos": 0.0, "aguardando_issues": [], "aceitacao_fonte": None,
            "estado_coletado": False,
        }

    mock_data = [
        _exemplo("Sprint 1", 10.0, 12.0, "2026-08-17T03:59:00Z", "2026-08-31T02:59:00Z", "CLOSED"),
        _exemplo("Sprint 2", 14.0, 16.0, "2026-08-31T03:59:00Z", "2026-09-14T02:59:00Z", "CLOSED"),
        _exemplo("Sprint 3", 13.0, 13.0, "2026-09-14T03:59:00Z", "2026-09-28T02:59:00Z", "CLOSED"),
        _exemplo("Sprint 4", 4.0, 16.0, "2026-09-28T03:59:00Z", "2026-10-12T02:59:00Z", "OPEN"),
        _exemplo("Sprint 5", 0.0, 0.0, "2026-10-12T03:59:00Z", "2026-10-26T02:59:00Z", "OPEN"),
    ]
    return mock_data, True


def get_risks_history() -> Dict[str, Any]:
    """
    Histórico de revisões por sprint e riscos concretizados (riscos_historico.json).

    Sem o arquivo, devolve listas vazias: o dashboard não inventa revisões nem ocorrências.
    """
    data = load_json_file(os.path.join(RAW_DATA_DIR, "riscos_historico.json"))
    if not isinstance(data, dict):
        return {"revisoes": [], "ocorrencias": [], "disponivel": False}
    return {
        "revisoes": data.get("revisoes") or [],
        "ocorrencias": data.get("ocorrencias") or [],
        "disponivel": True,
    }


def get_risks_data() -> Tuple[List[Dict[str, Any]], bool]:
    """
    Carrega os riscos mapeados do projeto ou dados estruturados mock de fallback.
    Retorna uma tupla (dados, is_mock).
    """
    risks_path = os.path.join(RAW_DATA_DIR, "riscos_analytics.json")
    data = load_json_file(risks_path)

    if data and isinstance(data, list):
        return data, False

    mock_risks = [
        {
            "id": "RSK-01",
            "titulo": "Complexidade de integração com modelo de Inteligência Artificial",
            "categoria": "Técnico",
            "probabilidade": 4,
            "impacto": 4,
            "estrategia": "Mitigar",
            "acao": "Desenvolver spikes e protótipos de integração nas Sprints iniciais."
        },
        {
            "id": "RSK-02",
            "titulo": "Atraso na validação de requisitos clínicos com o parceiro UNIEURO",
            "categoria": "Produto",
            "probabilidade": 3,
            "impacto": 4,
            "estrategia": "Prevenir",
            "acao": "Realizar reuniões quinzenais de alinhamento com os envolvidos."
        },
        {
            "id": "RSK-03",
            "titulo": "Curva de aprendizado da equipe MDS nas tecnologias Mobile/Web",
            "categoria": "Equipe",
            "probabilidade": 3,
            "impacto": 3,
            "estrategia": "Mitigar",
            "acao": "Pareamento técnico estruturado entre membros de EPS e MDS."
        },
        {
            "id": "RSK-04",
            "titulo": "Instabilidade ou limites de cota em serviços de nuvem e CI/CD",
            "categoria": "Infraestrutura",
            "probabilidade": 2,
            "impacto": 4,
            "estrategia": "Aceitar",
            "acao": "Monitorar uso de minutos do GitHub Actions."
        },
        {
            "id": "RSK-05",
            "titulo": "Sobrecarga de entregas concomitantes de outras disciplinas",
            "categoria": "Organizacional",
            "probabilidade": 4,
            "impacto": 3,
            "estrategia": "Monitorar",
            "acao": "Ajustar o planejamento de capacidade no Sprint Planning."
        }
    ]
    return mock_risks, True


def get_github_runs_data() -> Tuple[Dict[str, Any], bool]:
    """
    Carrega dados agregados das execuções de CI/CD do GitHub Actions ou dados mock.
    Retorna uma tupla (dados, is_mock).

    O tempo de execução usa a MEDIANA, não a média: execuções atípicas (ex: deploy do
    site que ficou horas aguardando) distorcem a média e não representam o tempo
    normal de feedback da esteira.
    """
    pattern = os.path.join(RAW_DATA_DIR, "GitHub_API-Runs-*.json")
    files = glob.glob(pattern)

    total_runs = 0
    success_runs = 0
    execucoes = []  # (created_at, duração em segundos)

    for fpath in files:
        data = load_json_file(fpath)
        if data and "workflow_runs" in data:
            for run in data["workflow_runs"]:
                total_runs += 1
                if run.get("conclusion") == "success":
                    success_runs += 1

                if "created_at" in run and "updated_at" in run:
                    try:
                        c_at = datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
                        u_at = datetime.fromisoformat(run["updated_at"].replace("Z", "+00:00"))
                        execucoes.append((c_at, (u_at - c_at).total_seconds()))
                    except Exception:
                        pass

    if total_runs == 0:
        mock_runs = {
            "total_runs": 28,
            "success_rate": 89.3,
            "median_duration_min": 0.6,
            "recent_feedback_series": [0.7, 0.6, 0.5, 0.6, 0.6]
        }
        return mock_runs, True

    execucoes.sort(key=lambda e: e[0])
    duracoes_min = [segundos / 60 for _, segundos in execucoes]
    mediana_min = statistics.median(duracoes_min) if duracoes_min else 0.0
    success_rate = (success_runs / total_runs * 100) if total_runs > 0 else 100.0

    real_runs = {
        "total_runs": total_runs,
        "success_rate": round(success_rate, 1),
        "median_duration_min": round(mediana_min, 1),
        "recent_feedback_series": [round(d, 1) for d in duracoes_min[-10:]]
    }
    return real_runs, False


def get_caracteristicas_data(
    raw_dir: str = RAW_DATA_DIR,
    releases: Optional[List[Dict[str, Any]]] = None,
    hoje: Optional[datetime] = None,
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Qualidade por característica (segurança, confiabilidade, manutenibilidade e testabilidade),
    por release, de cada repositório com `Sonar_API-Measures-*.json`. Sem arquivo legível, o
    repositório não aparece, e nenhum dado de exemplo é inventado.
    """
    resultado: Dict[str, List[Dict[str, Any]]] = {}
    for fpath in sorted(glob.glob(os.path.join(raw_dir, "Sonar_API-Measures-*.json"))):
        dados = load_json_file(fpath)
        if not isinstance(dados, dict) or "medidas" not in dados:
            continue
        repo = dados.get("repositorio") or os.path.basename(fpath)
        resultado[repo] = caracteristicas.calcular(
            caracteristicas.historico_por_metrica(dados), releases or RELEASES, hoje
        )
    return resultado


def get_sonar_metrics_data() -> Tuple[Dict[str, Any], bool]:
    """
    Carrega as métricas de qualidade de produto coletadas do SonarCloud ou
    dados mock de fallback.
    Retorna uma tupla (dados, is_mock).
    """
    pattern = os.path.join(RAW_DATA_DIR, "Sonar_API-Measures-*.json")
    files = glob.glob(pattern)

    resultado: Dict[str, Any] = {}

    for fpath in files:
        data = load_json_file(fpath)
        if not data or "medidas" not in data:
            continue

        repo = data.get("repositorio", os.path.basename(fpath))
        medidas = data.get("medidas", {})

        def _num(chave, padrao=0.0):
            try:
                return float(medidas[chave])
            except (KeyError, TypeError, ValueError):
                return padrao

        resultado[repo] = {
            "ncloc": int(_num("ncloc")),
            # Ausência de cobertura significa projeto sem testes, não cobertura zero
            # apurada: o SonarCloud simplesmente não devolve a métrica nesse caso.
            "coverage": _num("coverage", None) if "coverage" in medidas else None,
            "tests": int(_num("tests")),
            "bugs": int(_num("bugs")),
            "vulnerabilities": int(_num("vulnerabilities")),
            "code_smells": int(_num("code_smells")),
            "security_hotspots": int(_num("security_hotspots")),
            "duplicated_lines_density": _num("duplicated_lines_density"),
            "technical_debt_min": int(_num("sqale_index")),
            "maintainability_rating": _num("sqale_rating"),
            "reliability_rating": _num("reliability_rating"),
            "security_rating": _num("security_rating"),
            "quality_gate": medidas.get("alert_status"),
            "collected_at": data.get("coletado_em"),
            "history": data.get("historico", [])
        }

    if not resultado:
        mock_sonar = {
            "APP": {
                "ncloc": 2400, "coverage": 86.2, "tests": 48, "bugs": 1,
                "vulnerabilities": 0, "code_smells": 12, "security_hotspots": 0,
                "duplicated_lines_density": 1.4, "technical_debt_min": 55,
                "maintainability_rating": 1.0, "reliability_rating": 1.0,
                "security_rating": 1.0, "quality_gate": "OK",
                "collected_at": None, "history": []
            },
            "IA": {
                "ncloc": 1150, "coverage": 88.0, "tests": 31, "bugs": 0,
                "vulnerabilities": 0, "code_smells": 5, "security_hotspots": 0,
                "duplicated_lines_density": 0.8, "technical_debt_min": 20,
                "maintainability_rating": 1.0, "reliability_rating": 1.0,
                "security_rating": 1.0, "quality_gate": "OK",
                "collected_at": None, "history": []
            }
        }
        return mock_sonar, True

    return resultado, False


def get_latest_collection_timestamp() -> Optional[datetime]:
    """Data/hora da coleta mais recente entre as fontes reais em RAW_DATA_DIR.

    Cada fonte (Zenhub, GitHub, SonarCloud) grava seu próprio "coletado_em".
    Como elas podem ficar desatualizadas de forma independente (ex: um secret
    que expira só numa delas), mostrar a mais recente, e não "hoje", é o que
    de fato avisa quando algo parou de atualizar.
    """
    padroes = ["zenhub_analytics.json", "GitHub_API-Runs-*.json", "Sonar_API-Measures-*.json"]
    datas = []
    for padrao in padroes:
        for caminho in glob.glob(os.path.join(RAW_DATA_DIR, padrao)):
            dados = load_json_file(caminho)
            if not isinstance(dados, dict):
                continue
            bruta = dados.get("coletado_em")
            if not bruta:
                continue
            try:
                datas.append(datetime.fromisoformat(bruta.replace("Z", "+00:00")))
            except (TypeError, ValueError):
                continue
    return max(datas) if datas else None


def _ou_padrao(rotulo, calcular, padrao):
    """Executa o cálculo e devolve o padrão se ele falhar, para a aba não cair com um .json malformado."""
    try:
        return calcular()
    except Exception as e:
        print(f"[DATA LAYER] Falha ao calcular {rotulo}: {e}")
        return padrao


def get_semestre_data(pasta: str = RAW_DATA_DIR) -> Dict[str, Any]:
    """
    Entradas do planejado × realizado que não vêm das sprints: a publicação das tags do APP, a
    qualidade por release de APP e IA e as causas dos desvios escritas pela equipe
    (`desvios_semestre.json`). Sem o arquivo, o campo volta vazio ou None, e nada é inventado.
    """
    releases_app = load_json_file(os.path.join(pasta, "GitHub_API-Releases-APP.json"))
    publicacoes = None
    if isinstance(releases_app, dict) and isinstance(releases_app.get("releases"), list):
        publicacoes = {
            r.get("tag"): r.get("publicada_em") for r in releases_app["releases"] if isinstance(r, dict)
        }

    def _qualidade(repo):
        marcos = qualidade.por_marco(qualidade.avaliar_repositorio(repo, pasta))
        coberturas = {
            v["versao"]: v["base"].get("coverage") for v in qualidade.carregar_versoes(repo, pasta)
        }
        return semestre.qualidade_por_release(marcos, coberturas, repo) if coberturas else []

    desvios = load_json_file(os.path.join(pasta, "desvios_semestre.json"))
    lista = desvios.get("desvios") if isinstance(desvios, dict) else None
    return {
        "publicacoes": publicacoes,
        "qualidade": {
            repo: _ou_padrao(f"qualidade do semestre ({repo})", lambda r=repo: _qualidade(r), [])
            for repo in ("APP", "IA")
        },
        "desvios": [d for d in lista if isinstance(d, dict)] if isinstance(lista, list) else [],
    }


def get_uso_de_ia_data(pasta: str = RAW_DATA_DIR) -> Dict[str, Any]:
    """
    Retrospectiva do uso de IA (#143): as saídas registradas pela equipe em `uso_de_ia.json` e o
    rastro da IA nos repositórios. Sem o arquivo, as listas voltam vazias e nada é inventado.
    """
    dados = load_json_file(os.path.join(pasta, "uso_de_ia.json"))
    if not isinstance(dados, dict):
        dados = {}
    return {
        "atualizado_em": dados.get("atualizado_em"),
        "saidas": uso_de_ia.validas(dados.get("saidas")),
        "rastro": uso_de_ia.rastro(dados.get("rastro_nos_repositorios")),
    }


def get_qrapids_data(pasta: str = RAW_DATA_DIR, modo: str = MODO_PADRAO) -> Dict[str, Any]:
    """
    Q-Rapids do produto, indicadores de processo e comparação R1 x R2 do DA-R2.

    Os cálculos ficam em `qualidade.py` e `processo.py`; aqui só se lê e se protege a
    aba. `modo` escolhe se os pontos entregues do processo incluem as histórias em Aceitação PO. Não há dado simulado: sem os arquivos, `disponivel` é False e as listas
    voltam vazias, porque um índice inventado seria lido como resultado real.
    """
    produto = {}
    for repo in ("APP", "IA"):
        avaliacoes = _ou_padrao(f"Q-Rapids {repo}", lambda: qualidade.avaliar_repositorio(repo, pasta), [])
        produto[repo] = {
            "avaliacoes": avaliacoes,
            "marcos": _ou_padrao(f"marcos {repo}", lambda: qualidade.por_marco(avaliacoes), {}),
            "quedas": _ou_padrao(f"quedas {repo}", lambda: qualidade.quedas(avaliacoes), []),
        }

    indicadores = _ou_padrao("indicadores de processo", lambda: processo.indicadores_por_release(pasta, modo), {})
    comparativo = _ou_padrao("comparativo R1 x R2", lambda: processo.comparativo(pasta, modo), {})
    prp = _ou_padrao("variação do PRP", lambda: processo.variacao_do_prp(pasta, modo), [])
    disponivel = bool(
        indicadores or comparativo or any(item["avaliacoes"] for item in produto.values())
    )
    return {
        "disponivel": disponivel,
        "produto": produto,
        "processo": indicadores,
        "comparativo": comparativo,
        "prp": prp,
    }


def get_coberturas_por_versao(pasta: str = RAW_DATA_DIR) -> Dict[str, Dict[str, float]]:
    """
    Cobertura de testes de cada versão medida de APP e IA, {repositório: {versão: %}}, lida do .json de
    cada release. O Canvas Analytics a usa na versão de cada release, como o índice Q. Sem os
    arquivos, o repositório volta vazio, e a cobertura aparece como não medida.
    """
    def _do_repositorio(repo):
        return {
            v["versao"]: v["base"]["coverage"]
            for v in qualidade.carregar_versoes(repo, pasta)
            if v.get("base", {}).get("coverage") is not None
        }

    return {repo: _ou_padrao(f"cobertura por versão ({repo})", lambda r=repo: _do_repositorio(r), {})
            for repo in ("APP", "IA")}
