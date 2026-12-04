import pandas as pd
import pytest

from analisar_precos import ler_coletas, resumir_precos


# Os preços, postos e demais valores do CSV são inteiramente fictícios.
def test_filtra_cidade_estado_e_produto_e_converte_virgula_decimal(caminho_amostra):
    resumo = resumir_precos(ler_coletas(caminho_amostra))

    assert len(resumo) == 4
    assert set(resumo["combustivel"]) == {"GASOLINA", "ETANOL"}
    gasolina = resumo.loc[
        (resumo["inicio_semana"] == pd.Timestamp("2026-01-05"))
        & (resumo["combustivel"] == "GASOLINA")
    ].iloc[0]
    assert gasolina["preco_mediano"] == pytest.approx(5.50)
    assert gasolina["quantidade_coletas"] == 2


def test_semana_comeca_na_segunda_e_usa_a_mediana(caminho_amostra):
    resumo = resumir_precos(ler_coletas(caminho_amostra))

    etanol = resumo.loc[
        (resumo["inicio_semana"] == pd.Timestamp("2026-01-05"))
        & (resumo["combustivel"] == "ETANOL")
    ].iloc[0]
    assert etanol["preco_mediano"] == pytest.approx((3.50 + 4.10) / 2)
    assert resumo["inicio_semana"].dt.day_of_week.eq(0).all()
    assert resumo["inicio_semana"].tolist() == [
        pd.Timestamp("2026-01-05"),
        pd.Timestamp("2026-01-05"),
        pd.Timestamp("2026-01-12"),
        pd.Timestamp("2026-01-12"),
    ]


def test_descarta_datas_invalidas_precos_zero_e_nao_numericos(caminho_amostra):
    resumo = resumir_precos(ler_coletas(caminho_amostra))
    segunda_semana = resumo.loc[resumo["inicio_semana"] == pd.Timestamp("2026-01-12")]

    assert len(segunda_semana) == 2
    assert segunda_semana["quantidade_coletas"].eq(1).all()
    precos = segunda_semana.set_index("combustivel")["preco_mediano"]
    assert precos.to_dict() == pytest.approx({"ETANOL": 4.55, "GASOLINA": 6.50})


def test_levanta_erro_quando_nao_ha_dados_validos(caminho_amostra):
    coletas = ler_coletas(caminho_amostra)
    coletas["Municipio"] = "CAMPINAS"

    with pytest.raises(ValueError, match="não trouxe coletas válidas"):
        resumir_precos(coletas)
