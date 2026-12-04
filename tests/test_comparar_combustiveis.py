import argparse

import pytest

from analisar_precos import ler_coletas, resumir_precos
from comparar_combustiveis import consumo_positivo, simular, tabela_semanal


def test_consumo_positivo_valida_entrada():
    assert consumo_positivo("12,5") == 12.5
    for valor in ["0", "abc", "nan"]:
        with pytest.raises(argparse.ArgumentTypeError):
            consumo_positivo(valor)


def test_simular_calcula_custo_por_km_e_economia(caminho_amostra, capsys):
    tabela = tabela_semanal(resumir_precos(ler_coletas(caminho_amostra)))

    simular(tabela, 12.5, 8.7)
    saida = capsys.readouterr().out

    assert "semana iniciada em 12/01/2026" in saida
    assert "Gasolina: R$ 6,50/l | R$ 0,520/km" in saida
    assert "Etanol:   R$ 4,55/l | R$ 0,523/km" in saida
    assert "Gasolina tem menor custo por km" in saida
    assert "Economia a cada 100 km: R$ 0,30" in saida
