# ADR-0006: Manter pesos, filtros e fontes em JSON, fora do código

## Status

Accepted — 2026-09-21

## Contexto

O produto precisa ser replicável para outro município sem escrever código novo,
e os pesos e filtros vão ser recalibrados junto com a GCLIM na atividade 2.2,
por pessoas que não programam.

## Decisão

Todo parâmetro fica em `config/cidades/<slug>.json`. Isso inclui pesos,
sentido de cada critério, filtros de elegibilidade, metas, CRS, código do
município, resolução da malha e caminhos relativos de cada fonte. Os caminhos
absolutos da máquina ficam em `config/config.local.json`, fora do git.

Nenhum nome de lugar, coordenada, código de município ou CRS aparece em
`src/`. Replicar para outra cidade é escrever um JSON novo.

Os módulos ficam em `src/`, um por etapa, com um manifesto de etapas em
`src/pipeline.py` e intermediários em parquet, para reexecutar uma etapa cara
sem refazer tudo.

## Alternativas consideradas

- **Constantes no topo dos módulos**: mais rápido de escrever e impossível de
  revisar com quem não lê Python.
- **YAML**: mais legível para humanos, mas acrescenta dependência para ganho
  pequeno, e o JSON já é o formato dos repositórios irmãos.
- **JSON por cidade (escolhida)**: legível, sem dependência nova, e o
  carregador já valida que os pesos somam 1,0.

## Consequências

- Positivas: a recalibração com a GCLIM é uma edição de arquivo; o diff de uma
  mudança de peso é legível; os testes verificam o JSON real da cidade.
- Negativas / trade-offs: JSON não aceita comentários, então a justificativa de
  cada parâmetro vive nos ADRs e não ao lado do valor.
- Confiança: Alta.

## Referências

- `config/cidades/belo_horizonte.json`
- `src/config.py`
