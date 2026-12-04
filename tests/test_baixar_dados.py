from baixar_dados import montar_url, nome_arquivo


def test_monta_nome_e_url_oficial_sem_acessar_a_rede():
    assert nome_arquivo(2026, 1) == "ca-2026-01.csv"
    assert montar_url(2026, 1) == (
        "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/"
        "arquivos/shpc/dsas/ca/ca-2026-01.csv"
    )
    assert nome_arquivo(2025, 2) == "ca-2025-02.csv"
