import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from src import canvas
from src.aceitacao import pontos_entregues
from src.canvas_html import COR_DA_FAIXA, html_das_tarefas, html_do_canvas, html_do_resumo, html_do_titulo
from src.config import (
    FAIXAS_INDICE_EVM,
    MODO_ACEITAS,
    MODO_ENTREGUES,
    MODO_PADRAO,
    ORGANIZATION,
    PROJECT_PREFIX,
    RELEASES,
    RELEASES_DO_SEMESTRE,
    ROTULOS_MODO,
    ROTULOS_IMPACTO,
    ROTULOS_PROBABILIDADE,
    FAIXAS_RISCO,
    THEME_COLORS,
    REPOS_CONFIG
)
from src.theme import apply_custom_theme, render_kpi, get_plotly_layout
from src.data_layer import (
    get_coberturas_por_versao,
    get_zenhub_sprints_data,
    get_risks_data,
    get_risks_history,
    get_github_runs_data,
    get_caracteristicas_data,
    get_sonar_metrics_data,
    get_qrapids_data,
    get_semestre_data,
    get_uso_de_ia_data,
    get_latest_collection_timestamp
)
from src.metrics import (
    classificar_indice,
    comparar_modos,
    compute_release_evm,
    process_risks_summary,
    revisoes_realizadas,
    tabela_historico_riscos,
)
from src import semestre
from src import uso_de_ia
from src.processo import INDICADORES
from src.qualidade import BRASILIA, FAIXA_ADEQUADA, FAIXA_ATENCAO, METRICAS, QUEDA_RELEVANTE, faixa
from src.templates import (
    aviso_estado_nao_coletado,
    aviso_modo_entregues,
    arquivos_fora_do_limiar,
    cartao_caracteristica,
    cor_da_faixa,
    dados_dos_indices,
    dados_escopo_e_tempo,
    formatar_indice,
    leitura_escopo_e_tempo,
    marcos_sem_medida,
    rotulo_do_marco,
    serie_do_indice,
    tabela_caracteristicas,
    tabela_comparativo,
    tabela_custo_semestre,
    tabela_datas_releases,
    tabela_datas_sprints,
    tabela_escopo_semestre,
    tabela_qualidade_semestre,
    tabela_detalhe,
    tabela_lado_a_lado,
    tabela_de_custo_por_release,
    tabela_processo,
    tabela_qrapids,
)

RATING_LETTERS = {1.0: "A", 2.0: "B", 3.0: "C", 4.0: "D", 5.0: "E"}


def rating_to_letter(value) -> str:
    """Converte a nota numérica do SonarCloud (1.0-5.0) para a letra A-E."""
    try:
        return RATING_LETTERS.get(round(float(value)), "N/A")
    except (TypeError, ValueError):
        return "N/A"


def filter_started_sprints(sprints: list) -> list:
    """Remove sprints cujo início ainda não chegou.

    O Zenhub devolve todas as sprints recorrentes já agendadas no workspace,
    inclusive as que só começam daqui a meses. Sem esse filtro o burnup/velocity
    esticaria até essas datas futuras. Sprints sem `start_at` (dado mock antigo)
    são mantidas, já que nesse caso não há como avaliar se já começaram.
    """
    hoje = datetime.now(timezone.utc)
    resultado = []
    for s in sprints:
        start_at = s.get("start_at")
        if not start_at:
            resultado.append(s)
            continue
        try:
            inicio = datetime.fromisoformat(start_at.replace("Z", "+00:00"))
        except (TypeError, ValueError):
            resultado.append(s)
            continue
        if inicio <= hoje:
            resultado.append(s)
    return resultado

PLOTLY_CONFIG = {"displaylogo": False, "responsive": True}


def agora_brasilia() -> datetime:
    """Data/hora atual no fuso de Brasília, para nomes de arquivo e carimbos de tempo."""
    return datetime.now(ZoneInfo("America/Sao_Paulo"))


def formatar_data_brasilia(valor) -> str:
    """Formata um timestamp (datetime ou string ISO) como dd/mm/aaaa HH:MM no horário de Brasília."""
    if not valor:
        return "N/A"
    dt = valor
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return "N/A"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y %H:%M")


