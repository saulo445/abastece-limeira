import argparse
import shutil
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


URL_BASE = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "arquivos/shpc/dsas/ca"
)
LINK_DOWNLOAD_MANUAL = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "serie-historica-de-precos-de-combustiveis"
)
USER_AGENT = "abastece-limeira/1.0 (projeto de portfolio)"


def nome_arquivo(ano: int, semestre: int) -> str:
    return f"ca-{ano}-0{semestre}.csv"


def montar_url(ano: int, semestre: int) -> str:
    return f"{URL_BASE}/{nome_arquivo(ano, semestre)}"


def baixar_dados(ano: int, semestre: int, pasta: Path = Path("dados")) -> Path:
    destino = pasta / nome_arquivo(ano, semestre)
    requisicao = Request(montar_url(ano, semestre), headers={"User-Agent": USER_AGENT})
    with urlopen(requisicao, timeout=60) as resposta:
        pasta.mkdir(parents=True, exist_ok=True)
        with destino.open("wb") as arquivo:
            shutil.copyfileobj(resposta, arquivo)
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
    except (URLError, OSError) as erro:
        parser.exit(
            1,
            f"Erro: não foi possível baixar o arquivo: {erro}.\n"
            f"Tente novamente ou baixe-o manualmente em {LINK_DOWNLOAD_MANUAL}.\n",
        )

    print(f"Arquivo salvo em {destino}")


if __name__ == "__main__":
    main()
