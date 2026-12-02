"""Interpolação dasimétrica: extensiva reparte, intensiva faz média ponderada.

Trocar uma pela outra subestima o valor sem gerar erro nenhum. É o engano que
este teste existe para pegar.
"""

import pandas as pd
import pytest

from src.malha import interpolar_extensiva, interpolar_intensiva

# Um setor dividido entre duas células, 30% numa e 70% na outra, e um segundo
# setor inteiro dentro da primeira célula.
PONTE = pd.DataFrame(
    {
        "h3_id": ["hex_a", "hex_b", "hex_a"],
        "cd_setor": ["s1", "s1", "s2"],
        "peso_dom": [0.3, 0.7, 1.0],
        "peso_piece": [30.0, 70.0, 100.0],
    }
)

VALORES = pd.DataFrame(
    {"pessoas": [1000.0, 500.0], "pct_sem_agua": [10.0, 50.0]},
    index=pd.Index(["s1", "s2"], name="cd_setor"),
)


def test_extensiva_reparte_e_conserva_o_total():
    fora = interpolar_extensiva(PONTE, VALORES[["pessoas"]])
    assert fora.loc["hex_a", "pessoas"] == 800.0  # 0,3 × 1000 + 1,0 × 500
    assert fora.loc["hex_b", "pessoas"] == 700.0  # 0,7 × 1000
    assert fora["pessoas"].sum() == VALORES["pessoas"].sum()


def test_intensiva_faz_media_ponderada_por_domicilios():
    fora = interpolar_intensiva(PONTE, VALORES[["pct_sem_agua"]])
    # hex_a recebe 30 domicílios a 10% e 100 a 50% → (30×10 + 100×50)/130
    assert fora.loc["hex_a", "pct_sem_agua"] == pytest.approx(40.769230769)
    # hex_b só tem o setor 1, então herda o percentual inteiro, não 70% dele.
    assert fora.loc["hex_b", "pct_sem_agua"] == 10.0


def test_intensiva_nao_e_igual_a_extensiva():
    """O erro clássico: repartir um percentual como se fosse contagem."""
    certo = interpolar_intensiva(PONTE, VALORES[["pct_sem_agua"]])
    errado = interpolar_extensiva(PONTE, VALORES[["pct_sem_agua"]])
    assert errado.loc["hex_b", "pct_sem_agua"] == 7.0  # 0,7 × 10 — subestimado
    assert certo.loc["hex_b", "pct_sem_agua"] == 10.0

