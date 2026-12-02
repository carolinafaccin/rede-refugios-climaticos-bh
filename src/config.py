"""Lê os JSONs de configuração e resolve os caminhos do disco.

Consome: config/<slug>.json (pesos, filtros, fontes, metas) e, se existir,
         config/config.local.json, que troca as pastas de dados padrão.
Produz:  um objeto Config usado por todos os demais módulos.
Rodar:   from src.config import carregar; cfg = carregar("belo_horizonte")

Por padrão as entradas ficam em `dados/entradas/` e as saídas em
`dados/saidas/`, na raiz do repositório: é a pasta que sai do zip de dados
publicado no Zenodo. Para usar outras pastas, crie `config/config.local.json`
a partir de `config/config.local.json.example`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Separa o que é insumo cacheado de fonte externa, o que é passo intermediário
# do cálculo e o que é entregável, para não virar uma pasta só com tudo junto.
PASTAS = {
    "insumo": "insumos",
    "intermediario": "2_intermediarios",
    "resultado": "3_resultados",
}

CATEGORIA = {
    "grade": "insumo",
    "ponte": "insumo",
    "rede_caminhada": "insumo",
    "overpass": "insumo",
    "demanda": "intermediario",
    "candidatos": "intermediario",
    "elegibilidade": "intermediario",
    "selecao": "intermediario",
    "entregadores": "intermediario",
    "alcance": "intermediario",
    "curva_cobertura": "intermediario",
    "potencial": "intermediario",
    "exposicao": "intermediario",
}


@dataclass(frozen=True)
class Config:
    cidade: dict
    metas: dict
    pesos: dict
    sentido: dict
    vulnerabilidade: dict
    filtros: dict
    tipologia: dict
    entregadores: dict
    resfriamento: dict
    equipamentos: dict
    densidade: dict
    arborizacao: dict
    exposicao: dict
    fontes: dict
    sources_dir: Path
    outputs_dir: Path
    # Linhas da aba "fontes" do dicionário de dados: uso, base, produtor,
    # período e o que entrou (ADR-0041). Só documentação; nada lê daqui.
    documentacao_fontes: list = field(default_factory=list)

    @property
    def slug(self) -> str:
        return self.cidade["slug"]

    @property
    def crs(self) -> str:
        return self.cidade["crs"]

    @property
    def cd_mun(self) -> str:
        return self.cidade["cd_mun"]

    @property
    def h3_res(self) -> int:
        return self.cidade["h3_res"]

    @property
    def out_dir(self) -> Path:
        """Saídas do cálculo. Nada é escrito na pasta de entradas."""
        p = self.outputs_dir
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def cenario(self) -> str | None:
        return self.metas.get("cenario")

    @property
    def cenario_dir(self) -> Path:
        """Raiz das saídas do cenário (`dados/saidas/<cenário>/`).

        Cada versão entregue é um cenário com pasta própria, para não
        sobrescrever o cálculo anterior. Sem cenário, cai na pasta da cidade.
        """
        if not self.cenario:
            return self.out_dir
        p = self.out_dir / self.cenario
        p.mkdir(parents=True, exist_ok=True)
        return p

    def raw(self, chave: str) -> Path:
        """Resolve uma entrada de `fontes` para caminho absoluto."""
        return self.sources_dir / self.fontes[chave]

    def pbh(self, chave: str) -> Path:
        return self.sources_dir / self.fontes["pbh_dir"] / self.fontes["pbh"][chave]

    def gclim(self, chave: str) -> Path:
        """Bases internas da PBH recebidas da GCLIM (`fontes.recebidos_gclim`)."""
        return self.sources_dir / self.fontes["recebidos_gclim"][chave]

    def caminho(self, nome: str, extensao: str = ".parquet") -> Path:
        """Caminho de um arquivo, na subpasta da sua categoria.

        Insumo é o que foi cacheado de fonte externa, intermediário é passo do
        cálculo e resultado é entregável. Os insumos não mudam entre versões e
        ficam em `dados/saidas/insumos/`, compartilhados; o resto vai para o cenário.
        """
        categoria = CATEGORIA.get(nome, "resultado")
        raiz = self.out_dir if categoria == "insumo" else self.cenario_dir
        pasta = raiz / PASTAS[categoria]
        pasta.mkdir(parents=True, exist_ok=True)
        return pasta / f"{nome}{extensao}"

    def etapa(self, nome: str) -> Path:
        """Caminho do parquet de uma etapa do pipeline."""
        return self.caminho(nome)


def carregar(slug: str) -> Config:
    local = {"sources_dir": RAIZ / "dados" / "entradas", "outputs_dir": RAIZ / "dados" / "saidas"}
    arquivo_local = RAIZ / "config" / "config.local.json"
    if arquivo_local.exists():
        local.update(json.loads(arquivo_local.read_text(encoding="utf-8")))
    cidade = json.loads((RAIZ / "config" / f"{slug}.json").read_text(encoding="utf-8"))

    soma = sum(cidade["pesos"].values())
    if abs(soma - 1.0) > 1e-9:
        raise ValueError(f"os pesos de {slug} somam {soma}, deveriam somar 1,0")

    return Config(
        sources_dir=Path(local["sources_dir"]),
        outputs_dir=Path(local["outputs_dir"]),
        documentacao_fontes=cidade.get("documentacao_fontes", []),
        **{k: cidade[k] for k in (
            "cidade", "metas", "pesos", "sentido", "vulnerabilidade",
            "filtros", "tipologia", "entregadores", "fontes",
            "resfriamento", "equipamentos", "densidade", "arborizacao", "exposicao",
        )},
    )
