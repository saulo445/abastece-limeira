import sys
from pathlib import Path

import pytest


RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))


@pytest.fixture
def caminho_amostra() -> Path:
    return Path(__file__).parent / "dados" / "amostra_anp.csv"
