# ADR-0012: Construir a ponte entre célula e setor por sobreposição geométrica

## Status

Accepted — 2026-09-21

## Contexto

O Censo 2022 é publicado por setor censitário e o índice é calculado em
hexágonos H3. É preciso uma ponte entre os dois, com pesos para a interpolação
dasimétrica.

O catálogo bruto traz `h3/br_h3_res9.parquet`, que já associa célula, setor,
contagem de domicílios e um peso. Usá-lo pronto seria o caminho mais curto.

Ao conferir contra o dado real, porém, esse arquivo tem uma linha por célula,
com o setor dominante de cada uma. Todo setor que não é dominante em nenhuma
célula desaparece. Em Belo Horizonte os setores são menores que os hexágonos,
com cerca de 0,064 km² contra 0,113 km², e o resultado é que a ponte traz 1.958
setores contra os 5.137 do Censo. A população interpolada por ela deu 978.499
pessoas contra as 2.314.600 do Censo, sem gerar erro nenhum.

## Decisão

A ponte é construída por sobreposição geométrica entre a grade H3 e a malha de
setores censitários do IBGE, dentro do município.

A grade sai da malha municipal do IBGE pelo código do município, e não de uma
lista pronta de células, o que dá 2.922 células cobrindo os 331,2 km² do
município. Os domicílios por célula vêm do CNEFE, em
`h3/t0/chunks_uf_cnefe_domicilios/`, e somam os mesmos 1.027.429 do arquivo
original.

Cada pedaço da sobreposição recebe o número esperado de domicílios, calculado
pela fração de área do pedaço na célula multiplicada pelos domicílios da
célula. É isso que torna a interpolação dasimétrica e não apenas proporcional à
área. Desse número saem os dois pesos. O peso que soma 1,0 por setor reparte
contagens, e o número esperado de domicílios pondera médias e percentuais.
Setor sem nenhum domicílio registrado cai para peso por área, para não sumir.

## Alternativas consideradas

- **Usar `br_h3_res9.parquet` pronto**: mais barato, e perde 62% dos setores e
  58% da população em Belo Horizonte, em silêncio.
- **Sobreposição com peso só por área**: simples e defensável nesta escala, já
  que o setor é a unidade censitária mais fina, mas ignora a informação de onde
  os domicílios efetivamente estão, que o CNEFE dá de graça.
- **Sobreposição com pesos do CNEFE (escolhida)**: é a interpolação dasimétrica
  que a metodologia pede, com custo de uma sobreposição e um join.

## Consequências

- Positivas: a população interpolada reconstrói o total do Censo; a grade cobre
  o município inteiro; o módulo funciona em município cujos setores sejam
  maiores ou menores que a célula.
- Negativas / trade-offs: depende de ler a malha nacional de setores, com
  472.780 feições, o que é lento; a ponte é cacheada em parquet para não
  repetir. Dentro da célula os domicílios são supostos uniformes, que é a
  hipótese padrão sem uma máscara de área construída.
- Confiança: Alta — a conservação do total do Censo é verificável e está nos
  testes.

## Referências

- `src/malha.py`, funções `grade`, `ponte`, `interpolar_extensiva` e `interpolar_intensiva`
- `tests/test_malha.py`
