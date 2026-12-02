"""Seleção do script de recálculo no QGIS (ADR-0041), num caso pequeno."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qgis"))
import recalcular_rede as r  # noqa: E402


def _caso():
    # Quatro hexágonos com 100 moradores cada, sem exposição.
    hexes = {h: (100.0, 0.0) for h in "abcd"}
    cand = {
        1: {"tipologia": "Urbano", "regional": "CENTRO", "ipr": 0.9},
        2: {"tipologia": "Urbano", "regional": "OESTE", "ipr": 0.8},
        3: {"tipologia": "Verde", "regional": "OESTE", "ipr": 0.7},
        4: {"tipologia": "Urbano", "regional": "OESTE", "ipr": 0.6},
    }
    cobertura = {1: [("a", 100), ("b", 700)], 2: [("b", 100), ("c", 900)], 3: [("c", 50), ("d", 300)], 4: [("a", 200)]}
    vizinhos = {1: [(4, 500)], 4: [(1, 500)]}
    return cand, hexes, cobertura, vizinhos


def _ids(escolhidos):
    return [(i, f) for i, f, _ in escolhidos]


def test_fases_e_espacamento():
    cand, hexes, cob, viz = _caso()
    esc, _ = r.selecionar(cand, hexes, cob, viz, raio=800, n_urbanos=2, meta=0.75, espacamento=600,
                          espacamento_por_regional={}, minimo_por_regional={}, potencial=False)
    # 1 cobre a e b; 4 fica a 500 m de 1 e sai; 2 entra pela meta de urbanos, 3 completa a meta.
    assert _ids(esc) == [(1, r.FASES[1]), (2, r.FASES[1]), (3, r.FASES[2])]
    assert abs(esc[-1][2] - 1.0) < 1e-12


def test_raio_e_espacamento_por_regional():
    cand, hexes, cob, viz = _caso()
    esc, alcance = r.selecionar(cand, hexes, cob, viz, raio=1000, n_urbanos=3, meta=1.0, espacamento=600,
                                espacamento_por_regional={"OESTE": 400}, minimo_por_regional={"OESTE": 1},
                                potencial=False)
    assert alcance[2] == {"b", "c"}
    # O mínimo do OESTE escolhe primeiro o urbano 2; o urbano 4 do OESTE aceita 400 m, mas fica a 500 m de 1 e entra.
    assert [i for i, _, _ in esc][:1] == [2]
    assert 4 in [i for i, _, _ in esc]
