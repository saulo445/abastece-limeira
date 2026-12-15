import argparse
import shutil
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


URL_BASE = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "arquivos/shpc/dsan"
)
ANO_MINIMO = 2023  # antes disso a ANP usa outro formato (semestral/zip)
# Em 2026 a ANP publicou cada mês com um nome diferente, então listamos um a um.
NOMES_2026 = {
    1: "01-dados-abertos-precos-gasolina-etanol.csv",
    2: "02-cados-abertos-preco-gasolina-etanol.csv",
    3: "03-dados-abertos-precos-gasolina-etanol.csv",
    4: "04-dados-abertos-precos-gasolina-etanol",
    5: "05-dados-abertos-precos-gasolina-etanol.csv",
    6: "06-dados-abertos-precos-2026-06-gasolina-etanol.csv",
    7: "07-dados-abertos-precos-gasolina-etanol.csv",
    8: "08-dados-abertos-precos-2026-08-gasolina-etanol.csv",
    9: "09-dados-abertos-precos-2026-09-gasolina-etanol.csv",
    10: "10-gasolina-etanol.csv",
    11: "11-gasolina-etanol.csv",
}
LINK_DOWNLOAD_MANUAL = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "serie-historica-de-precos-de-combustiveis"
)
USER_AGENT = "abastece-limeira/1.0 (projeto de portfolio)"


def nome_arquivo(ano: int, semestre: int) -> str:
    """Nome do arquivo local, que junta os 6 meses do semestre."""
    return f"ca-{ano}-0{semestre}.csv"


def montar_url(ano: int, mes: int) -> str:
    """URL do arquivo mensal de gasolina e etanol da ANP."""
    if ano < ANO_MINIMO:
        raise ValueError(f"só há suporte a partir de {ANO_MINIMO}")
    if ano == 2026:
        if mes not in NOMES_2026:
            raise ValueError(f"a ANP ainda não publicou {mes:02d}/{ano}")
        return f"{URL_BASE}/2026/{NOMES_2026[mes]}"
    return f"{URL_BASE}/{ano}/precos-gasolina-etanol-{mes:02d}.csv"


def baixar_dados(ano: int, semestre: int, pasta: Path = Path("dados")) -> Path:
    """Baixa os 6 arquivos mensais do semestre e junta tudo em um só CSV."""
    primeiro_mes = 1 if semestre == 1 else 7
    urls = [montar_url(ano, mes) for mes in range(primeiro_mes, primeiro_mes + 6)]
    destino = pasta / nome_arquivo(ano, semestre)
    pasta.mkdir(parents=True, exist_ok=True)
    try:
        with destino.open("wb") as arquivo:
            for i, url in enumerate(urls):
                requisicao = Request(url, headers={"User-Agent": USER_AGENT})
                with urlopen(requisicao, timeout=60) as resposta:
                    if i > 0:
                        resposta.readline()  # descarta o cabeçalho repetido
                    shutil.copyfileobj(resposta, arquivo)
    except BaseException:
        destino.unlink(missing_ok=True)  # não deixa um CSV incompleto
        raise
    return destino


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Baixa um CSV semestral da série histórica de preços da ANP."
    )
    parser.add_argument("--ano", type=int, required=True, help="Ano com quatro dígitos.")
    parser.add_argument("--semestre", type=int, required=True, choices=[1, 2])
    args = parser.parse_args()

    try:
        destino = baixar_dados(args.ano, args.semestre)
    except HTTPError as erro:
        if erro.code == 403:
            mensagem = "a ANP recusou o download automatizado (HTTP 403)."
        else:
            mensagem = f"a ANP respondeu com erro HTTP {erro.code}."
        parser.exit(
            1,
            f"Erro: {mensagem}\n"
            f"Baixe o arquivo manualmente em {LINK_DOWNLOAD_MANUAL}\n"
            f"e salve-o como dados/{nome_arquivo(args.ano, args.semestre)}.\n",
        )
    except ValueError as erro:
        parser.exit(
            1,
            f"Erro: {erro}.\n"
            f"Baixe o arquivo manualmente em {LINK_DOWNLOAD_MANUAL}\n"
            f"e salve-o como dados/{nome_arquivo(args.ano, args.semestre)}.\n",
        )
    except (URLError, OSError) as erro:
        parser.exit(
            1,
            f"Erro: não foi possível baixar o arquivo: {erro}.\n"
            f"Tente novamente ou baixe-o manualmente em {LINK_DOWNLOAD_MANUAL}.\n",
        )

    print(f"Arquivo salvo em {destino}")


if __name__ == "__main__":
    main()
