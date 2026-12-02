"""Normalização min-max e soma ponderada — os dois pontos que erram em silêncio."""

import pandas as pd
import pytest

from src.config import carregar
from src.demanda import calcular, normalizar


def test_normalizacao_direta_vai_de_zero_a_um():
    s = pd.Series([10.0, 20.0, 30.0])
    assert normalizar(s, "direto").tolist() == [0.0, 0.5, 1.0]


def test_criterio_invertido_troca_as_pontas():
    """No critério invertido o maior valor bruto tem de virar a menor prioridade."""
    s = pd.Series([10.0, 20.0, 30.0])
    assert normalizar(s, "invertido").tolist() == [1.0, 0.5, 0.0]


def test_serie_constante_nao_pontua():
    s = pd.Series([7.0, 7.0, 7.0])
    assert normalizar(s, "direto").tolist() == [0.0, 0.0, 0.0]


def test_teto_satura_a_cauda():
    """Acima do teto todos empatam no máximo, e abaixo dele a escala é linear."""
    s = pd.Series([0.0, 400.0, 800.0, 5000.0])
    assert normalizar(s, "direto", teto=800).tolist() == [0.0, 0.5, 1.0, 1.0]


def test_sentido_invalido_falha():
    with pytest.raises(ValueError):
        normalizar(pd.Series([1.0, 2.0]), "crescente")


def test_pesos_da_cidade_somam_um():
    cfg = carregar("belo_horizonte")
    assert abs(sum(cfg.pesos.values()) - 1.0) < 1e-9


def test_indice_fica_entre_zero_e_um():
    cfg = carregar("belo_horizonte")
    idx = pd.Index(["a", "b", "c"], name="h3_id")
    criterios = {
        nome: pd.Series([1.0, 5.0, 9.0], index=idx, name=nome) for nome in cfg.pesos
    }
    fora = calcular(cfg, criterios)
    assert fora["ipr"].between(0, 1).all()
    assert fora["nivel"].between(1, cfg.metas["niveis_prioridade"]).all()


def test_criterio_faltando_falha():
    cfg = carregar("belo_horizonte")
    idx = pd.Index(["a", "b"], name="h3_id")
    criterios = {nome: pd.Series([1.0, 2.0], index=idx) for nome in list(cfg.pesos)[:-1]}
    with pytest.raises(ValueError):
        calcular(cfg, criterios)


def test_metodo_de_quebra_invalido_falha():
    from src.demanda import niveis

    with pytest.raises(ValueError):
        niveis(pd.Series([0.1, 0.5, 0.9]), k=3, metodo="chute")


def test_amplitude_igual_respeita_as_faixas():
    """Com faixas de largura igual, o valor sabe em qual nível tem de cair."""
    from src.demanda import niveis

    s = pd.Series([0.0, 0.1, 0.5, 0.9, 1.0])
    n = niveis(s, k=5, metodo="amplitude_igual")
    assert n.iloc[0] == 1 and n.iloc[-1] == 5
    assert n.iloc[2] == 3  # 0,5 cai na faixa do meio