def render_header():
    """Renderiza o cabeçalho executivo do dashboard."""
    ultima_coleta = get_latest_collection_timestamp()
    if ultima_coleta:
        texto_atualizacao = f"Atualizado em: {formatar_data_brasilia(ultima_coleta)} (horário de Brasília, última coleta real)"
    else:
        texto_atualizacao = "Atualizado em: dados de exemplo. Nenhuma coleta real encontrada em analytics-raw-data/"
    st.caption(texto_atualizacao)
    st.markdown(f"""
    <div class="hero-header">
        <div class="hero-title">Painel Analítico e Decisório — {PROJECT_PREFIX}</div>
        <div class="hero-sub">Engenharia de Produto de Software · Universidade de Brasília (UnB / FGA) · 2026.2</div>
        <div class="hero-badge">Release 1 (DA-R1) · Governança Ágil, EVM e Riscos</div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar() -> str:
    """
    Barra lateral: a escolha do que conta como ponto entregue e os metadados do projeto.
    Devolve o modo escolhido, que vale para EVM, velocity, burnup, burndown e processo.
    """
    st.sidebar.markdown("### Pontos entregues")
    modos = list(ROTULOS_MODO)
    modo = st.sidebar.radio(
        "O que conta como entregue:",
        options=modos,
        index=modos.index(MODO_PADRAO),
        format_func=lambda m: ROTULOS_MODO[m],
        key="modo_pontos",
        help="Uma história só é fechada depois do aceite do PO. \"Somente aceitas\" conta só as "
             "fechadas. \"Aceitas + em Aceitação PO\" conta também as da coluna Aceitação PO do "
             "ZenHub: o código foi entregue e o aceite está pendente. A escolha vale para o EVM, "
             "a velocity, o burnup, o burndown e os indicadores de processo."
    )
    st.sidebar.caption("Os dois valores aparecem sempre separados nas tabelas e nos cartões.")
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Governança do Projeto")
    st.sidebar.info(f"**Organização:** `{ORGANIZATION}`\n\n**Projeto:** `{PROJECT_PREFIX}`")

    st.sidebar.markdown("---")
    st.sidebar.caption("Repositórios Integrados:\n- `-DOCS` (Documentação e Analytics)\n- `-IA` (Módulo de Inteligência Artificial)\n- `-APP` (Aplicação Mobile)")
    return modo


def render_mock_alert(metric_name: str, file_name: str):
    """Exibe alerta visual informativo quando os dados ainda são mockados."""
    st.warning(
        f"Aviso: Exibindo dados simulados (mock) para **{metric_name}**. "
        f"O arquivo `{file_name}` ainda não foi gerado pela esteira de CI/CD em `analytics-raw-data/`."
    )


def _layout_barras(titulo: str, y_title: str, height: int) -> dict:
    """Layout para barras agrupadas: afasta a legenda para não cobrir os rótulos do eixo."""
    layout = get_plotly_layout(titulo, height=height, y_title=y_title)
    layout["legend"]["y"] = -0.32
    layout["margin"]["b"] = 105
    layout["barmode"] = "group"
    return layout


def _formatar_release(r: dict) -> str:
    return f"{r['id']} ({r['inicio']:%d/%m} a {r['fim']:%d/%m})"


def _rotulo_em_frase(modo: str) -> str:
    """Rótulo do modo no meio de uma frase: só a primeira letra vira minúscula, para "PO" continuar "PO"."""
    rotulo = ROTULOS_MODO[modo]
    return rotulo[0].lower() + rotulo[1:]


def _render_aviso_do_modo(r: dict, modo: str):
    """Diz qual modo de pontos está valendo e quanto ele soma, para ninguém ler o número sem saber a regra."""
    em_aceitacao = len(r["em_aceitacao"])
    if r["aceitacao_fonte"] == "zenhub" and not r["estado_coletado"]:
        st.warning(aviso_estado_nao_coletado())
    if r["aceitacao_fonte"] is None:
        st.warning(
            "A coluna Aceitação PO ainda não foi coletada do ZenHub, então os dois modos mostram o mesmo "
            "valor: só as histórias aceitas. Ela passa a aparecer na próxima coleta de métricas."
        )
    elif modo == MODO_ENTREGUES:
        st.info(aviso_modo_entregues(ROTULOS_MODO[modo], r["rpc_aceito"], r["rpc_aguardando"], em_aceitacao))
    else:
        st.caption(
            f"Modo: {_rotulo_em_frase(modo)}. {r['rpc_aguardando']:.0f} SP de {em_aceitacao} história(s) "
            "em Aceitação PO ficam fora da conta. Para incluí-los, mude a opção na barra lateral."
        )


def _render_historias_em_aceitacao(r: dict):
    """Lista as histórias da release que estão em Aceitação PO, para conferir o que entra no modo entregues."""
    historias = r["em_aceitacao"]
    titulo = f"Histórias em Aceitação PO nesta release ({len(historias)}, {r['rpc_aguardando']:.0f} SP)"
    with st.expander(titulo):
        if r["aceitacao_fonte"] is None:
            st.markdown("A coluna Aceitação PO ainda não foi coletada.")
            return
        if not historias:
            st.markdown("Nenhuma história desta release está em Aceitação PO.")
            return
        tabela = pd.DataFrame([
            {"História": f"#{h['numero']}" if h.get("numero") is not None else "sem número",
             "Pontos (SP)": f"{h['estimativa']:.0f}", "Sprint": h.get("sprint") or "-"}
            for h in sorted(historias, key=lambda h: (h.get("numero") is None, h.get("numero") or 0))
        ])
        st.dataframe(tabela, use_container_width=True, hide_index=True)
        origem = "coluna do ZenHub" if r["aceitacao_fonte"] == "zenhub" else "lista manual (`aceitacao_po_manual.json`)"
        st.caption(
            f"Fonte: {origem}. Cada história conta uma vez, na sprint em que foi cotada. "
            "História sem estimativa vale 0 ponto."
        )


def _render_aceites_tardios(sprints: list):
    """Lista as histórias que o PO aceitou depois do fim da sprint e que contam na sprint de origem."""
    com_aceite = [s for s in sprints if s.get("aceitos_depois_issues")]
    if not com_aceite:
        return
    for s in com_aceite:
        historias = s["aceitos_depois_issues"]
        st.caption(
            f"{s['name']}: {s['aceitos_depois_pontos']:.0f} SP de {len(historias)} história(s) foram aceitas pelo PO "
            "depois do fim da sprint e contam nela."
        )
    with st.expander("Histórias aceitas depois do fim da sprint"):
        tabela = pd.DataFrame([
            {"História": f"#{h['numero']}" if h.get("numero") is not None else "sem número",
             "Pontos (SP)": f"{h['estimativa']:.0f}", "Conta na": s["name"],
             "Aceita na": h.get("sprint") or "-", "Aceite em": formatar_data_brasilia(h.get("fechada_em"))}
            for s in com_aceite
            for h in sorted(s["aceitos_depois_issues"], key=lambda h: h.get("numero") or 0)
        ])
        st.dataframe(tabela, use_container_width=True, hide_index=True)
        st.caption(
            "Regra: a história fechada que esperou o PO volta para a sprint em que foi cotada, a "
            "primeira em que aparece com estimativa. O ZenHub a contaria na sprint em que ela fechou. "
            "Os totais do projeto não mudam."
        )


def _render_lado_a_lado(comparacao: list, release_id: str):
    """Aceitas e entregues lado a lado, para discutir escopo e tempo sem trocar a opção da barra lateral."""
    st.markdown("#### Aceitas × entregues, lado a lado")
    linha = next((r for r in comparacao if r["id"] == release_id), None)
    if linha is None:
        return
    st.caption(leitura_escopo_e_tempo(linha))
    st.dataframe(tabela_lado_a_lado(linha), use_container_width=True, hide_index=True)

    dados = dados_escopo_e_tempo(comparacao)
    if dados["releases"]:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=dados["releases"], y=dados["aceitas"], name="Escopo aceito",
            marker=dict(color="#38BDF8"), text=[f"{v:.0f}%" for v in dados["aceitas"]], textposition="outside",
            hovertemplate="<b>%{x}</b><br>Escopo aceito: %{y:.0f}%<extra></extra>"
        ))
        fig.add_trace(go.Bar(
            x=dados["releases"], y=dados["entregues"], name="Escopo entregue (com Aceitação PO)",
            marker=dict(color="#FBBF24", pattern=dict(shape="/")),
            text=[f"{v:.0f}%" for v in dados["entregues"]], textposition="outside",
            hovertemplate="<b>%{x}</b><br>Escopo entregue: %{y:.0f}%<extra></extra>"
        ))
        fig.add_trace(go.Scatter(
            x=dados["releases"], y=dados["prazo"], name="Prazo decorrido", mode="markers",
            marker=dict(symbol="diamond", size=12, color="#F87171", line=dict(width=1, color="#FFFFFF")),
            hovertemplate="<b>%{x}</b><br>Prazo decorrido: %{y:.0f}%<extra></extra>"
        ))
        layout = get_plotly_layout("Escopo entregue e prazo decorrido por release (%)", height=340, y_title="% da release")
        layout["barmode"] = "group"
        layout["legend"]["y"] = -0.25
        fig.update_layout(layout)
        fig.update_yaxes(range=[0, 115], ticksuffix="%")
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)
    with st.expander("Como usar esta comparação"):
        st.markdown(
            "O **prazo decorrido** (losango) é a fração dos dias da release que já passou, e as barras são a "
            "fração do escopo planejado que está pronta. Barra abaixo do losango significa menos escopo do que o "
            "prazo pede. A barra de **escopo aceito** só conta o que o PO validou. A de **escopo entregue** soma "
            "também o que está em Aceitação PO. Quando só a segunda acompanha o losango, o atraso nos índices "
            "vem da espera do aceite e não do desenvolvimento. Os dois números são os do EVM, no modo escolhido "
            "na barra lateral ou no outro."
        )


def _render_grafico_de_custo(evm: dict, selecionada: dict):
    """Curva de PV, AC e EV acumulados do projeto, com as releases marcadas e a escolhida em destaque."""
    curva = evm["curva"]
    releases = evm["releases"]
    st.markdown("#### Valor Planejado, Custo e Valor Agregado ao Longo do Projeto")
    if not curva:
        st.info("O projeto ainda não começou, então não há curva de custo.")
        return

    datas = [p["data"].isoformat() for p in curva]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=datas, y=[p["pv"] for p in curva], name="PV (Planejado)", mode="lines",
        line=dict(color="#94A3B8", width=3),
        hovertemplate="%{x|%d/%m/%Y}<br>Planejado: R$ %{y:,.2f}<extra></extra>"
    ))
    fig.add_trace(go.Scatter(
        x=datas, y=[p["ac"] for p in curva], name="AC (Custo, estimado = PV)", mode="lines",
        line=dict(color="#FBBF24", width=3, dash="dot"),
        hovertemplate="%{x|%d/%m/%Y}<br>Custo estimado: R$ %{y:,.2f}<extra></extra>"
    ))
    fig.add_trace(go.Scatter(
        x=datas, y=[p["ev"] for p in curva], name="EV (Entregue)", mode="lines+markers",
        line=dict(color="#38BDF8", width=3.5), marker=dict(size=6),
        hovertemplate="%{x|%d/%m/%Y}<br>Entregue: R$ %{y:,.2f}<extra></extra>"
    ))
    # Cada release no eixo do tempo; a escolhida acima fica sombreada.
    for rel in releases:
        destaque = rel["id"] == selecionada["id"]
        fig.add_shape(type="rect", xref="x", yref="paper", y0=0, y1=1,
                      x0=rel["inicio"].isoformat(), x1=rel["fim"].isoformat(),
                      fillcolor="rgba(56, 189, 248, 0.08)" if destaque else "rgba(0,0,0,0)",
                      line=dict(color="rgba(148, 163, 184, 0.45)", width=1, dash="dot"), layer="below")
        fig.add_annotation(x=rel["inicio"].isoformat(), xanchor="left", yref="paper", y=1.0, yanchor="bottom",
                           text=f"<b>{rel['id']}</b>", showarrow=False,
                           font=dict(size=12, color="#94A3B8"))
    fig.update_layout(get_plotly_layout("PV, AC e EV acumulados do projeto", height=420, y_title="R$"))
    # O eixo do tempo em dia/mês, sem o "Aug 9" que o Plotly escolheria em inglês.
    fig.update_layout(xaxis=dict(tickformat="%d/%m"), yaxis=dict(tickprefix="R$ ", rangemode="tozero"))
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    ultimo = curva[-1]
    st.caption(
        # O cifrão do Streamlit abre uma fórmula; o `\\$` imprime o "R$".
        f"Hoje, no projeto todo: planejado R\\$ {ultimo['pv']:,.2f}, entregue R\\$ {ultimo['ev']:,.2f}. "
        "O custo é estimado pela linha de base, por isso a linha do AC acompanha a do PV."
    )
    st.dataframe(tabela_de_custo_por_release(releases), use_container_width=True, hide_index=True)
    st.caption(
        "O custo de uma release e o acumulado do projeto são valores diferentes. A R1 é a maior porque "
        "inclui a compra dos computadores, feita uma única vez (Plano de Custos, seção 5)."
    )
    with st.expander("O que este gráfico mostra?"):
        st.markdown(
            "As três linhas somam o projeto inteiro e crescem com o tempo. O **PV** sobe todo dia, porque "
            "mede quanto do orçamento já deveria estar entregue. O **EV** só sobe quando histórias são "
            "entregues, e no modo \"somente aceitas\" só quando o PO as aceita. O **AC** é o custo: como ainda "
            "não há custo real apurado, ele é estimado e fica igual ao PV, por isso as duas linhas se "
            "sobrepõem. Leitura: EV abaixo do PV significa que se entregou menos do que o planejado até "
            "aquela data; EV acima, mais. Uma linha de EV parada em zero indica espera de aceite, e não "
            "necessariamente que o time não produziu. O retângulo marca cada release, e o mais claro é a "
            "release escolhida acima."
        )


def _render_grafico_dos_indices(releases: list):
    """SPI e CPI por release, com a referência 1,0, as faixas do plano e a explicação dos três casos."""
    dados = dados_dos_indices(releases)
    st.markdown("#### Índices de Desempenho SPI e CPI por Release")
    if not dados["releases"]:
        st.info("Nenhuma release tem pontos estimados suficientes para calcular SPI e CPI.")
        return

    fig = go.Figure()
    adequado, atencao = FAIXAS_INDICE_EVM
    topo = dados["topo"]
    for y0, y1, cor in ((0, atencao, "248, 113, 113"), (atencao, adequado, "251, 191, 36"), (adequado, topo, "52, 211, 153")):
        fig.add_shape(type="rect", xref="paper", yref="y", x0=0, x1=1, y0=y0, y1=y1,
                      fillcolor=f"rgba({cor}, 0.10)", line=dict(width=0), layer="below")
    if dados["iguais"]:
        fig.add_trace(go.Bar(
            x=dados["releases"], y=dados["spi"], name="SPI e CPI (iguais)", marker=dict(color="#38BDF8"),
            text=dados["rotulos_spi"], textposition="outside", cliponaxis=False,
            hovertemplate="<b>%{x}</b><br>SPI e CPI: %{y:.2f}<extra></extra>"
        ))
    else:
        fig.add_trace(go.Bar(
            x=dados["releases"], y=dados["spi"], name="SPI (Cronograma)", marker=dict(color="#FBBF24"),
            text=dados["rotulos_spi"], textposition="outside", cliponaxis=False,
            hovertemplate="<b>%{x}</b><br>SPI: %{y:.2f}<extra></extra>"
        ))
        fig.add_trace(go.Bar(
            x=dados["releases"], y=dados["cpi"], name="CPI (Custo)", marker=dict(color="#34D399"),
            text=dados["rotulos_cpi"], textposition="outside", cliponaxis=False,
            hovertemplate="<b>%{x}</b><br>CPI: %{y:.2f}<extra></extra>"
        ))
    fig.add_hline(y=1.0, line_dash="dot", line_color="#CBD5E1", annotation_text="1.0 = como planejado",
                  annotation_position="top left")
    fig.update_layout(_layout_barras("SPI e CPI por Release", "Índice (1.0 = planejado)", 400))
    fig.update_layout(yaxis=dict(range=[0, topo], rangemode="tozero"))
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    st.info(
        "O custo real ainda não é apurado: o AC é estimado pela linha de base (PPC × BAC). Por isso o CPI é "
        "sempre igual ao SPI e ainda não traz informação nova. Ele só passa a divergir quando o custo real "
        "for registrado." if dados["iguais"] else
        "SPI e CPI já divergem: o custo real foi registrado e o AC deixou de ser só a estimativa da linha de base."
    )
    with st.expander("Como ler o SPI e o CPI"):
        st.markdown(
            "São razões, não pontos: **1.0 é o planejado**. Os três casos:\n\n"
            "- **Abaixo de 1.0:** entregou-se menos do que o planejado até hoje (SPI) ou o valor entregue "
            "está abaixo do que se gastou (CPI).\n"
            "- **Igual a 1.0:** exatamente como planejado.\n"
            "- **Acima de 1.0:** entregou-se mais do que o planejado, ou a um custo menor.\n\n"
            "O fundo colorido segue o Plano de Custos (seção 6): **Adequado** a partir de 0.90, **Atenção** de "
            "0.80 a 0.89 e **Crítico** abaixo de 0.80. As barras partem do zero. Índice 0 não é uma barra que "
            "\"subiu\": significa que nenhuma história foi aceita ainda. Enquanto o PO não aceita, o EV fica em "
            "zero e o rótulo diz \"aguardando aceite\": é espera, e não atraso do time."
        )


_COR_DO_INDICE = {
    "Adequado": THEME_COLORS["secondary"],
    "Atenção": THEME_COLORS["warning"],
    "Crítico": THEME_COLORS["danger"],
}


def _cor_do_indice(valor, sem_entrega: bool) -> str:
    """Cor do cartão de SPI ou CPI pelas faixas do Plano de Custos; sem valor ou sem entrega, a neutra."""
    estado = None if sem_entrega else classificar_indice(valor)
    return _COR_DO_INDICE.get(estado, THEME_COLORS["accent"])


def _subtexto_do_indice(formula: str, valor, sem_entrega: bool) -> str:
    if sem_entrega:
        return f"{formula}, aguardando aceite do PO"
    estado = classificar_indice(valor)
    return f"{formula}, {estado}" if estado else formula


def render_evm_tab(evm: dict, velocity_sprints: list, is_mock: bool, modo: str = MODO_PADRAO,
                   comparacao: list = None):
    """Renderiza a aba do Agile EVM por release, com burn de pontos e velocity."""
    if is_mock:
        render_mock_alert("Sprints e Agile EVM", "zenhub_analytics.json")

    st.markdown("### Desempenho de Prazo e Custos por Release (Agile EVM)")
    st.caption(
        "O EVM é calculado por release, com o orçamento (BAC) de cada release do Plano de Custos e "
        "os pontos reais do ZenHub. A única escolha é o que conta como ponto entregue (barra lateral): "
        "só as histórias aceitas ou também as que estão em Aceitação PO."
    )

    with st.expander("Como funciona o Agile EVM e como ler os índices"):
        st.markdown(
            "O Agile EVM compara, em reais, o que estava planejado com o que foi entregue e gasto. "
            "Ele é calculado por release porque é a release que tem orçamento e escopo próprios.\n\n"
            "- **BAC:** orçamento da release, vindo do Plano de Custos.\n"
            "- **PRP:** pontos de história planejados para a release, contando cada história uma "
            "só vez mesmo que ela passe de uma sprint para a seguinte.\n"
            "- **RPC:** pontos de história já entregues. Uma história só é fechada depois do aceite do "
            "PO. Por isso o RPC tem duas partes: os pontos **aceitos** (histórias fechadas) e os das "
            "histórias **em Aceitação PO**, com o código entregue e o aceite pendente. A barra lateral "
            "escolhe se a segunda parte entra no RPC e, portanto, no EV, no SPI e no CPI.\n"
            "- **PPC:** fração dos dias da release já decorrida. **APC:** RPC dividido pelo PRP.\n"
            "- **PV** = PPC × BAC, o valor que deveria estar entregue. **EV** = APC × BAC, o valor "
            "realmente entregue. **AC:** custo incorrido.\n"
            "- **SPI** = EV ÷ PV (prazo) e **CPI** = EV ÷ AC (custo). Abaixo de 1,0 há atraso ou "
            "custo acima do valor entregue; acima de 1,0, o contrário.\n\n"
            "**Limitações a considerar na leitura:**\n\n"
            "- O PRP só é confiável se todas as histórias da release estiverem estimadas.\n"
            "- No modo \"somente aceitas\", enquanto o PO não aceita as histórias o RPC fica em zero e "
            "EV, SPI e CPI saem zerados: isso indica espera de aceite e não, necessariamente, atraso do time. "
            "No modo \"aceitas + em Aceitação PO\", o número mostra o trabalho entregue, mas ainda não "
            "validado: uma história pode voltar para desenvolvimento se o PO pedir mudanças.\n"
            "- A coluna Aceitação PO é lida no momento da coleta. Uma história que sai dela (aceita ou "
            "devolvida) muda o número na coleta seguinte.\n"
            "- Ainda não há custo real apurado, então o AC é estimado pela linha de base de custo "
            "(PPC × BAC). Por isso o CPI coincide com o SPI até que o custo real seja registrado.\n"
            "- Uma sprint nem sempre coincide com os limites da release. Cada sprint é atribuída à "
            "release em que ela termina.\n"
            "- Releases que ainda não começaram não aparecem: só há o que medir depois da data de início."
        )

    releases = evm["releases"]
    ids = [r["id"] for r in releases]
    escolhido = st.radio(
        "Release:",
        options=ids,
        index=ids.index(evm["atual"]),
        format_func=lambda i: _formatar_release(next(r for r in releases if r["id"] == i)),
        horizontal=True,
        key="evm_release_selector"
    )
    r = next(x for x in releases if x["id"] == escolhido)

    _render_aviso_do_modo(r, modo)
    sem_entrega = r["prp"] > 0 and r["rpc"] <= 0
    if sem_entrega and not (modo == MODO_ACEITAS and r["rpc_aguardando"] > 0):
        st.info(
            "Nenhuma história desta release foi entregue até agora"
            + (", nem está em Aceitação PO" if modo == MODO_ENTREGUES and r["aceitacao_fonte"] else "")
            + ". Uma história só conta como aceita depois do aceite do PO, então enquanto isso o RPC e o "
            "EV ficam em zero e o SPI e o CPI saem zerados. Isso indica espera de aceite, e não "
            "necessariamente atraso do time."
        )
    if r["prp_aproximado"]:
        st.caption(
            "PRP aproximado: o detalhe por história ainda não foi coletado, então os pontos de uma "
            "história que passou de uma sprint para a seguinte podem estar contados mais de uma vez. "
            "O valor se corrige na próxima coleta de métricas."
        )

    if r["prp"] <= 0:
        st.warning(
            "Nenhum ponto estimado nas sprints desta release. Sem o PRP não é possível calcular "
            "o valor entregue (EV) nem os índices."
        )

    row1_c1, row1_c2, row1_c3 = st.columns(3)
    with row1_c1:
        render_kpi(
            "BAC da Release", f"R$ {r['bac']:,.2f}", f"Orçamento da {r['id']}", THEME_COLORS["primary"],
            help_text="Orçamento total da release, vindo do Plano de Custos. É fixo durante a "
                      "execução: só muda por uma mudança formal aprovada, nunca por variações de "
                      "desempenho."
        )
    with row1_c2:
        render_kpi(
            "PV (Valor Planejado)", f"R$ {r['pv']:,.2f}", f"{r['ppc'] * 100:.0f}% do prazo decorrido", THEME_COLORS["accent"],
            help_text="Quanto do orçamento já deveria ter sido entregue neste ponto do prazo da "
                      "release. É o percentual do prazo decorrido (PPC) aplicado ao BAC."
        )
    with row1_c3:
        ev_txt = "N/A" if r["ev"] is None else f"R$ {r['ev']:,.2f}"
        render_kpi(
            "EV (Valor Agregado)", ev_txt,
            "Entregue, incluindo Aceitação PO" if modo == MODO_ENTREGUES else "Entregue e aceito",
            THEME_COLORS["primary"],
            help_text="Valor do trabalho já entregue, convertido em reais pela fração do escopo "
                      "concluído (APC) aplicada ao BAC. No modo \"somente aceitas\" conta só o que o PO "
                      "aceitou; no modo \"aceitas + em Aceitação PO\" conta também o que aguarda o aceite. "
                      "Mede o que foi produzido, não o que foi gasto. Sem pontos estimados, não pode "
                      "ser calculado."
        )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    row2_c1, row2_c2, row2_c3 = st.columns(3)
    with row2_c1:
        spi = r["spi"]
        render_kpi(
            "SPI (Cronograma)", "N/A" if spi is None else f"{spi:.2f}",
            _subtexto_do_indice("EV ÷ PV", spi, sem_entrega), _cor_do_indice(spi, sem_entrega),
            help_text="SPI = EV ÷ PV. Compara o valor entregue com o que deveria ter sido entregue "
                      "até este ponto do prazo. 1.0 é o planejado; abaixo, entregou-se menos; acima, "
                      "mais. Pelo Plano de Custos: Adequado a partir de 0.90, Atenção de 0.80 a 0.89 "
                      "e Crítico abaixo de 0.80."
        )
    with row2_c2:
        cpi = r["cpi"]
        render_kpi(
            "CPI (Custo)", "N/A" if cpi is None else f"{cpi:.2f}",
            _subtexto_do_indice("EV ÷ AC, AC estimado", cpi, sem_entrega), _cor_do_indice(cpi, sem_entrega),
            help_text="CPI = EV ÷ AC. Compara o valor entregue com o quanto foi gasto para "
                      "entregá-lo. Aqui o AC é estimado pela linha de base de custo, então o CPI "
                      "coincide com o SPI até que haja custo real apurado. As faixas são as mesmas do SPI."
        )
    with row2_c3:
        apc_txt = f"{r['rpc']:.0f} de {r['prp']:.0f} SP"
        detalhe = (f"{r['rpc_aceito']:.0f} aceitos + {r['rpc_aguardando']:.0f} em aceitação"
                   if modo == MODO_ENTREGUES
                   else f"{r['rpc_aceito']:.0f} aceitos ({r['rpc_aguardando']:.0f} em aceitação fora)")
        render_kpi(
            "Escopo Entregue", apc_txt, detalhe, THEME_COLORS["secondary"],
            help_text="Pontos de história entregues (RPC) sobre os pontos planejados para a "
                      "release (PRP). O RPC separa os pontos aceitos dos que estão em Aceitação PO, e o "
                      "modo da barra lateral escolhe se os segundos entram. O PRP só é confiável quando "
                      "todas as histórias estão estimadas."
        )

    _render_historias_em_aceitacao(r)

    if comparacao:
        _render_lado_a_lado(comparacao, r["id"])

    st.markdown("<br>", unsafe_allow_html=True)

    _render_grafico_de_custo(evm, r)
    _render_grafico_dos_indices(releases)

    serie = r["serie"]
    st.markdown(f"#### Burnup e Burndown de Pontos da {r['id']}")
    if serie:
        rotulos = [p["sprint"] for p in serie]
        fig_up = go.Figure()
        if modo == MODO_ENTREGUES:
            fig_up.add_trace(go.Scatter(
                x=rotulos, y=[p["entregue_acum"] for p in serie], name="Aceitos + em aceitação (acumulado)",
                mode="lines+markers", fill="tozeroy", fillcolor="rgba(251, 191, 36, 0.12)",
                line=dict(color="#FBBF24", width=3, dash="dot"),
                hovertemplate="<b>%{x}</b><br>Aceitos + em aceitação: %{y:.0f} SP<extra></extra>"
            ))
        fig_up.add_trace(go.Scatter(
            x=rotulos, y=[p["aceito_acum"] for p in serie], name="Pontos aceitos (acumulado)",
            mode="lines+markers", fill="tozeroy", fillcolor="rgba(56, 189, 248, 0.15)",
            line=dict(color="#38BDF8", width=3),
            hovertemplate="<b>%{x}</b><br>Aceitos: %{y:.0f} SP<extra></extra>"
        ))
        fig_up.add_hline(y=r["prp"], line_dash="dash", line_color="#94A3B8",
                         annotation_text=f"Escopo planejado (PRP): {r['prp']:.0f} SP")
        fig_up.update_layout(get_plotly_layout(f"Burnup de Pontos da {r['id']}", height=360, y_title="Story Points"))
        st.plotly_chart(fig_up, use_container_width=True, config=PLOTLY_CONFIG)

        fig_down = go.Figure()
        fig_down.add_trace(go.Scatter(
            x=rotulos, y=[p["restante_ideal"] for p in serie], name="Restante ideal",
            mode="lines+markers", line=dict(color="#94A3B8", width=2.5, dash="dash"),
            hovertemplate="<b>%{x}</b><br>Deveria restar: %{y:.0f} SP<extra></extra>"
        ))
        fig_down.add_trace(go.Scatter(
            x=rotulos, y=[p["restante"] for p in serie], name="Restante real",
            mode="lines+markers", fill="tozeroy", fillcolor="rgba(248, 113, 113, 0.15)",
            line=dict(color="#F87171", width=3),
            hovertemplate="<b>%{x}</b><br>Falta entregar: %{y:.0f} SP<extra></extra>"
        ))
        fig_down.update_layout(get_plotly_layout(f"Burndown de Pontos da {r['id']}", height=360, y_title="Story Points"))
        st.plotly_chart(fig_down, use_container_width=True, config=PLOTLY_CONFIG)
        with st.expander("O que estes gráficos mostram?"):
            st.markdown(
                "O burnup acumula os pontos sprint a sprint e a linha tracejada marca o escopo "
                "planejado da release (PRP). A linha azul são os pontos aceitos; no modo \"aceitas + em "
                "Aceitação PO\" aparece também a linha pontilhada com os que aguardam o aceite. O burndown "
                "é o espelho: quanto ainda falta entregar (conforme o modo), comparado com o ritmo ideal "
                "para terminar no fim do prazo. Se o PRP mudar, as duas curvas se ajustam."
            )
    else:
        st.info("Nenhuma sprint termina dentro desta release até agora.")

    st.markdown("#### Histórico de Velocity")
    # Sprint em andamento só entra quando já tem pontos entregues no modo escolhido: antes disso
    # a barra seria uma sprint vazia, e não uma velocidade.
    def _pontos(sprint):
        return pontos_entregues(sprint["delivered_sp"], sprint.get("aguardando_pontos", 0.0), modo)

    fechadas = [s for s in velocity_sprints if s.get("status") == "CLOSED"]
    em_andamento = [s for s in velocity_sprints if s.get("status") != "CLOSED" and _pontos(s) > 0]
    barras = fechadas + (em_andamento if modo == MODO_ENTREGUES else [])
    if barras:
        rotulos_vel = [s["name"] + ("" if s in fechadas else " (em andamento)") for s in barras]
        fig_vel = go.Figure()
        # Uma linha por medida: a velocity do modo escolhido e, à parte, o que a compõe. Os aceites que o
        # PO deu depois do fim da sprint contam nela e ganham linha própria, para a demora do aceite ficar
        # visível em vez de parecer baixa entrega.
        velocity = [_pontos(s) for s in barras]
        depois = [s.get("aceitos_depois_pontos", 0.0) for s in barras]
        fig_vel.add_trace(go.Scatter(
            x=rotulos_vel, y=velocity, name=f"Velocity ({_rotulo_em_frase(modo)})",
            mode="lines+markers+text", line=dict(color="#38BDF8", width=3), marker=dict(size=9),
            text=[f"{v:.0f}" for v in velocity], textposition="top center",
            hovertemplate="<b>%{x}</b><br>Velocity: %{y} SP<extra></extra>"
        ))
        if modo == MODO_ENTREGUES:
            fig_vel.add_trace(go.Scatter(
                x=rotulos_vel, y=[s["delivered_sp"] for s in barras], name="Aceitos",
                mode="lines+markers", line=dict(color="#A78BFA", width=2), marker=dict(size=7),
                hovertemplate="<b>%{x}</b><br>Aceitos: %{y} SP<extra></extra>"
            ))
            fig_vel.add_trace(go.Scatter(
                x=rotulos_vel, y=[s.get("aguardando_pontos", 0.0) for s in barras], name="Em Aceitação PO",
                mode="lines+markers", line=dict(color="#FBBF24", width=2, dash="dot"), marker=dict(size=7),
                hovertemplate="<b>%{x}</b><br>Em Aceitação PO: %{y} SP<extra></extra>"
            ))
        if any(depois):
            fig_vel.add_trace(go.Scatter(
                x=rotulos_vel, y=depois, name="Aceitos pelo PO depois do fim da sprint",
                mode="lines+markers", line=dict(color="#34D399", width=2, dash="dot"), marker=dict(size=7),
                hovertemplate="<b>%{x}</b><br>Aceitos depois do fim da sprint: %{y} SP<extra></extra>"
            ))
        if fechadas:
            media = sum(_pontos(s) for s in fechadas) / len(fechadas)
            fig_vel.add_trace(go.Scatter(
                x=rotulos_vel, y=[media] * len(rotulos_vel), name=f"Média das sprints fechadas ({media:.1f} SP)",
                mode="lines", line=dict(color="#94A3B8", width=2, dash="dash"),
                hovertemplate="Média das sprints fechadas: %{y:.1f} SP<extra></extra>"
            ))
        layout_vel = get_plotly_layout("Velocity por Sprint (Story Points Entregues)", height=380, y_title="Story Points")
        layout_vel["legend"]["y"] = -0.25
        fig_vel.update_layout(layout_vel)
        fig_vel.update_yaxes(rangemode="tozero")
        st.plotly_chart(fig_vel, use_container_width=True, config=PLOTLY_CONFIG)
        if fechadas:
            media = sum(_pontos(s) for s in fechadas) / len(fechadas)
            st.caption(f"Média das sprints fechadas ({_rotulo_em_frase(modo)}): {media:.1f} SP por sprint.")
        _render_aceites_tardios(barras)
    else:
        st.info("Ainda não há sprints fechadas para calcular a velocity.")
    with st.expander("O que este gráfico mostra?"):
        st.markdown(
            "Quantos pontos de história cada sprint fechada entregou. A linha azul grossa é a velocity do modo "
            "escolhido. A linha verde pontilhada mostra as histórias que o PO aceitou depois do fim da sprint em que a "
            "equipe as entregou, e que contam nela, não na sprint em que o aceite saiu. No modo "
            "\"aceitas + em Aceitação PO\", a linha roxa são os pontos aceitos e a amarela pontilhada as histórias que aguardam o "
            "aceite; sprints em andamento aparecem só quando já têm pontos nesse modo. Uma sprint com poucos pontos "
            "não é necessariamente ruim: pode refletir histórias maiores do que o normal, feriados, "
            "ou trabalho técnico que não gera pontos diretamente. Se as histórias não foram "
            "estimadas, a velocity aparece zerada e deixa de refletir o trabalho feito."
        )

    st.markdown("### Tabela de Auditoria e Rastreabilidade do Agile EVM")
    st.dataframe(evm["audit_df"], use_container_width=True, hide_index=True)

    csv_data = evm["audit_df"].to_csv(index=False, sep=";", encoding="utf-8-sig")
    st.download_button(
        label="Exportar Tabela de Auditoria (CSV)",
        data=csv_data,
        file_name=f"auditoria_evm_{PROJECT_PREFIX.lower()}_{agora_brasilia().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )


def _data_br(iso: str) -> str:
    """AAAA-MM-DD para DD/MM/AAAA."""
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(iso)


def render_risks_tab(risks_raw: list, is_mock: bool, historico: dict = None):
    """Renderiza a aba de Gestão de Riscos com a escala única do plano de riscos."""
    if is_mock:
        render_mock_alert("Matriz de Riscos", "riscos_analytics.json")

    historico = historico or {"revisoes": [], "ocorrencias": []}
    ocorrencias = historico.get("ocorrencias", [])

    st.markdown("### Matriz de Exposição e Governança de Riscos")

    df_risks = process_risks_summary(risks_raw, ocorrencias)
    faixa = {grau: f"{minimo} a {maximo}" for minimo, maximo, grau in FAIXAS_RISCO}

    r1, r2, r3, r4 = st.columns(4)
    total_r = len(df_risks)
    elev_r = len(df_risks[df_risks["Grau"] == "Elevado"])
    medio_r = len(df_risks[df_risks["Grau"] == "Médio"])
    conc_r = len({o["risco"] for o in ocorrencias})

    with r1:
        render_kpi(
            "Total de Riscos", str(total_r), "Mapeados no projeto", THEME_COLORS["primary"],
            help_text="Quantidade de riscos formalmente registrados no plano de riscos. Um número "
                      "baixo não significa projeto sem risco: pode significar mapeamento incompleto."
        )
    with r2:
        render_kpi(
            "Riscos Elevados", str(elev_r), f"Severidade {faixa['Elevado']}",
            THEME_COLORS["danger"] if elev_r > 0 else THEME_COLORS["secondary"],
            help_text="Riscos de grau Elevado na escala do plano de riscos (probabilidade × impacto "
                      "de 15 a 25). Exigem ação preventiva ativa, não apenas monitoramento."
        )
    with r3:
        render_kpi(
            "Riscos Médios", str(medio_r), f"Severidade {faixa['Médio']}", THEME_COLORS["warning"],
            help_text="Riscos de grau Médio na escala do plano (6 a 12). Merecem plano de mitigação "
                      "acompanhado a cada sprint."
        )
    with r4:
        render_kpi(
            "Concretizados", str(conc_r), "Riscos que já ocorreram", THEME_COLORS["accent"],
            help_text="Riscos que deixaram de ser hipótese e aconteceram. O impacto e a resposta "
                      "aplicada estão registrados abaixo e no plano de riscos."
        )

    st.markdown("<br>", unsafe_allow_html=True)

    col_matriz, col_cat = st.columns([1.35, 1.0])

    with col_matriz:
        st.caption(f"🟢 Baixo ({faixa['Baixo']}) · 🟡 Médio ({faixa['Médio']}) · 🔴 Elevado "
                   f"({faixa['Elevado']}). Severidade = probabilidade × impacto, escala do plano de riscos")
        z_scores = [
            [1, 2, 3, 4, 5],
            [2, 4, 6, 8, 10],
            [3, 6, 9, 12, 15],
            [4, 8, 12, 16, 20],
            [5, 10, 15, 20, 25]
        ]
        fig_heat = go.Figure(data=go.Heatmap(
            z=z_scores,
            x=[f"{n} ({rotulo})" for n, rotulo in enumerate(ROTULOS_IMPACTO, start=1)],
            y=[f"{n} ({rotulo})" for n, rotulo in enumerate(ROTULOS_PROBABILIDADE, start=1)],
            # Faixas discretas, as mesmas de FAIXAS_RISCO: a cor muda só onde o grau muda
            # (5→6 e 12→15), nunca em degradê. A posição é (severidade - 1) / 24.
            colorscale=[
                [0.0, "rgba(52, 211, 153, 0.35)"], [0.19, "rgba(52, 211, 153, 0.35)"],
                [0.19, "rgba(251, 191, 36, 0.45)"], [0.52, "rgba(251, 191, 36, 0.45)"],
                [0.52, "rgba(239, 68, 68, 0.6)"], [1.0, "rgba(239, 68, 68, 0.6)"],
            ],
            zmin=1,
            zmax=25,
            showscale=False
        ))
        
        # Agrupa por célula (impacto, probabilidade): com muitos riscos mapeados é comum
        # mais de um cair na mesma combinação, e uma anotação por risco esconderia todas
        # menos a última desenhada.
        riscos_por_celula = {}
        for r in risks_raw:
            celula = (r["impacto"] - 1, r["probabilidade"] - 1)
            riscos_por_celula.setdefault(celula, []).append(r["id"])

        for (x, y), ids in riscos_por_celula.items():
            # Empilha verticalmente (<br>) em vez de lado a lado quando há 3+ na mesma
            # célula: a caixa cresce para cima/baixo em vez de invadir a célula vizinha.
            separador = ", " if len(ids) <= 2 else "<br>"
            fig_heat.add_annotation(
                x=x,
                y=y,
                text=f"<b>{separador.join(ids)}</b>",
                showarrow=False,
                font=dict(color="#FFFFFF", size=11 if len(ids) <= 2 else 9),
                bgcolor="rgba(15, 23, 42, 0.9)",
                bordercolor="#38BDF8",
                borderwidth=1.5,
                borderpad=4
            )

        layout_heat = get_plotly_layout("Matriz de Probabilidade × Impacto (5×5)", height=400)
        layout_heat["xaxis"]["title"] = dict(text="Impacto no Projeto", font=dict(color="#94A3B8"))
        layout_heat["yaxis"]["title"] = dict(text="Probabilidade de Ocorrência", font=dict(color="#94A3B8"))
        fig_heat.update_layout(layout_heat)
        st.plotly_chart(fig_heat, use_container_width=True, config=PLOTLY_CONFIG)

    with col_cat:
        cat_counts = df_risks["Categoria"].value_counts()
        fig_cat = go.Figure(data=[go.Pie(
            labels=cat_counts.index,
            values=cat_counts.values,
            hole=0.45,
            marker=dict(colors=["#38BDF8", "#34D399", "#A78BFA", "#FBBF24", "#F87171"])
        )])
        fig_cat.update_layout(get_plotly_layout("Distribuição de Riscos por Categoria", height=400))
        st.plotly_chart(fig_cat, use_container_width=True, config=PLOTLY_CONFIG)

    with st.expander("O que estes gráficos mostram?"):
        st.markdown(
            "**Matriz de Probabilidade × Impacto:** cruza a chance de o risco acontecer (linhas) com "
            "a gravidade se ele acontecer (colunas). Quanto mais próximo do canto superior direito, "
            "maior a severidade combinada. A cor de fundo de cada célula é fixa: mostra a faixa de "
            "severidade daquela combinação. Os IDs escritos dentro são os riscos que caem ali, não "
            "uma contagem.\n\n"
            "**Distribuição por Categoria:** mostra se a carteira de riscos está concentrada numa "
            "única frente (ex: só Técnico) ou espalhada entre Produto, Equipe, Infraestrutura etc. "
            "Útil para saber se o time de gestão de risco precisa de outros olhares além do técnico."
        )

    st.markdown("#### Detalhamento dos Riscos e Planos de Ação")
    st.dataframe(df_risks, use_container_width=True, hide_index=True)

    st.markdown("#### Riscos concretizados")
    if not ocorrencias:
        st.caption("Nenhum risco concretizado registrado em `riscos_historico.json`.")
    for o in ocorrencias:
        with st.container(border=True):
            st.markdown(f"**{o['risco']}** · ocorreu em {_data_br(o['data'])} ({o.get('sprint', '—')}, {o.get('release', '—')})")
            st.markdown(f"{o.get('descricao', '')}\n\n**Impacto:** {o.get('impacto', '—')}\n\n"
                        f"**Resposta aplicada:** {o.get('resposta', '—')}")

    st.markdown("#### Histórico de revisões por sprint")
    revisoes = revisoes_realizadas(historico.get("revisoes", []))
    if not revisoes:
        st.caption("Nenhuma revisão de riscos registrada ainda.")
        return
    st.caption("Só entram sprints que já aconteceram: cada coluna é a revisão feita na sprint review. "
               "Formato: probabilidade × impacto = severidade (grau).")
    st.dataframe(tabela_historico_riscos(revisoes), use_container_width=True, hide_index=True)


def _render_caracteristicas(caracteristicas_por_repo: dict, repo_key: str):
    """
    Qualidade por característica (ISO/IEC 25010) na release escolhida: segurança, confiabilidade,
    manutenibilidade e testabilidade, com a faixa e o sentido da mudança em relação à release
    anterior. Devolve a release escolhida, ou None se o repositório não tem histórico.
    """
    st.markdown("#### Qualidade por característica (ISO/IEC 25010)")
    st.caption(
        "Cada característica tem a faixa do Plano de Qualidade (Adequado, Atenção ou Crítico) e diz se "
        "melhorou ou piorou em relação à release anterior. Característica sem dado aparece como n/m "
        "(não medida), nunca como zero."
    )
    releases = caracteristicas_por_repo.get(repo_key) or []
    if not releases:
        st.info(
            "O histórico do SonarCloud deste repositório ainda não foi coletado em "
            "`analytics-raw-data/`. As características aparecem quando houver coleta."
        )
        return None

    nomes = [r["nome"] for r in releases]
    escolhida = st.radio(
        "Release:", options=nomes, index=len(nomes) - 1, horizontal=True, key="quality_release_selector",
        help="Cada release mostra o último dado do SonarCloud até o fim dela. A release em andamento "
             "mostra o dado mais recente."
    )
    release = releases[nomes.index(escolhida)]
    if release["em_andamento"]:
        st.caption(f"{release['nome']} está em andamento: vale o dado mais recente do SonarCloud.")

    for coluna, item in zip(st.columns(4), release["caracteristicas"]):
        cartao = cartao_caracteristica(item)
        with coluna:
            render_kpi(cartao["rotulo"], cartao["valor"], cartao["subtexto"], cartao["cor"],
                       help_text=item["observacao"])

    st.markdown("##### Evolução por release")
    st.dataframe(pd.DataFrame(tabela_caracteristicas(releases)), use_container_width=True, hide_index=True)
    with st.expander("Como ler e o que ainda não é medido"):
        st.markdown(
            "- **Segurança, confiabilidade e manutenibilidade** usam a nota do SonarCloud: **A** é "
            "Adequado, **B** é Atenção e **C** a **E** é Crítico. A meta do plano é a nota A.\n"
            "- **Testabilidade** usa a cobertura: **90% ou mais** é Adequado, de **80% a 89,9%** é "
            "Atenção e **abaixo de 80%** é Crítico.\n"
            + "\n".join(f"- **{item['nome']}:** {item['observacao']}" for item in release["caracteristicas"])
        )
    return release


def render_quality_tab(sonar_data: dict, is_mock: bool, caracteristicas_data: dict = None):
    """Renderiza a aba de Qualidade de Produto (SonarCloud), uma seção por repositório."""
    if is_mock:
        render_mock_alert("Qualidade de Produto", "Sonar_API-Measures-*.json")

    st.markdown("### Qualidade de Produto (SonarCloud)")

    repos_disponiveis = [key for key in REPOS_CONFIG if key in sonar_data]
    if not repos_disponiveis:
        st.info("Nenhuma métrica de qualidade disponível para os repositórios de código (APP/IA).")
        return

    repo_key = st.radio(
        "Repositório:",
        options=repos_disponiveis,
        format_func=lambda k: REPOS_CONFIG[k]["name"],
        horizontal=True,
        key="quality_repo_selector"
    )
    metrics = sonar_data[repo_key]

    release_escolhida = _render_caracteristicas(caracteristicas_data or {}, repo_key)

    st.markdown("#### Detalhe das medidas do SonarCloud")
    st.caption(
        "As medidas abaixo são o detalhe por trás das características. Ficam recolhidas para a "
        "qualidade ser lida por característica, e não por cobertura, duplicação ou linhas de código."
    )
    if not st.toggle("Mostrar o detalhe das medidas", key="quality_detalhe_toggle"):
        return

    if release_escolhida is not None:
        st.markdown(f"##### Medidas na {release_escolhida['nome']}")
        linhas_detalhe = tabela_detalhe(release_escolhida)
        if linhas_detalhe:
            st.dataframe(pd.DataFrame(linhas_detalhe), use_container_width=True, hide_index=True)
        else:
            st.info("Nenhuma medida do SonarCloud até o fim desta release.")
    st.markdown("##### Última coleta")

    q1, q2, q3, q4 = st.columns(4)
    with q1:
        render_kpi(
            "Linhas de Código", f"{metrics['ncloc']:,}", "ncloc", THEME_COLORS["primary"],
            help_text="Linhas de código executável analisadas pelo SonarCloud (não conta comentários "
                      "nem linhas em branco). É uma medida de tamanho do projeto, não de qualidade."
        )
    with q2:
        cobertura = metrics.get("coverage")
        cobertura_txt = f"{cobertura:.1f}%" if cobertura is not None else "N/A"
        cobertura_sub = "Cobertura de testes" if cobertura is not None else "Sem testes apurados ainda"
        render_kpi(
            "Cobertura", cobertura_txt, cobertura_sub, THEME_COLORS["secondary"],
            help_text="Percentual do código exercitado por testes automatizados. Mede a superfície "
                      "testada, não garante ausência de bugs: código coberto também pode ter "
                      "asserções fracas ou testes que não checam o comportamento certo."
        )
    with q3:
        gate = metrics.get("quality_gate") or "N/A"
        gate_color = THEME_COLORS["secondary"] if gate == "OK" else (THEME_COLORS["danger"] if gate == "ERROR" else THEME_COLORS["accent"])
        render_kpi(
            "Quality Gate", gate, "Estado do portão de qualidade", gate_color,
            help_text="Selo geral do SonarCloud que resume se o código atende aos critérios mínimos "
                      "configurados (bugs, cobertura, duplicidade etc.) num único veredito. É um "
                      "agregado, não substitui olhar as métricas individuais abaixo."
        )
    with q4:
        render_kpi(
            "Débito Técnico", f"{metrics['technical_debt_min']} min", "Tempo estimado de correção", THEME_COLORS["warning"],
            help_text="Tempo estimado pelo próprio SonarCloud para corrigir todos os problemas de "
                      "manutenibilidade apontados na análise. É uma estimativa da ferramenta, não uma "
                      "medição direta do esforço real da equipe."
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("#### Achados Estáticos")
    fig_issues = go.Figure(go.Bar(
        x=["Bugs", "Vulnerabilidades", "Code Smells", "Security Hotspots"],
        y=[metrics["bugs"], metrics["vulnerabilities"], metrics["code_smells"], metrics["security_hotspots"]],
        marker=dict(color=["#F87171", "#FB923C", "#FBBF24", "#A78BFA"]),
        text=[metrics["bugs"], metrics["vulnerabilities"], metrics["code_smells"], metrics["security_hotspots"]],
        textposition="auto",
        hovertemplate="<b>%{x}</b><br>Ocorrências: %{y}<extra></extra>"
    ))
    fig_issues.update_layout(get_plotly_layout(f"Achados Estáticos — {REPOS_CONFIG[repo_key]['name']}", height=360, y_title="Ocorrências"))
    st.plotly_chart(fig_issues, use_container_width=True, config=PLOTLY_CONFIG)
    with st.expander("O que cada tipo de achado significa?"):
        st.markdown(
            "- **Bugs**: trechos que o SonarCloud considera erros prováveis em tempo de execução.\n"
            "- **Vulnerabilidades**: brechas de segurança já confirmadas pela análise estática.\n"
            "- **Code Smells**: más práticas que não quebram o sistema, mas dificultam manutenção "
            "futura (ex: função grande demais, duplicação de lógica).\n"
            "- **Security Hotspots**: trechos sensíveis que merecem revisão manual; nem todo hotspot "
            "é uma vulnerabilidade real, é um convite para o time olhar com atenção."
        )

    st.markdown("#### Notas de Avaliação")
    st.caption(
        "Escala do SonarCloud: **A** é a melhor nota (menor risco) e **E** a pior. Cada nota reflete "
        "o pior problema não corrigido daquela categoria, não uma média."
    )
    n1, n2, n3 = st.columns(3)
    with n1:
        render_kpi(
            "Manutenibilidade", rating_to_letter(metrics.get("maintainability_rating")), "Sqale Rating", THEME_COLORS["primary"],
            help_text="Avalia o esforço para evoluir o código no futuro, com base nos Code Smells "
                      "encontrados e no débito técnico estimado para corrigi-los."
        )
    with n2:
        render_kpi(
            "Confiabilidade", rating_to_letter(metrics.get("reliability_rating")), "Reliability Rating", THEME_COLORS["primary"],
            help_text="Avalia a chance de o código apresentar bugs em produção, com base na "
                      "gravidade dos Bugs encontrados pela análise estática."
        )
    with n3:
        render_kpi(
            "Segurança", rating_to_letter(metrics.get("security_rating")), "Security Rating", THEME_COLORS["primary"],
            help_text="Avalia a exposição a vulnerabilidades de segurança, com base na gravidade das "
                      "Vulnerabilidades encontradas pela análise estática."
        )

    # Restrito a ncloc/coverage: as demais métricas do histórico (ratings, contagens
    # de achados) misturam unidades diferentes e, com 1 ponto só por dia de coleta,
    # não formam uma série legível junto com essas duas.
    series_historico = {"ncloc": [], "coverage": []}
    for serie in metrics.get("history", []):
        if serie.get("metric") not in series_historico:
            continue
        pontos = [item for item in serie.get("history", []) if "value" in item]
        series_historico[serie["metric"]] = pontos

    if any(series_historico.values()):
        st.markdown("#### Evolução Histórica (Linhas de Código e Cobertura)")
        fig_hist = go.Figure()
        for nome_metrica, pontos in series_historico.items():
            if not pontos:
                continue
            fig_hist.add_trace(go.Scatter(
                x=[p["date"] for p in pontos],
                y=[float(p["value"]) for p in pontos],
                name=nome_metrica,
                mode="lines+markers"
            ))
        fig_hist.update_layout(get_plotly_layout("Métricas ao Longo do Tempo", height=360, y_title="Valor"))
        st.plotly_chart(fig_hist, use_container_width=True, config=PLOTLY_CONFIG)
        st.caption(
            "Cada ponto é uma coleta da esteira de CI/CD, não uma sprint. Com poucos pontos "
            "acumulados, a tendência ainda não é estatisticamente significativa."
        )

    st.markdown("#### Detalhamento Completo")
    tabela = pd.DataFrame([{
        "Repositório": REPOS_CONFIG[repo_key]["name"],
        "Linhas de Código": metrics["ncloc"],
        "Testes": metrics["tests"],
        "Cobertura (%)": metrics.get("coverage") if metrics.get("coverage") is not None else "N/A",
        "Duplicidade (%)": metrics["duplicated_lines_density"],
        "Bugs": metrics["bugs"],
        "Vulnerabilidades": metrics["vulnerabilities"],
        "Code Smells": metrics["code_smells"],
        "Security Hotspots": metrics["security_hotspots"],
        "Débito Técnico (min)": metrics["technical_debt_min"],
        "Coletado em": formatar_data_brasilia(metrics.get("collected_at"))
    }])
    st.dataframe(tabela, use_container_width=True, hide_index=True)


def render_process_tab():
    """Renderiza a aba de Processo e CI/CD."""
    runs_data, is_runs_mock = get_github_runs_data()
    
    if is_runs_mock:
        render_mock_alert("Fluxo de CI/CD", "GitHub_API-Runs-*.json")

    st.markdown("### Métricas de Processo e Integração Contínua (CI/CD)")
    
    p1, p2, p3 = st.columns(3)
    with p1:
        render_kpi(
            "Taxa de Sucesso CI/CD", f"{runs_data['success_rate']}%", "Builds sem erro", THEME_COLORS["secondary"],
            help_text="Percentual de execuções da esteira (GitHub Actions) que terminaram sem erro. "
                      "Mede a estabilidade do processo de integração, não a qualidade do código "
                      "entregue. Uma esteira estável pode conviver com código de baixa qualidade."
        )
    with p2:
        render_kpi(
            "Tempo Mediano de Execução", f"{runs_data['median_duration_min']} min", "Mediana da duração das execuções", THEME_COLORS["primary"],
            help_text="Valor central da duração das execuções da esteira, do início ao fim. Usa a "
                      "mediana porque poucas execuções atípicas (como um deploy que ficou horas "
                      "aguardando) distorceriam a média. Quanto menor, mais rápido o time descobre "
                      "se uma mudança quebrou algo."
        )
    with p3:
        render_kpi(
            "Total de Builds Monitoradas", str(runs_data['total_runs']), "Execuções rastreadas", THEME_COLORS["accent"],
            help_text="Quantidade de execuções já registradas nas fontes de dados coletadas. Cresce "
                      "com o tempo; serve mais como contexto de volume do que como indicador isolado "
                      "de desempenho."
        )

    st.markdown("<br>", unsafe_allow_html=True)
    
    col_ci_line, col_ci_donut = st.columns([1.35, 1.0])
    with col_ci_line:
        fig_ci = go.Figure()
        fig_ci.add_trace(go.Scatter(
            x=[f"Run {i+1}" for i in range(len(runs_data["recent_feedback_series"]))],
            y=runs_data["recent_feedback_series"],
            mode="lines+markers",
            line=dict(color="#38BDF8", width=2.5),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.12)",
            hovertemplate="<b>%{x}</b><br>Duração: %{y:.1f} min<extra></extra>"
        ))
        fig_ci.update_layout(get_plotly_layout("Tempo de Resposta dos Últimos Pipelines", height=360, y_title="Minutos"))
        st.plotly_chart(fig_ci, use_container_width=True, config=PLOTLY_CONFIG)

    with col_ci_donut:
        fig_donut = go.Figure(data=[go.Pie(
            labels=["Sucesso", "Falha"],
            values=[runs_data["success_rate"], 100 - runs_data["success_rate"]],
            hole=0.55,
            marker=dict(colors=["#34D399", "#F87171"])
        )])
        fig_donut.update_layout(get_plotly_layout("Estabilidade da Esteira de Integração", height=360))
        st.plotly_chart(fig_donut, use_container_width=True, config=PLOTLY_CONFIG)

    with st.expander("O que estes gráficos mostram?"):
        st.markdown(
            "**Tempo de Resposta:** duração das últimas execuções, ordenadas por data de início. Picos "
            "pontuais costumam ser normais (dependências reinstaladas, cache frio); uma tendência de "
            "alta sustentada ao longo de várias execuções é o sinal que vale investigar. O indicador "
            "acima usa a mediana de todas as execuções, que não é afetada por execuções atípicas.\n\n"
            "**Estabilidade:** proporção de execuções com sucesso versus falha em todo o histórico "
            "coletado até agora. Não reflete só as execuções recentes do gráfico ao lado."
        )


def _linha_de_faixas(fig):
    """
    Marca no gráfico os limites das faixas Adequado e Atenção do Plano de Qualidade.

    O rótulo vai para a legenda: escrito sobre a linha ele cobriria as barras e os pontos.
    """
    for limite, cor, nome in ((FAIXA_ADEQUADA, THEME_COLORS["secondary"], "Adequado a partir de"),
                              (FAIXA_ATENCAO, THEME_COLORS["warning"], "Atenção a partir de")):
        fig.add_hline(y=limite, line_dash="dot", line_color=cor)
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name=f"{nome} {limite:.2f}",
                                 line=dict(color=cor, dash="dot")))


def _config_colunas(tabela: pd.DataFrame, largura_primeira: int, largura_demais: int) -> dict:
    """Larguras em pixels: sem isso a coluna de texto longo empurra as demais para fora da tabela."""
    return {
        coluna: st.column_config.TextColumn(coluna, width=largura_primeira if i == 0 else largura_demais)
        for i, coluna in enumerate(tabela.columns)
    }


def _render_qrapids_produto(produto: dict):
    """Q-Rapids do produto: índices por marco de release, evolução por versão e causa por arquivo."""
    repos = [r for r in ("APP", "IA") if produto[r]["avaliacoes"]]
    if not repos:
        st.info("Nenhuma versão do produto foi coletada ainda em `analytics-raw-data/`.")
        return

    repo = st.radio(
        "Repositório:",
        options=repos,
        format_func=lambda k: REPOS_CONFIG[k]["name"],
        horizontal=True,
        key="qrapids_repo_selector"
    )
    item = produto[repo]
    marcos = {nome: v for nome, v in item["marcos"].items() if v}
    if not marcos:
        st.info(
            f"A qualidade interna de **{REPOS_CONFIG[repo]['name']}** ainda não está medida: nenhuma versão "
            "tem arquivos de código com resultado do SonarCloud. Pelo Plano de Qualidade, o valor fica "
            "como não medido, e não como zero."
        )
        return

    sem_medida = marcos_sem_medida(item["marcos"], datetime.now(BRASILIA))
    if sem_medida:
        st.warning(
            f"Sem versão nova medida para: **{', '.join(sem_medida)}**. Nesses marcos o valor fica como não "
            "medido, e não como zero, e os índices abaixo são os dos marcos que tiveram versão."
        )

    ultimo_nome, ultimo = list(marcos.items())[-1]
    faixas_txt = (f"Adequado a partir de {FAIXA_ADEQUADA:.2f}, Atenção de {FAIXA_ATENCAO:.2f} a "
                  f"{FAIXA_ADEQUADA - 0.01:.2f} e Crítico abaixo de {FAIXA_ATENCAO:.2f}.")
    ajuda = {
        "Q": "Índice de qualidade do produto: média de Manutenibilidade (M) e Confiabilidade (C), de 0 a 1. ",
        "M": "Manutenibilidade: média da qualidade do código (QC), do código sem problema grave (CB) e da "
             "testabilidade (T). Indica o quanto o código é fácil de manter. ",
        "C": "Confiabilidade: média do sucesso dos testes (ST) e dos defeitos prováveis (DP). Indica o "
             "quanto se pode confiar que o código funciona. ",
    }
    colunas = st.columns(3)
    for coluna, chave, nome in zip(colunas, ("Q", "M", "C"), ("Índice de Qualidade", "Manutenibilidade", "Confiabilidade")):
        agregado = ultimo["agregacao"][chave]
        with coluna:
            render_kpi(
                f"{chave} {nome}",
                formatar_indice(agregado["valor"], agregado["parcial"]),
                f"{faixa(agregado['valor'])} em {rotulo_do_marco(ultimo_nome, ultimo)}",
                cor_da_faixa(agregado["valor"]),
                help_text=ajuda[chave] + faixas_txt,
            )
    st.markdown("<br>", unsafe_allow_html=True)

    if item["quedas"]:
        linhas = "\n".join(
            f"- **{q['indicador']}** caiu de {q['antes']:.2f} ({q['de']}) para {q['depois']:.2f} ({q['para']})."
            for q in item["quedas"]
        )
        st.warning(
            f"Queda de {QUEDA_RELEVANTE:.2f} ou mais entre duas versões medidas seguidas. O plano pede "
            f"a análise da causa e o registro da decisão:\n\n{linhas}"
        )
    else:
        st.caption(
            f"Nenhum fator, característica ou índice caiu {QUEDA_RELEVANTE:.2f} ou mais entre duas "
            "versões medidas seguidas, o que dispensa a análise de queda do plano."
        )

    st.markdown("#### Índices por Release")
    nomes = [rotulo_do_marco(n, v) for n, v in marcos.items()]
    fig_marcos = go.Figure()
    for chave, cor in (("Q", THEME_COLORS["primary"]), ("M", THEME_COLORS["accent"]), ("C", THEME_COLORS["secondary"])):
        fig_marcos.add_trace(go.Bar(
            x=nomes, y=[v["agregacao"][chave]["valor"] for v in marcos.values()], name=chave,
            marker_color=cor, text=[formatar_indice(v["agregacao"][chave]["valor"]) for v in marcos.values()],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>" + chave + ": %{y:.2f}<extra></extra>"
        ))
    _linha_de_faixas(fig_marcos)
    layout = _layout_barras("Qualidade do produto por marco de release", "Índice de 0 a 1", 400)
    layout["yaxis"]["range"] = [0, 1.1]
    fig_marcos.update_layout(layout)
    st.plotly_chart(fig_marcos, use_container_width=True, config=PLOTLY_CONFIG)
    st.caption(
        "Cada release é representada pela última versão medida até a data dela. Os asteriscos nas "
        "tabelas marcam valores parciais: faltava uma métrica abaixo deles e o peso foi dividido entre as demais."
    )

    tabela = tabela_qrapids(marcos)
    st.dataframe(tabela, use_container_width=True, hide_index=True,
                 column_config=_config_colunas(tabela, 360, 115), height=(len(tabela) + 1) * 35 + 3)
    st.caption("n/m: métrica não medida na versão. * valor parcial.")

    st.markdown("#### Evolução do Índice Q por Versão")
    serie = serie_do_indice(item["avaliacoes"])
    fig_serie = go.Figure(go.Scatter(
        x=serie["versao"], y=serie["valor"], mode="lines+markers", connectgaps=False,
        line=dict(color=THEME_COLORS["primary"], width=3),
        marker=dict(size=9, symbol=["circle-open" if p else "circle" for p in serie["parcial"]]),
        hovertemplate="<b>%{x}</b><br>Q: %{y:.2f}<extra></extra>"
    ))
    _linha_de_faixas(fig_serie)
    layout = get_plotly_layout("Índice Q de cada versão", height=360, y_title="Índice Q")
    layout["yaxis"]["range"] = [0, 1.05]
    fig_serie.update_layout(layout)
    st.plotly_chart(fig_serie, use_container_width=True, config=PLOTLY_CONFIG)
    st.caption(
        "Círculos vazados são versões com valor parcial. Uma versão sem ponto não teve dado no .json "
        "da release, e a linha é interrompida em vez de cair a zero."
    )

    st.markdown("#### De Onde Vem Cada Nota")
    c1, c2 = st.columns(2)
    with c1:
        marco_escolhido = st.selectbox("Release:", options=list(marcos), key="qrapids_marco_selector")
    with c2:
        metrica = st.selectbox(
            "Métrica:", options=list(METRICAS), format_func=lambda k: f"{k} {METRICAS[k]}",
            key="qrapids_metrica_selector"
        )
    detalhe = arquivos_fora_do_limiar(marcos[marco_escolhido], metrica)
    if detalhe["valor"] is None:
        st.info(detalhe["motivo"] or "Métrica não medida nesta versão.")
    else:
        st.markdown(
            f"**{detalhe['conformes']} de {detalhe['total']}** itens estão dentro do limiar, "
            f"o que dá {formatar_indice(detalhe['valor'])}."
        )
        if detalhe["arquivos"]:
            st.dataframe(pd.DataFrame({"Fora do limiar": detalhe["arquivos"]}), use_container_width=True, hide_index=True)
        else:
            st.success("Nenhum arquivo fora do limiar nesta métrica.")

    with st.expander("Como ler o Q-Rapids"):
        st.markdown(
            "O Q-Rapids transforma medidas do SonarCloud em índices de 0 a 1, e cada nível é a média "
            "ponderada do nível abaixo: **métricas (m1 a m8)**, **fatores (QC, CB, T, ST, DP)**, "
            "**características (M e C)** e o **índice Q**. As métricas m1 a m3 e m5 a m8 são densidades: "
            "a parte dos arquivos que respeita o limiar do plano. A m4 é a taxa de testes que passam.\n\n"
            f"- {faixas_txt}\n"
            "- Como as métricas são densidades, o mesmo problema pesa menos em um código maior. Se uma "
            "nota sobe porque o código cresceu, e não porque o problema foi resolvido, a lista de "
            "arquivos acima mostra a diferença.\n"
            "- Métrica sem dado é **não medida (n/m)**, nunca zero. O peso dela é dividido entre as demais "
            "e o resultado é marcado como parcial. Uma comparação com valor parcial não gera alerta de queda.\n"
            "- A data de criação de um problema no SonarCloud é a do commit da linha, e não a da análise. "
            "Em versões antigas, m7 e m8 podem apontar um problema alguns dias antes de ele ter sido encontrado."
        )


def _legenda_do_modo(modo: str, em_aceitacao: float):
    """Nas abas de processo, lembra a regra dos pontos entregues e quanto dela vem de Aceitação PO."""
    texto = f"Pontos entregues: {_rotulo_em_frase(modo)} (opção da barra lateral)."
    if modo == MODO_ENTREGUES and em_aceitacao > 0:
        texto += f" Inclui {em_aceitacao:.0f} SP de histórias em Aceitação PO, com o aceite pendente."
    elif modo == MODO_ACEITAS and em_aceitacao > 0:
        texto += f" {em_aceitacao:.0f} SP em Aceitação PO ficam de fora."
    st.caption(texto)


def _render_variacao_do_prp(linhas: list):
    """PRP, RPC e APC de cada sprint: a variação do backlog comprometido, como no Agile EVM."""
    if not linhas:
        return
    st.markdown("#### Variação do PRP por Sprint")
    tabela = pd.DataFrame([{
        "Sprint": l["sprint"] + (" (em andamento)" if l["em_andamento"] else ""),
        "Release": l["release"] or "—",
        "PRP no início (SP)": f"{l['prp_inicio']:.0f}",
        "Adicionados (SP)": f"{l['adicionados']:.0f}",
        "PRP no fim (SP)": f"{l['prp_fim']:.0f}",
        "RPC (SP)": f"{l['rpc']:.0f}",
        "Em Aceitação PO (SP)": f"{l['em_aceitacao']:.0f}",
        "APC da sprint": formatar_indice(l["apc"]),
    } for l in linhas])
    st.dataframe(tabela, use_container_width=True, hide_index=True)
    st.caption(
        "Nesta tabela, o PRP é o de cada sprint, o total de pontos dela no ZenHub. O PRP da release, usado no "
        "P2 e na aba de EVM, conta uma vez só a história que passa por mais de uma sprint, por isso não é a "
        "soma desta coluna. RPC: pontos entregues, pela regra da barra lateral. APC da sprint = RPC ÷ PRP do "
        "fim. O PRP do início é o do fim menos os pontos que entraram com a sprint em andamento, e o P3 é a "
        "razão entre os dois."
    )


def _render_qrapids_processo(processo_dados: dict, modo: str = MODO_PADRAO, prp: list = None):
    """Indicadores de processo P1 a P3 e o índice P por release."""
    if not processo_dados:
        st.info("Nenhuma sprint com pontos planejados nem execução de CI foi coletada ainda.")
        return

    ids = list(processo_dados)
    release = st.radio(
        "Release:", options=ids, index=len(ids) - 1, horizontal=True, key="processo_release_selector"
    )
    item = processo_dados[release]
    valores = item["indicadores"]

    ajuda = {
        "P1": "Execuções do CI que terminaram com sucesso sobre as concluídas com sucesso ou falha, no APP e na IA. "
              "Execuções puladas ou canceladas não entram. Mede se o código se mantém estável a cada mudança.",
        "P2": "É o APC do Agile EVM: RPC ÷ PRP da release, os pontos de história aceitos pelo PO sobre os "
              "pontos planejados, com cada história contada uma vez, como na aba de EVM. Uma história só "
              "conta depois do aceite.",
        "P3": "Estabilidade do PRP: PRP do início ÷ PRP do fim da sprint, ou seja, a parte do escopo final "
              "que já estava planejada quando a sprint começou. Abaixo de 1,00, o PRP cresceu com a sprint "
              "em andamento. A variação de cada sprint está na tabela abaixo.",
    }
    colunas = st.columns(4)
    for coluna, (chave, nome) in zip(colunas[:3], INDICADORES.items()):
        with coluna:
            render_kpi(f"{chave} {nome}", formatar_indice(valores[chave]), "Índice de 0 a 1",
                       cor_da_faixa(valores[chave]), help_text=ajuda[chave])
    with colunas[3]:
        render_kpi("P Índice de Processo", formatar_indice(item["P"], item["parcial"]), "Média de P1, P2 e P3",
                   cor_da_faixa(item["P"]),
                   help_text="Média simples de P1, P2 e P3, com as mesmas faixas do Q-Rapids: "
                             f"Adequado a partir de {FAIXA_ADEQUADA:.2f} e Crítico abaixo de {FAIXA_ATENCAO:.2f}.")
    st.markdown("<br>", unsafe_allow_html=True)

    _legenda_do_modo(modo, item.get("pontos_em_aceitacao", 0.0))
    if item["em_andamento"]:
        st.caption("Release em andamento: P2, P3 e a velocidade mudam até o fim das sprints.")
    ci = item["execucoes"]
    if ci:
        st.caption(f"CI: {ci['success']} de {ci['success'] + ci['failure']} execuções concluídas terminaram com sucesso (APP e IA).")
    if valores["P2"] == 0:
        if modo == MODO_ENTREGUES:
            st.info(
                "Nenhum ponto de história foi entregue nem está em Aceitação PO nas sprints desta release, "
                "então P2 e a velocidade ficam em zero."
            )
        else:
            st.info(
                "Nenhum ponto de história foi aceito pelo PO nas sprints desta release. Sem o aceite a "
                "história não conta como aceita, então P2 e a velocidade ficam em zero. É o mesmo efeito "
                "do aviso da aba de EVM: indica espera de aceite, e não necessariamente atraso do time."
            )
    if valores["P3"] is not None and valores["P3"] < 1:
        st.info(
            f"Entraram pontos nas sprints depois do início: só {valores['P3'] * 100:.0f}% do escopo "
            "final já estava planejado quando elas começaram."
        )

    st.markdown("#### Processo por Release")
    fig = go.Figure()
    cores = {"P1": THEME_COLORS["primary"], "P2": THEME_COLORS["accent"], "P3": THEME_COLORS["warning"]}
    rotulos = [r + (" (em andamento)" if processo_dados[r]["em_andamento"] else "") for r in ids]
    for chave, nome in INDICADORES.items():
        fig.add_trace(go.Bar(
            x=rotulos, y=[processo_dados[r]["indicadores"][chave] for r in ids], name=f"{chave} {nome}",
            marker_color=cores[chave],
            text=[formatar_indice(processo_dados[r]["indicadores"][chave]) for r in ids], textposition="outside",
            hovertemplate="<b>%{x}</b><br>" + chave + ": %{y:.2f}<extra></extra>"
        ))
    fig.add_trace(go.Scatter(
        x=rotulos, y=[processo_dados[r]["P"] for r in ids], name="P Índice de processo", mode="lines+markers",
        line=dict(color="#F8FAFC", width=2), hovertemplate="<b>%{x}</b><br>P: %{y:.2f}<extra></extra>"
    ))
    _linha_de_faixas(fig)
    layout = _layout_barras("Indicadores de processo por release", "Índice de 0 a 1", 420)
    layout["yaxis"]["range"] = [0, 1.15]
    fig.update_layout(layout)
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    tabela = tabela_processo(processo_dados)
    st.dataframe(tabela, use_container_width=True, hide_index=True)
    st.caption(
        "P1 Estabilidade do CI, P2 APC (RPC ÷ PRP, do Agile EVM), P3 Estabilidade do PRP e P Índice de "
        "processo (média dos três). n/m: não medido. * valor parcial."
    )

    with st.expander("Como ler os indicadores de processo"):
        st.markdown(
            "O Plano de Qualidade define o modelo do produto, mas não o do processo. Estes três indicadores "
            "usam dados que a coleta diária já grava e seguem o mesmo princípio: valor de 0 a 1, sem dado é "
            "n/m, e as faixas são as do Q-Rapids. São uma **proposta do time** que ainda precisa ser "
            "validada com o professor.\n\n"
            "- **P1 Estabilidade do CI:** execuções com sucesso sobre execuções concluídas.\n"
            "- **P2 APC (escopo concluído):** é o APC do Agile EVM (Sulaiman, Barton e Blackburn, 2006), "
            "RPC ÷ PRP da release, o mesmo valor da aba de EVM.\n"
            "- **P3 Estabilidade do PRP:** PRP do início ÷ PRP do fim da sprint, em média por sprint. "
            "Mostra a variação do backlog comprometido.\n"
            "- **P Índice de processo:** média simples de P1, P2 e P3.\n\n"
            "O P2 é calculado por release, como na aba de EVM: a história que passa de uma sprint para a "
            "outra entra uma vez só no PRP. O P3 é a média por sprint, porque a variação do PRP acontece "
            "dentro de cada sprint. Cada sprint entra na release em que termina, e sprints sem pontos "
            "planejados, como as de preparação, ficam de fora."
        )

    _render_variacao_do_prp(prp or [])


def _render_qrapids_comparativo(comparativo: dict, modo: str = MODO_PADRAO):
    """Comparação entre releases de velocidade, cobertura e defeitos, como pede o DA-R2."""
    if not comparativo:
        st.info("Ainda não há dados de nenhuma release para comparar.")
        return

    ids = list(comparativo)
    _legenda_do_modo(modo, sum(item.get("pontos_em_aceitacao", 0.0) for item in comparativo.values()))
    st.dataframe(tabela_comparativo(comparativo), use_container_width=True, hide_index=True)
    st.caption(
        "Velocidade e Planejados em pontos de história por sprint. Defeito provável é a quantidade de arquivos "
        "com problema de confiabilidade no SonarCloud. A cobertura e o defeito provável vêm da última versão do "
        "APP medida até o fim de cada release. Os bugs abertos contam só as issues com o rótulo `bug`; defeitos "
        "corrigidos direto em PR, sem issue, não aparecem."
    )

    velocidades = [comparativo[r]["velocidade"] or 0 for r in ids]
    if all(v == 0 for v in velocidades):
        st.info(
            "A velocidade é zero porque nenhuma história foi "
            + ("entregue nem está em Aceitação PO." if modo == MODO_ENTREGUES else "aceita pelo PO.")
            + " Os pontos planejados por sprint mostram o tamanho do que ainda não foi concluído."
        )

    col_a, col_b = st.columns(2)
    with col_a:
        fig_vel = go.Figure()
        fig_vel.add_trace(go.Bar(
            x=ids, y=velocidades,
            name="Velocidade (entregues)" if modo == MODO_ENTREGUES else "Velocidade (aceitos)",
            marker_color=THEME_COLORS["secondary"],
            text=[f"{v:.1f}" for v in velocidades], textposition="outside",
            hovertemplate="<b>%{x}</b><br>Aceitos por sprint: %{y:.1f}<extra></extra>"
        ))
        planejados = [comparativo[r]["planejados_por_sprint"] or 0 for r in ids]
        fig_vel.add_trace(go.Bar(
            x=ids, y=planejados, name="Planejados", marker_color=THEME_COLORS["primary"],
            text=[f"{v:.1f}" for v in planejados], textposition="outside",
            hovertemplate="<b>%{x}</b><br>Planejados por sprint: %{y:.1f}<extra></extra>"
        ))
        fig_vel.update_layout(_layout_barras("Velocidade e pontos planejados", "Pontos por sprint", 380))
        st.plotly_chart(fig_vel, use_container_width=True, config=PLOTLY_CONFIG)
    with col_b:
        fig_def = go.Figure()
        bugs = [comparativo[r]["bugs_abertos_na_release"] or 0 for r in ids]
        provaveis = [comparativo[r]["arquivos_com_defeito_provavel"] or 0 for r in ids]
        fig_def.add_trace(go.Bar(
            x=ids, y=bugs, name="Issues de bug abertas", marker_color=THEME_COLORS["danger"],
            text=bugs, textposition="outside",
            hovertemplate="<b>%{x}</b><br>Issues de bug: %{y}<extra></extra>"
        ))
        fig_def.add_trace(go.Bar(
            x=ids, y=provaveis, name="Arquivos com defeito provável", marker_color=THEME_COLORS["warning"],
            text=provaveis, textposition="outside",
            hovertemplate="<b>%{x}</b><br>Arquivos: %{y}<extra></extra>"
        ))
        fig_def.update_layout(_layout_barras("Defeitos por release", "Quantidade", 380))
        st.plotly_chart(fig_def, use_container_width=True, config=PLOTLY_CONFIG)

    with st.expander("Como ler a comparação"):
        st.markdown(
            "- **Velocidade:** média dos pontos de história aceitos por sprint. Os pontos planejados por "
            "sprint acompanham o número porque explicam uma velocidade baixa.\n"
            "- **Cobertura:** percentual do código do APP exercitado por testes na versão que representa a release.\n"
            "- **Issues de bug abertas:** issues com o rótulo `bug` abertas dentro do período da release.\n"
            "- **Arquivos com defeito provável:** arquivos com problema de confiabilidade aberto no SonarCloud "
            "(o que reduz a m8 do Q-Rapids)."
        )


def render_qrapids_tab(dados: dict, modo: str = MODO_PADRAO):
    """Aba do DA-R2: Q-Rapids do produto, indicadores de processo e comparação entre releases."""
    st.markdown("### Q-Rapids, Processo e Comparação entre Releases (DA-R2)")
    st.caption(
        "Índices de 0 a 1 calculados com os arquivos de `analytics-raw-data/`, conforme o Plano de Qualidade. "
        "Valor sem dado aparece como n/m (não medido), nunca como zero."
    )
    st.warning(
        "Os limiares, os pesos e os indicadores de processo são uma proposta do time e aguardam a "
        "validação do professor."
    )

    if not dados["disponivel"]:
        st.info(
            "Os arquivos de qualidade, de CI e de sprints ainda não foram coletados em `analytics-raw-data/`. "
            "Esta aba não usa dados de exemplo, porque um índice inventado seria lido como resultado real."
        )
        return

    aba_produto, aba_processo, aba_comparativo = st.tabs([
        "Qualidade do Produto", "Processo", "Comparação entre Releases"
    ])
    with aba_produto:
        _render_qrapids_produto(dados["produto"])
    with aba_processo:
        _render_qrapids_processo(dados["processo"], modo, dados.get("prp"))
    with aba_comparativo:
        _render_qrapids_comparativo(dados["comparativo"], modo)


def _grafico_do_canvas(questao: dict, serie: dict) -> go.Figure:
    """Uma série do canvas nas três releases, com o mínimo e a meta do limiar da questão.

    A meta pode variar por release (a cobertura do cronograma: 85% na R1 e na R2, 90% na R3); nesse
    caso, ela vira uma linha que acompanha as releases.
    """
    minimo, meta = questao["limiar"]["valores"]
    pontos = serie["pontos"]
    valores = [p["valor"] for p in pontos]
    fig = go.Figure(go.Scatter(
        x=[p["release"] for p in pontos],
        y=valores,
        mode="lines+markers+text",
        text=[p["texto"] if p["valor"] is not None else "" for p in pontos],
        textposition="top center",
        line=dict(color=THEME_COLORS["primary"], width=3),
        marker=dict(size=11, color=[COR_DA_FAIXA[p["faixa"]] for p in pontos],
                    line=dict(width=1, color="#0F172A")),
        hovertext=[f"{p['release']}: {p['texto']} ({p['faixa']})" for p in pontos],
        hoverinfo="text",
    ))
    fig.add_hline(y=minimo, line_dash="dash", line_color=THEME_COLORS["warning"])
    if isinstance(meta, dict):
        releases = [p["release"] for p in pontos]
        fig.add_trace(go.Scatter(x=releases, y=[meta.get(r) for r in releases], mode="lines",
                                 line=dict(dash="dot", color=THEME_COLORS["secondary"], shape="hv"),
                                 hoverinfo="skip"))
        maior_meta = max(meta.values())
    else:
        fig.add_hline(y=meta, line_dash="dot", line_color=THEME_COLORS["secondary"])
        maior_meta = meta
    medidos = [v for v in valores if v is not None]
    topo = max(medidos + [maior_meta]) * 1.18
    # Sem cores fixas de texto: o tema do Streamlit (claro ou escuro) colore títulos e eixos.
    layout = dict(title=dict(text=f"<b>{questao['area']}</b><br><sup>{serie['nome']}</sup>", x=0, xanchor="left"),
                  height=250, showlegend=False, margin=dict(l=30, r=20, t=60, b=30),
                  yaxis=dict(range=[0, topo], zeroline=False), xaxis=dict(type="category"))
    fig.update_layout(**layout)
    return fig


def render_canvas_tab(comparacao_evm: list, qrapids: dict, caracteristicas: dict, riscos_historico: dict,
                      coberturas: dict = None):
    """Canvas Analytics do DA-R3: a síntese do semestre no formato do Software Analytics Canvas."""
    st.markdown(html_do_titulo("Canvas Analytics do semestre"), unsafe_allow_html=True)
    st.markdown(
        "Síntese do projeto e do produto da R1 à R3 no **Software Analytics Canvas**, o artefato proposto "
        "por Choma et al. (SEKE 2019), leitura da aula de qualidade. Cada cartão é uma questão-chave, com os "
        "blocos do canvas rotulados; a legenda abaixo traz a pergunta-guia de cada bloco, como no artigo. "
        "Os achados são calculados com os mesmos dados das outras abas e contam só as histórias "
        "**aceitas**; quando o valor com as histórias em Aceitação PO é diferente, ele aparece ao lado. "
        f"[Como o canvas foi montado]({canvas.SITE}/metricas/canvas-analytics/)."
    )

    questoes = canvas.montar(comparacao_evm, qrapids, caracteristicas, riscos_historico, coberturas)
    st.markdown(html_do_resumo(canvas.resumo(questoes), len(questoes)), unsafe_allow_html=True)
    st.markdown(html_do_canvas(questoes), unsafe_allow_html=True)
    st.caption(
        f"Leituras, metas e tarefas revisadas pela equipe em {canvas.REVISADO_EM}; os achados são "
        "recalculados a cada coleta. A cor de cada cartão é a faixa da última medida da série principal "
        "da questão. \\* Índice parcial: calculado sem o sucesso dos testes (ST), que não foi medido nessa "
        "versão. n/m: não medida."
    )

    st.markdown(html_do_titulo("Evolução no semestre", subtitulo=True), unsafe_allow_html=True)
    st.caption("Ponto na cor da faixa. Linha tracejada amarela: mínimo; linha pontilhada verde: meta.")
    graficos = [(q, s) for q in questoes if q["limiar"]["valores"] for s in q["series"]
                if any(p["valor"] is not None for p in s["pontos"])]
    for inicio in range(0, len(graficos), 3):
        colunas = st.columns(3)
        for coluna, (questao, serie) in zip(colunas, graficos[inicio:inicio + 3]):
            with coluna:
                st.plotly_chart(_grafico_do_canvas(questao, serie), use_container_width=True,
                                key=f"canvas_{questao['id']}_{serie['nome']}")

    nome, original, pergunta = canvas.BLOCOS[5]
    st.markdown(html_do_titulo(f"{nome} ({original})", subtitulo=True), unsafe_allow_html=True)
    st.caption(pergunta)
    st.markdown(html_das_tarefas(canvas.TAREFAS), unsafe_allow_html=True)


def _render_desvios(desvios: list, dimensao: str):
    """O que desviou na dimensão e por quê, do texto mantido pela equipe em desvios_semestre.json."""
    st.markdown("##### O que desviou e por quê")
    da_dimensao = [d for d in desvios if d.get("dimensao") == dimensao]
    if not da_dimensao:
        st.info("A equipe ainda não registrou a causa dos desvios desta dimensão.")
        return
    for item in da_dimensao:
        fontes = ", ".join(item.get("fontes") or []) or "sem fonte registrada"
        # O cifrão do Streamlit abre uma fórmula; o `\\$` imprime o "R$".
        texto = f"**Desvio:** {item.get('desvio', '')}\n\n**Causa:** {item.get('causa', '')}"
        with st.container(border=True):
            st.markdown(texto.replace("$", "\\$"))
            st.caption(f"Fontes: {fontes}")


def _render_semestre_custo(custo: dict, curva: list, outro_total: dict, modo: str, escopo: dict):
    st.markdown("#### Custo")
    total = custo["total"]
    if not total:
        st.info("Nenhuma release do semestre começou, então não há EVM para somar.")
        return

    def _indice(valor):
        return "N/A" if valor is None else f"{valor:.2f}"

    def _mil(valor):
        # No cartão o valor vai em milhares, para não quebrar a linha; o exato está na tabela.
        return "N/A" if valor is None else f"R$ {valor / 1000:.1f} mil".replace(".", ",")

    colunas = st.columns(4)
    with colunas[0]:
        render_kpi("PV do semestre", _mil(total["pv"]), f"De um BAC de {_mil(total['bac'])}")
    with colunas[1]:
        render_kpi("EV do semestre", _mil(total["ev"]), "Valor do que foi entregue")
    with colunas[2]:
        render_kpi("AC do semestre", _mil(total["ac"]), "Estimado: igual ao PV")
    with colunas[3]:
        render_kpi("SPI do semestre", _indice(total["spi"]),
                   f"CPI {_indice(total['cpi'])} · {classificar_indice(total['spi']) or 'Sem faixa'}",
                   color=_cor_do_indice(total["spi"], False))

    st.dataframe(tabela_custo_semestre(custo), use_container_width=True, hide_index=True)

    outro = MODO_ENTREGUES if modo == MODO_ACEITAS else MODO_ACEITAS
    if outro_total:
        st.caption(
            f"Modo atual: {_rotulo_em_frase(modo)}. No modo {_rotulo_em_frase(outro)}, o SPI do semestre "
            f"seria {_indice(outro_total['spi'])}. O AC é estimado pela linha de base, sem custo real "
            "apurado, e por isso o CPI repete o SPI. A release final fica fora deste total."
        )

    pontos = escopo["total"]
    r1 = next((r for r in custo["linhas"] if r["id"] == "R1"), None)
    if pontos and r1 and pontos["pontos_planejados"] and total["ev"] is not None and total["bac"]:
        entregues = pontos_entregues(pontos["pontos_aceitos"], pontos["pontos_em_aceitacao"], modo)
        planejados_r1 = next(x["pontos_planejados"] for x in escopo["linhas"] if x["release"] == "R1")
        st.warning(
            f"Leia o SPI junto com o escopo. A R1 tem {r1['bac'] / total['bac']:.0%} do orçamento do semestre "
            f"(inclui a compra dos computadores) e {planejados_r1:.0f} dos {pontos['pontos_planejados']:.0f} "
            f"pontos planejados. Em pontos, o semestre entregou {entregues / pontos['pontos_planejados']:.0%} "
            f"({entregues:.0f} de {pontos['pontos_planejados']:.0f})."
        )

    if curva:
        datas = [p["data"].isoformat() for p in curva]
        fig = go.Figure()
        for chave, nome, cor, traco in (("pv", "PV (planejado)", "#94A3B8", "solid"),
                                        ("ac", "AC (estimado = PV)", "#FBBF24", "dot"),
                                        ("ev", "EV (realizado)", "#38BDF8", "solid")):
            fig.add_trace(go.Scatter(
                x=datas, y=[p[chave] for p in curva], name=nome, mode="lines",
                line=dict(color=cor, width=3, dash=traco),
                hovertemplate="%{x|%d/%m/%Y}<br>" + nome + ": R$ %{y:,.2f}<extra></extra>"
            ))
        fig.update_layout(get_plotly_layout("Custo acumulado do semestre", height=380, y_title="R$"))
        fig.update_layout(xaxis=dict(tickformat="%d/%m"), yaxis=dict(tickprefix="R$ ", rangemode="tozero"))
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)


def _render_semestre_tempo(releases: list, sprints: list):
    st.markdown("#### Tempo")
    st.markdown("##### Releases")
    st.dataframe(tabela_datas_releases(releases), use_container_width=True, hide_index=True)
    st.caption(
        "A release é realizada quando a tag dela é publicada no APP. O aceite completo é o dia em que a "
        "última história cotada na release foi fechada, depois do aceite do PO."
    )
    st.markdown("##### Sprints")
    st.dataframe(tabela_datas_sprints(sprints), use_container_width=True, hide_index=True)
    st.caption(
        "As sprints do ZenHub têm datas fixas de duas semanas, que não mostram atraso. Por isso o realizado "
        "é a data em que as histórias cotadas na sprint terminaram de ser aceitas. \"Sem história nova\" é a "
        "sprint que só trabalha o que veio das anteriores. Sprints de preparação, sem pontos, ficam de fora."
    )


def _render_semestre_escopo(escopo: dict):
    st.markdown("#### Escopo")
    if not escopo["linhas"]:
        st.info("Ainda não há release iniciada para comparar.")
        return
    for medida, titulo in (("historias", "Histórias"), ("pontos", "Pontos de história")):
        st.markdown(f"##### {titulo}")
        st.dataframe(tabela_escopo_semestre(escopo, medida), use_container_width=True, hide_index=True)
    st.caption(
        "Cada história conta uma vez, na release em que foi cotada. Aceita é a história fechada, e em "
        "aceitação é a entregue sem o aceite formal do PO. Os pontos são os mesmos da aba de EVM."
    )

    ids = [r["release"] for r in escopo["linhas"]]
    fig = go.Figure()
    for campo, nome, cor in (("pontos_aceitos", "Aceitos", THEME_COLORS["secondary"]),
                             ("pontos_em_aceitacao", "Em Aceitação PO", THEME_COLORS["warning"]),
                             ("pontos_nao_concluidos", "Não concluídos", THEME_COLORS["danger"])):
        valores = [r[campo] for r in escopo["linhas"]]
        fig.add_trace(go.Bar(
            x=ids, y=valores, name=nome, marker_color=cor,
            hovertemplate="<b>%{x}</b><br>" + nome + ": %{y:.0f} pontos<extra></extra>"
        ))
    layout = _layout_barras("Pontos planejados por release e o que aconteceu com eles", "Pontos de história", 380)
    layout["barmode"] = "stack"
    fig.update_layout(layout)
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)


def _render_semestre_qualidade(qualidade_por_repo: dict):
    st.markdown("#### Qualidade")
    linhas = [linha for repo in qualidade_por_repo.values() for linha in repo]
    if not linhas:
        st.info("Ainda não há versões medidas em `analytics-raw-data/`.")
        return
    st.dataframe(tabela_qualidade_semestre(linhas), use_container_width=True, hide_index=True)
    st.caption(
        "Cada release é a última versão medida até a data dela. "
        "O planejado é o índice Q na faixa adequada do Plano de Qualidade e a cobertura mínima do "
        "cronograma. O asterisco marca Q parcial, sem alguma métrica. O SonarCloud não separa a "
        "cobertura por nível de teste."
    )

    colunas = st.columns(2)
    for coluna, campo, titulo, eixo, faixa_y in (
        (colunas[0], "q", "Índice Q por release", "Q (0 a 1)", [0, 1.1]),
        (colunas[1], "cobertura", "Cobertura de testes por release", "Cobertura (%)", [0, 110]),
    ):
        fig = go.Figure()
        for (repo, dados), cor in zip(qualidade_por_repo.items(),
                                      (THEME_COLORS["primary"], THEME_COLORS["accent"])):
            fig.add_trace(go.Scatter(
                x=[d["release"] for d in dados], y=[d[campo] for d in dados], name=repo,
                mode="lines+markers", line=dict(color=cor, width=3), marker=dict(size=9),
                hovertemplate="<b>%{x}</b><br>" + repo + ": %{y:.2f}<extra></extra>"
            ))
        referencia = next((d for d in qualidade_por_repo.values() if d), [])
        fig.add_trace(go.Scatter(
            x=[d["release"] for d in referencia],
            y=[FAIXA_ADEQUADA if campo == "q" else d["meta_cobertura"] for d in referencia],
            name="Meta", mode="lines", line=dict(color="#94A3B8", width=2, dash="dash")
        ))
        fig.update_layout(get_plotly_layout(titulo, height=340, y_title=eixo))
        fig.update_layout(yaxis=dict(range=faixa_y))
        with coluna:
            st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)


def render_semestre_tab(sprints: list, dados: dict, is_mock: bool, modo: str = MODO_PADRAO):
    """Aba do DA-R3: planejado × realizado do semestre em custo, tempo, escopo e qualidade."""
    st.markdown("### Planejado × Realizado do Semestre (R1 a R3)")
    st.caption("Custo, tempo, escopo e qualidade da R1 à R3, com os dados da última coleta.")
    if is_mock:
        st.info(
            "Sem `zenhub_analytics.json`, esta aba não compara nada: um desvio calculado sobre dados de "
            "exemplo seria lido como resultado real."
        )
        return

    releases = [r for r in RELEASES if r["id"] in RELEASES_DO_SEMESTRE]
    hoje = agora_brasilia().date()
    outro = MODO_ENTREGUES if modo == MODO_ACEITAS else MODO_ACEITAS
    evm = compute_release_evm(sprints, releases, hoje, modo)
    lista = semestre.historias(sprints)
    custo = semestre.custo(evm["releases"])
    outro_total = semestre.custo(compute_release_evm(sprints, releases, hoje, outro)["releases"])["total"]
    escopo = semestre.escopo(evm["releases"], lista)

    _render_semestre_custo(custo, evm["curva"], outro_total, modo, escopo)
    _render_desvios(dados["desvios"], "custo")
    st.markdown("---")
    _render_semestre_tempo(
        semestre.datas_das_releases(dados["publicacoes"], lista, hoje),
        semestre.datas_das_sprints(sprints, lista, hoje),
    )
    _render_desvios(dados["desvios"], "tempo")
    st.markdown("---")
    _render_semestre_escopo(escopo)
    _render_desvios(dados["desvios"], "escopo")
    st.markdown("---")
    _render_semestre_qualidade(dados["qualidade"])
    _render_desvios(dados["desvios"], "qualidade")


_COR_DA_DECISAO = {
    "aceita": THEME_COLORS["secondary"],
    "rejeitada": THEME_COLORS["danger"],
    "rejeitada_na_revisao": THEME_COLORS["warning"],
    "corrigida": THEME_COLORS["accent"],
}

_TODAS = "Todas"


def _escolha(rotulo: str, rotulos: dict, presentes: set, chave: str):
    """Seletor de um filtro da aba; devolve a chave escolhida, ou None para todas."""
    opcoes = [k for k in rotulos if k in presentes]
    escolha = st.selectbox(rotulo, [_TODAS] + [rotulos[k] for k in opcoes], key=chave)
    return next((k for k in opcoes if rotulos[k] == escolha), None)


def render_uso_de_ia_tab(dados: dict):
    """Aba do DA-R3 (#143): retrospectiva crítica das saídas da IA generativa no semestre."""
    st.markdown("### Retrospectiva do Uso de IA (DA-R3)")
    atualizado = dados.get("atualizado_em") or "data não registrada"
    st.caption(
        "Saídas da IA generativa registradas pela equipe, com a decisão tomada e como cada uma foi "
        f"conferida. Fonte: `analytics-raw-data/uso_de_ia.json`, atualizado em {atualizado}."
    )
    saidas = dados.get("saidas") or []
    if not saidas:
        st.info("A equipe ainda não registrou as saídas da IA em `uso_de_ia.json`.")
        return

    contagem = uso_de_ia.contar_por_decisao(saidas)
    colunas = st.columns(len(contagem) + 1)
    with colunas[0]:
        rejeicao = uso_de_ia.taxa_de_rejeicao(contagem)
        render_kpi(
            "Saídas registradas", str(len(saidas)),
            f"{rejeicao * 100:.0f}% não aceitas como vieram", THEME_COLORS["primary"],
            "Saídas rejeitadas, rejeitadas na revisão ou corrigidas, sobre o total registrado.",
        )
    for coluna, (decisao, n) in zip(colunas[1:], contagem.items()):
        with coluna:
            render_kpi(uso_de_ia.ROTULOS_DECISAO[decisao], str(n), "saídas", _COR_DA_DECISAO[decisao])

    por_frente = uso_de_ia.contar_por_frente(saidas)
    nomes = [uso_de_ia.ROTULOS_FRENTE.get(f, f) for f in por_frente]
    fig = go.Figure()
    for decisao, rotulo in uso_de_ia.ROTULOS_DECISAO.items():
        fig.add_trace(go.Bar(
            name=rotulo, x=nomes, y=[c[decisao] for c in por_frente.values()],
            marker_color=_COR_DA_DECISAO[decisao],
        ))
    fig.update_layout(**get_plotly_layout("Decisão sobre as saídas da IA, por frente de uso", y_title="Saídas"))
    fig.update_layout(barmode="stack")
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    st.markdown("#### Saídas e como foram conferidas")
    filtro_frente, filtro_area, filtro_decisao = st.columns(3)
    with filtro_frente:
        frente = _escolha("Frente", uso_de_ia.ROTULOS_FRENTE, {s.get("frente") for s in saidas}, "ia_frente")
    with filtro_area:
        area = _escolha("Área", uso_de_ia.ROTULOS_AREA, {s.get("area") for s in saidas}, "ia_area")
    with filtro_decisao:
        decisao = _escolha("Decisão", uso_de_ia.ROTULOS_DECISAO, set(contagem), "ia_decisao")

    filtradas = uso_de_ia.filtrar(saidas, frente, area, decisao)
    if not filtradas:
        st.info("Nenhuma saída registrada com esses filtros.")
    for s in filtradas:
        cabecalho = " · ".join([
            s.get("release") or "sem release",
            uso_de_ia.ROTULOS_FRENTE.get(s.get("frente"), s.get("frente") or "sem frente"),
            uso_de_ia.ROTULOS_AREA.get(s.get("area"), s.get("area") or "sem área"),
            uso_de_ia.ROTULOS_DECISAO[s["decisao"]],
        ])
        pedido = f"\"{s['pedido']}\"" if s.get("pedido") else "não registrado"
        texto = (
            f"**{cabecalho}**\n\n**Pedido:** {pedido}\n\n**Saída da IA:** {s['saida']}\n\n"
            f"**Como foi conferida:** {s.get('conferencia') or 'não registrado'}"
        )
        with st.container(border=True):
            # O cifrão do Streamlit abre uma fórmula; o `\\$` imprime o "R$".
            st.markdown(texto.replace("$", "\\$"))
            st.caption(f"Fonte: {s.get('fonte') or 'sem fonte registrada'}")

    st.markdown("#### Rastro da IA nos repositórios")
    linhas = dados.get("rastro") or []
    if not linhas:
        st.info("A contagem de commits e PRs com a marca da IA não foi registrada.")
        return

    def _fracao(marcados, total, parte):
        if parte is None:
            return "não medido"
        return f"{marcados} de {total} ({parte * 100:.1f}%)"

    st.dataframe(pd.DataFrame([{
        "Repositório": l["repo"],
        "Commits com coautoria da IA": _fracao(l["commits_ia"], l["commits"], l["parte_commits"]),
        "PRs com a marca da IA": _fracao(l["prs_ia"], l["prs"], l["parte_prs"]),
    } for l in linhas]), hide_index=True, use_container_width=True)
    st.info(
        "O rastro formal subestima o uso: as marcas de coautoria e de \"Generated with Claude Code\" "
        "costumam ser apagadas ao commitar. O uso real aparece nas saídas registradas acima."
    )


def render_theory_tab():
    """Memória de cálculo e critérios formais."""
    st.markdown("### Fundamentação Teórica e Critérios Acadêmicos")
    st.markdown(r"""
    A formulação do **Agile EVM** segue o modelo de **Sulaiman, Barton e Blackburn (2006)** (*"AgileEVM - Earned Value Management in Scrum Projects"*), aplicado **por release**:

    1. **BAC (Budget at Completion)**: orçamento da release, do Plano de Custos.
    2. **PRP (Planned Release Points)**: pontos de história planejados para a release, contando cada história uma só vez entre as sprints que terminam nela.
    3. **PPC (Planned Percent Complete)**: fração dos dias da release já decorrida:
       $$PPC = \frac{\text{dias decorridos}}{\text{dias da release}}$$
    4. **APC (Actual Percent Complete)**: fração do escopo concluído, com $RPC$ os pontos entregues (os das histórias aceitas e, conforme o modo escolhido na barra lateral, também os das que estão em Aceitação PO):
       $$APC = \frac{RPC}{PRP}$$
    5. **PV (Planned Value)**: $PV = PPC \times BAC$
    6. **EV (Earned Value)**: $EV = APC \times BAC$
    7. **AC (Actual Cost)**: custo incorrido. Sem custo real apurado, é estimado por $AC = PPC \times BAC$.
    8. **SPI (Schedule Performance Index)**: $SPI = \frac{EV}{PV}$
    9. **CPI (Cost Performance Index)**: $CPI = \frac{EV}{AC}$
    10. **SV e CV**: $SV = EV - PV$ e $CV = EV - AC$
    11. **ETC e EAC**: $ETC = \frac{BAC - EV}{CPI}$ e $EAC = AC + ETC$

    **Pontos aceitos e em aceitação:** uma história só é fechada depois do aceite do PO, e o ZenHub só conta como entregue a história fechada. As histórias na coluna Aceitação PO têm o código entregue e o aceite pendente. O painel guarda as duas partes e a barra lateral escolhe se a segunda entra nos pontos entregues; o PRP não muda. Uma história que passa de uma sprint para a seguinte conta uma vez.

    **Hipóteses e limites:** o BAC de cada release é provisório e segue o Plano de Custos. O PRP depende de todas as histórias estarem estimadas no ZenHub. Cada sprint é atribuída à release em que termina. Uma história só conta como entregue depois do aceite do PO. Como o AC é estimado, o CPI coincide com o SPI até que o custo real seja registrado.
    """)


def main():
    apply_custom_theme()
    render_header()
    
    modo = render_sidebar()
    
    sprints_all, is_sprints_mock = get_zenhub_sprints_data()
    sprints_data = filter_started_sprints(sprints_all)
    risks_data, is_risks_mock = get_risks_data()
    risks_history = get_risks_history()
    sonar_data, is_sonar_mock = get_sonar_metrics_data()
    caracteristicas_data = get_caracteristicas_data()
    qrapids_data = get_qrapids_data(modo=modo)

    # Alerta global discreto caso algum dos eixos utilize dados mockados.
    # Nomeia a(s) fonte(s) em mock explicitamente: sem isso, o aviso genérico
    # aparece sempre que qualquer uma estiver mockada (ex: Riscos, bloqueado
    # pela issue #26) e passa a impressão de que TUDO está em modo demo,
    # mesmo quando as outras fontes já são dados reais.
    fontes_mock = []
    if is_sprints_mock:
        fontes_mock.append("Sprints/Agile EVM")
    if is_risks_mock:
        fontes_mock.append("Matriz de Riscos")
    if is_sonar_mock:
        fontes_mock.append("Qualidade de Produto")

    if fontes_mock:
        st.info(
            f"Modo de demonstração para: **{', '.join(fontes_mock)}**. "
            "As demais abas já consomem dados reais de `analytics-raw-data/`. "
            "Cada aba mostrada acima mostra seu próprio aviso quando usa dados simulados."
        )
    
    evm_results = compute_release_evm(sprints=sprints_all, releases=RELEASES, modo=modo)
    comparacao_evm = comparar_modos(sprints_all, RELEASES)

    # O canvas conta sempre só as histórias aceitas, como o Agile EVM; o modo da barra lateral não o muda.
    qrapids_aceitas = qrapids_data if modo == MODO_ACEITAS else get_qrapids_data(modo=MODO_ACEITAS)

    (tab_canvas, tab_semestre, tab_evm, tab_riscos, tab_processo, tab_qualidade, tab_qrapids, tab_uso_de_ia,
     tab_teoria) = st.tabs([
        "Canvas Analytics",
        "Planejado × Realizado",
        "Agile EVM e Velocity",
        "Gestão de Riscos",
        "Processo e CI/CD",
        "Qualidade de Produto",
        "Q-Rapids e R1 × R2",
        "Uso de IA",
        "Memória de Cálculo"
    ])

    with tab_canvas:
        render_canvas_tab([] if is_sprints_mock else comparacao_evm, qrapids_aceitas, caracteristicas_data,
                          risks_history, get_coberturas_por_versao())

    with tab_semestre:
        render_semestre_tab(sprints_all, get_semestre_data(), is_sprints_mock, modo)

    with tab_evm:
        render_evm_tab(evm_results, sprints_data, is_sprints_mock, modo, comparacao_evm)

    with tab_riscos:
        render_risks_tab(risks_data, is_risks_mock, risks_history)

    with tab_processo:
        render_process_tab()

    with tab_qualidade:
        render_quality_tab(sonar_data, is_sonar_mock, caracteristicas_data)

    with tab_qrapids:
        render_qrapids_tab(qrapids_data, modo)

    with tab_uso_de_ia:
        render_uso_de_ia_tab(get_uso_de_ia_data())

    with tab_teoria:
        render_theory_tab()


if __name__ == "__main__":
    main()