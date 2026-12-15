import io
from urllib.error import HTTPError, URLError

import pytest

import baixar_dados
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


def _simular_downloads(monkeypatch, respostas):
    """Troca o urlopen por respostas prontas; uma exceção na lista é lançada."""
    fila = iter(respostas)

    def falso_urlopen(requisicao, timeout):
        item = next(fila)
        if isinstance(item, Exception):
            raise item
        return io.BytesIO(item)

    monkeypatch.setattr(baixar_dados, "urlopen", falso_urlopen)


@pytest.mark.parametrize(
    "erro",
    [
        HTTPError("http://x", 403, "Forbidden", {}, None),
        URLError("sem rede"),
    ],
)
def test_erro_no_download_preserva_arquivo_existente(tmp_path, monkeypatch, erro):
    destino = tmp_path / "ca-2025-01.csv"
    destino.write_text("conteudo antigo")
    mes_ok = b"cabecalho\nlinha\n"
    _simular_downloads(monkeypatch, [mes_ok, mes_ok, erro])

    with pytest.raises(type(erro)):
        baixar_dados.baixar_dados(2025, 1, tmp_path)

    assert destino.read_text() == "conteudo antigo"
    assert not (tmp_path / "ca-2025-01.csv.part").exists()


def test_juncao_descarta_cabecalho_repetido_e_separa_os_meses(tmp_path, monkeypatch):
    meses = [b"cab\nA1\nA2", b"cab\nB1\n", b"cab\nC1\n", b"cab\nD1\n", b"cab\nE1\n", b"cab\nF1"]
    _simular_downloads(monkeypatch, meses)

    destino = baixar_dados.baixar_dados(2025, 1, tmp_path)

    assert destino.read_text().splitlines() == ["cab", "A1", "A2", "B1", "C1", "D1", "E1", "F1"]
