import argparse
from math import isclose, isfinite
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from analisar_precos import ler_coletas, resumir_precos


COMBUSTIVEIS = ["GASOLINA", "ETANOL"]


def tabela_semanal(resumo: pd.DataFrame) -> pd.DataFrame:
    tabela = resumo.pivot(
        index="inicio_semana", columns="combustivel", values="preco_mediano"
    ).reindex(columns=COMBUSTIVEIS)
    return tabela.asfreq("W-MON")


def valores_reais(valor: float, casas: int = 2) -> str:
    return f"R$ {valor:.{casas}f}".replace(".", ",")


def gerar_grafico(tabela: pd.DataFrame, saida: Path) -> None:
    fig, (evolucao, diferenca) = plt.subplots(
        2, 1, sharex=True, figsize=(10, 6.8), height_ratios=[2, 1],
        layout="constrained",
    )
    fig.suptitle("Gasolina comum e etanol em Limeira, SP", fontsize=17, fontweight="bold")

    for combustivel, cor, marcador, estilo in [
        ("GASOLINA", "#174770", "o", "-"),
        ("ETANOL", "#9e4624", "s", "--"),
    ]:
        evolucao.plot(
            tabela.index, tabela[combustivel], color=cor, marker=marcador,
            linestyle=estilo, markersize=4, label=combustivel.title(),
        )
    evolucao.set_title("Preço mediano semanal", loc="left")
    evolucao.set_ylabel("R$ por litro")
    evolucao.legend(frameon=False)

    diferenca.axhline(0, color="#737b85", linewidth=1)
    valores = tabela["GASOLINA"] - tabela["ETANOL"]
    diferenca.plot(tabela.index, valores, color="#53633b", marker="o", markersize=4)
    if valores.dropna().empty:
        diferenca.text(
            0.5, 0.5, "Nenhuma semana tem os dois combustíveis.",
            transform=diferenca.transAxes, ha="center", va="bottom",
        )
    diferenca.set_title("Diferença por litro (gasolina menos etanol)", loc="left")
    diferenca.set_ylabel("R$ por litro")
    diferenca.set_xlabel("Início da semana de coleta")
    datas = mdates.AutoDateLocator(minticks=3, maxticks=8)
    diferenca.xaxis.set_major_locator(datas)
    diferenca.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m/%Y"))
    diferenca.tick_params(axis="x", labelrotation=25)
    if len(tabela) == 1:
        semana = tabela.index[0]
        margem = pd.Timedelta(days=3)
        diferenca.set_xlim(semana - margem, semana + margem)
    for eixo in (evolucao, diferenca):
        eixo.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
        eixo.grid(axis="y", alpha=0.25)
        eixo.spines[["top", "right"]].set_visible(False)
    fig.text(0.99, 0.99, "Fonte: ANP", ha="right", va="top", fontsize=9)

    saida.parent.mkdir(parents=True, exist_ok=True)
    try:
        fig.savefig(saida, dpi=160, format="png")
    finally:
        plt.close(fig)


def consumo_positivo(texto: str) -> float:
    try:
        valor = float(texto.replace(",", "."))
    except ValueError as erro:
        raise argparse.ArgumentTypeError("Informe o consumo em km/l.") from erro
    if not isfinite(valor) or valor <= 0:
        raise argparse.ArgumentTypeError("O consumo em km/l deve ser positivo e finito.")
    return valor


def simular(tabela: pd.DataFrame, gasolina_km_l: float, etanol_km_l: float) -> None:
    comparaveis = tabela.dropna(subset=COMBUSTIVEIS)
    if comparaveis.empty:
        print("Simulação indisponível: nenhuma semana tem preços dos dois combustíveis.")
        return

    semana = comparaveis.index[-1]
    preco_gasolina, preco_etanol = comparaveis.iloc[-1]
    gasolina_por_km = preco_gasolina / gasolina_km_l
    etanol_por_km = preco_etanol / etanol_km_l

    print(f"Simulação com os preços medianos da semana iniciada em {semana:%d/%m/%Y}")
    print(f"Gasolina: {valores_reais(preco_gasolina)}/l | {valores_reais(gasolina_por_km, 3)}/km")
    print(f"Etanol:   {valores_reais(preco_etanol)}/l | {valores_reais(etanol_por_km, 3)}/km")

    if isclose(gasolina_por_km, etanol_por_km, rel_tol=1e-9, abs_tol=1e-12):
        print("Os dois combustíveis têm o mesmo custo por quilômetro.")
        return

    mais_barato = "Gasolina" if gasolina_por_km < etanol_por_km else "Etanol"
    economia_100_km = abs(gasolina_por_km - etanol_por_km) * 100
    print(f"{mais_barato} tem menor custo por km. Economia a cada 100 km: {valores_reais(economia_100_km)}.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera gráficos da ANP e compara o custo por km em Limeira."
    )
    parser.add_argument("csv", type=Path, help="CSV de combustíveis automotivos da ANP.")
    parser.add_argument(
        "--grafico", type=Path, default=Path("outputs/comparacao_semanal.png"),
        help="Caminho do gráfico PNG.",
    )
    parser.add_argument("--gasolina-km-l", type=consumo_positivo, help="Consumo do carro com gasolina.")
    parser.add_argument("--etanol-km-l", type=consumo_positivo, help="Consumo do carro com etanol.")
    args = parser.parse_args()

    if (args.gasolina_km_l is None) != (args.etanol_km_l is None):
        parser.error("Informe os dois consumos para usar o simulador.")
    if args.grafico.suffix.lower() != ".png":
        parser.error("O caminho do gráfico deve terminar em .png.")

    try:
        tabela = tabela_semanal(resumir_precos(ler_coletas(args.csv)))
        gerar_grafico(tabela, args.grafico)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")

    print(f"Gráfico salvo em {args.grafico}")
    if args.gasolina_km_l is not None:
        simular(tabela, args.gasolina_km_l, args.etanol_km_l)


if __name__ == "__main__":
    main()
