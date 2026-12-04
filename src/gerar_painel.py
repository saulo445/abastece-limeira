import argparse
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly import io as pio
from plotly.subplots import make_subplots

from analisar_precos import ler_coletas, resumir_precos
from comparar_combustiveis import COMBUSTIVEIS, tabela_semanal


CORES = {"GASOLINA": "#257de0", "ETANOL": "#f47230"}
ROTULOS = {"GASOLINA": "Gasolina", "ETANOL": "Etanol"}


def criar_graficos(tabela: pd.DataFrame) -> go.Figure:
    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.09,
        row_heights=[0.42, 0.25, 0.33],
        subplot_titles=(
            "Preço mediano semanal",
            "Diferença por litro (gasolina menos etanol)",
            "Razão etanol / gasolina",
        ),
    )

    for combustivel in COMBUSTIVEIS:
        fig.add_trace(
            go.Scatter(
                x=tabela.index,
                y=tabela[combustivel],
                name=ROTULOS[combustivel],
                mode="lines+markers",
                line={"color": CORES[combustivel], "width": 2},
                marker={"size": 8, "line": {"color": "#ffffff", "width": 2}},
                hovertemplate=(
                    f"{ROTULOS[combustivel]}<br>Semana iniciada em "
                    "%{x|%d/%m/%Y}<br>R$ %{y:.2f}/l<extra></extra>"
                ),
            ),
            row=1,
            col=1,
        )

    diferenca = tabela["GASOLINA"] - tabela["ETANOL"]
    fig.add_trace(
        go.Scatter(
            x=tabela.index,
            y=diferenca,
            name="Diferença",
            mode="lines+markers",
            line={"color": CORES["GASOLINA"], "width": 2},
            marker={"size": 8, "line": {"color": "#ffffff", "width": 2}},
            showlegend=False,
            hovertemplate=(
                "Semana iniciada em %{x|%d/%m/%Y}<br>"
                "Diferença: R$ %{y:.2f}/l<extra></extra>"
            ),
        ),
        row=2,
        col=1,
    )

    razao = tabela["ETANOL"] / tabela["GASOLINA"]
    fig.add_trace(
        go.Scatter(
            x=tabela.index,
            y=razao,
            name="Etanol / gasolina",
            mode="lines+markers",
            line={"color": CORES["ETANOL"], "width": 2},
            marker={"size": 8, "line": {"color": "#ffffff", "width": 2}},
            showlegend=False,
            hovertemplate=(
                "Semana iniciada em %{x|%d/%m/%Y}<br>"
                "Razão: %{y:.1%}<extra></extra>"
            ),
        ),
        row=3,
        col=1,
    )
    fig.add_hline(y=0, line={"color": "#c2c2c2", "width": 1}, row=2, col=1)
    fig.add_hline(
        y=0.7,
        line={"color": "#666666", "width": 1, "dash": "dash"},
        annotation_text="Referência de 70%",
        annotation_position="top left",
        row=3,
        col=1,
    )

    fig.update_layout(
        title={"text": "Abastece Limeira — gasolina e etanol", "x": 0.02},
        height=1050,
        margin={"l": 70, "r": 40, "t": 100, "b": 70},
        font={"family": 'system-ui, -apple-system, "Segoe UI", sans-serif', "color": "#191919"},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        hovermode="x unified",
        separators=",.",
        legend={"orientation": "h", "y": 1.04, "x": 0},
    )
    fig.update_xaxes(tickformat="%d/%m/%Y", gridcolor="#e7e7e7")
    fig.update_xaxes(title_text="Início da semana de coleta", row=3, col=1)
    fig.update_yaxes(tickformat=".2f", gridcolor="#e7e7e7", row=1, col=1)
    fig.update_yaxes(title_text="R$ por litro", row=1, col=1)
    fig.update_yaxes(tickformat=".2f", gridcolor="#e7e7e7", row=2, col=1)
    fig.update_yaxes(title_text="R$ por litro", row=2, col=1)
    fig.update_yaxes(tickformat=".0%", gridcolor="#e7e7e7", row=3, col=1)
    fig.update_yaxes(title_text="Razão", row=3, col=1)
    return fig


def tabela_html(tabela: pd.DataFrame) -> str:
    acessivel = tabela.reset_index().copy()
    acessivel["inicio_semana"] = acessivel["inicio_semana"].dt.strftime("%d/%m/%Y")
    acessivel["Diferença (R$/l)"] = acessivel["GASOLINA"] - acessivel["ETANOL"]
    acessivel["Etanol / gasolina"] = acessivel["ETANOL"] / acessivel["GASOLINA"]
    acessivel = acessivel.rename(
        columns={
            "inicio_semana": "Início da semana",
            "GASOLINA": "Gasolina (R$/l)",
            "ETANOL": "Etanol (R$/l)",
        }
    )
    colunas_valores = ["Gasolina (R$/l)", "Etanol (R$/l)", "Diferença (R$/l)"]
    for coluna in colunas_valores:
        acessivel[coluna] = acessivel[coluna].map(
            lambda valor: "—" if pd.isna(valor) else f"{valor:.2f}".replace(".", ",")
        )
    acessivel["Etanol / gasolina"] = acessivel["Etanol / gasolina"].map(
        lambda valor: "—" if pd.isna(valor) else f"{valor:.1%}".replace(".", ",")
    )
    return acessivel.to_html(index=False, border=0, classes="tabela-dados")


def gerar_painel(tabela: pd.DataFrame, saida: Path) -> None:
    graficos = pio.to_html(
        criar_graficos(tabela),
        full_html=False,
        include_plotlyjs=True,
        config={"displaylogo": False, "responsive": True, "locale": "pt-BR"},
    )
    documento = f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Abastece Limeira</title>
  <style>
    body {{ max-width: 1200px; margin: 0 auto; padding: 16px; color: #191919; background: #fff; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }}
    .nota {{ color: #666; line-height: 1.5; }}
    details {{ margin: 24px 0; }}
    summary {{ cursor: pointer; font-weight: 600; }}
    .tabela-dados {{ border-collapse: collapse; margin-top: 16px; width: 100%; text-align: right; font-variant-numeric: tabular-nums; }}
    .tabela-dados th, .tabela-dados td {{ padding: 8px; border-bottom: 1px solid #e7e7e7; }}
    .tabela-dados th:first-child, .tabela-dados td:first-child {{ text-align: left; }}
  </style>
</head>
<body>
  {graficos}
  <p class="nota">Fonte: ANP. As semanas começam na segunda-feira. A referência de 70% é uma regra prática e não substitui o consumo real do veículo.</p>
  <details>
    <summary>Ver dados em tabela</summary>
    {tabela_html(tabela)}
  </details>
</body>
</html>
"""
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(documento, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera um painel HTML interativo com preços de combustíveis em Limeira."
    )
    parser.add_argument("csv", type=Path, help="CSV de combustíveis automotivos da ANP.")
    parser.add_argument(
        "--saida", type=Path, default=Path("outputs/painel.html"), help="Caminho do HTML de saída."
    )
    args = parser.parse_args()

    if args.saida.suffix.lower() != ".html":
        parser.error("O caminho de saída deve terminar em .html.")

    try:
        tabela = tabela_semanal(resumir_precos(ler_coletas(args.csv)))
        gerar_painel(tabela, args.saida)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")

    print(f"Painel salvo em {args.saida}")


if __name__ == "__main__":
    main()
