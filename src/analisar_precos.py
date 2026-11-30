import argparse
from pathlib import Path

import pandas as pd


COLUNAS_ANP = [
    "Estado - Sigla", "Municipio", "Produto", "Data da Coleta", "Valor de Venda"
]


def ler_coletas(caminho: Path) -> pd.DataFrame:
    opcoes = {"sep": ";", "usecols": COLUNAS_ANP, "dtype": "string"}
    try:
        return pd.read_csv(caminho, encoding="utf-8-sig", **opcoes)
    except UnicodeDecodeError:
        return pd.read_csv(caminho, encoding="latin-1", **opcoes)


def resumir_precos(coletas: pd.DataFrame) -> pd.DataFrame:
    estado = coletas["Estado - Sigla"].str.strip().str.upper()
    municipio = coletas["Municipio"].str.strip().str.upper()
    produto = coletas["Produto"].str.strip().str.upper()
    recorte = coletas.loc[
        estado.eq("SP") & municipio.eq("LIMEIRA") & produto.isin(["GASOLINA", "ETANOL"])
    ].copy()
    recorte["combustivel"] = produto.loc[recorte.index]
    recorte["data"] = pd.to_datetime(
        recorte["Data da Coleta"].str.strip(), format="%d/%m/%Y", errors="coerce"
    )
    recorte["preco"] = pd.to_numeric(
        recorte["Valor de Venda"].str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )
    recorte = recorte.loc[recorte["data"].notna() & recorte["preco"].gt(0)].copy()
    if recorte.empty:
        raise ValueError("O arquivo não trouxe coletas válidas de gasolina ou etanol em Limeira, SP.")

    recorte["inicio_semana"] = recorte["data"].dt.to_period("W-SUN").dt.start_time
    resumo = recorte.groupby(["inicio_semana", "combustivel"], as_index=False).agg(
        preco_mediano=("preco", "median"),
        quantidade_coletas=("preco", "size"),
    )
    return resumo


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Resume preços semanais de gasolina comum e etanol em Limeira."
    )
    parser.add_argument("csv", type=Path, help="CSV de combustíveis automotivos da ANP.")
    parser.add_argument(
        "--saida", type=Path, default=Path("outputs/precos_semanais.csv"),
        help="Caminho do CSV de saída.",
    )
    args = parser.parse_args()

    try:
        resumo = resumir_precos(ler_coletas(args.csv))
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        resumo.to_csv(args.saida, index=False)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")

    print(f"{len(resumo)} linhas gravadas em {args.saida}")


if __name__ == "__main__":
    main()
