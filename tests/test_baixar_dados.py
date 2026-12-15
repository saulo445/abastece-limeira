import pytest

from baixar_dados import montar_url, nome_arquivo

BASE = (
    "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
    "arquivos/shpc/dsan"
)


def test_nome_do_arquivo_local_junta_o_semestre():
    assert nome_arquivo(2025, 1) == "ca-2025-01.csv"
    assert nome_arquivo(2025, 2) == "ca-2025-02.csv"


def test_url_mensal_segue_o_padrao_de_2023_a_2025():
    assert montar_url(2025, 1) == f"{BASE}/2025/precos-gasolina-etanol-01.csv"
    assert montar_url(2024, 12) == f"{BASE}/2024/precos-gasolina-etanol-12.csv"


def test_url_de_2026_usa_o_nome_publicado_pela_anp():
    assert montar_url(2026, 10) == f"{BASE}/2026/10-gasolina-etanol.csv"


def test_mes_de_2026_ainda_nao_publicado_gera_erro():
    with pytest.raises(ValueError):
        montar_url(2026, 12)


def test_ano_anterior_a_2023_gera_erro():
    with pytest.raises(ValueError):
        montar_url(2022, 1)
