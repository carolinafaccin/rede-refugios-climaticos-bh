# ADR-0025: Limitar os equipamentos institucionais à lista da GCLIM

## Status

Accepted — 2026-10-19. Vale a partir do cenário `v3`.

## Contexto

Até a v2, o critério de equipamentos institucionais e os candidatos de origem `equipamento_institucional` usavam três camadas inteiras da PBH: rede de saúde, rede municipal de educação e proteção social básica e especial, 1.238 pontos, dos quais 588 escolas. No parecer de 16/10/2026 (item 8), a GCLIM definiu os equipamentos que devem compor a rede de refúgios institucionais, de preferência edificações próprias do município: sede da Prefeitura e sedes regionais; CRAS, CREAS, Centro Pop, Centro Dia, centros de referência da pessoa idosa e das juventudes, centro especializado de atendimento à mulher, Casa de Acolhimento LGBT e conselhos tutelares; CREAR; centros de saúde, centros de especialidades, serviços de saúde mental, UPA e zoonoses; equipamentos culturais, bibliotecas, ginásios e Centro de Atendimento ao Turista. Na reunião de 14/10 a GCLIM já tinha dito que prefere não levar refúgio para a frente das escolas.

## Decisão

As camadas e os filtros ficam em `equipamentos.camadas`, uma regra por camada (camada, área da tabela da GCLIM, coluna e valores aceitos ou excluídos). Com os dados abertos de 2026-10-19 a lista tem 349 equipamentos: 10 de administração, 62 de assistência social e direitos, 1 CREAR, 208 de saúde e 68 de cultura, esporte e turismo. Escola sai.

Em saúde entram centro de saúde (inclusive PPP), centros de especialidades médicas e odontológicas, centro de referência em saúde mental, urgência psiquiátrica noturna, centro de convivência, UPA e centro de controle de zoonoses. Residência terapêutica fica de fora, porque é moradia. Em esporte entram só os 8 ginásios.

## Alternativas consideradas

- **Camadas inteiras (anterior)**: incluía escolas, academias da cidade, laboratórios e unidades de acolhimento, que não estão na lista.
- **Lista da GCLIM, com filtro por categoria (escolhida)**: é o que a prefeitura pediu e o que ela de fato pode adaptar.
- **Lista da GCLIM só com imóveis próprios**: seria a leitura estrita do parecer, mas nenhuma base aberta informa se o imóvel é próprio ou alugado.

## Consequências

- Positivas: os refúgios institucionais propostos passam a ser equipamentos que a GCLIM reconhece como parte da rede, e o GeoPackage traz a coluna `area` para conferência.
- Negativas / trade-offs: Centro Pop e Centro Dia não aparecem em nenhuma camada aberta, e a camada de CREAR tem um único ponto. A condição de imóvel próprio não é verificada. O critério de equipamentos (peso 0,05) fica mais esparso.
- Confiança: Alta quanto à lista; Média quanto à completude das camadas abertas.

## Referências

- `src/indicadores/equipamentos.py`, `config/cidades/belo_horizonte.json`
