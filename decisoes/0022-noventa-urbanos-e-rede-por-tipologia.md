# ADR-0022: Separar os 90 refúgios urbanos dos verdes e institucionais (cenário de teste)

## Status

Proposed — 2026-09-30. Vale só para a branch `90refugiosurbanos`, como cálculo de teste.

## Contexto

O ADR-0018 selecionou 90 áreas de qualquer tipologia por máxima cobertura. A prefeitura esclareceu que a meta de 90 se refere só a refúgios urbanos, que são os que precisam ser construídos. Parques, praças e equipamentos públicos já existem e podem ser adaptados sem entrar na conta dos 90. A prefeitura quer saber também quantos refúgios urbanos a mais seriam necessários, e onde, para que 80% da população fique a até 800 m de caminhada de algum refúgio.

## Decisão

A seleção passa a ter três fases, todas gulosas por ganho de população coberta a até 800 m de percurso real.

1. Os 90 refúgios urbanos da meta, escolhidos só entre candidatos de tipologia Urbano.
2. Os refúgios verdes e institucionais, até a cobertura chegar a 80%. Nenhum pode ficar a menos de 600 m de percurso de outro refúgio já escolhido, que é o critério de redundância. A fase para na meta porque a prefeitura não vai implantar refúgio em todo parque, praça e equipamento.
3. Os refúgios urbanos complementares, nos vazios que sobraram, até a cobertura chegar a 80% ou não haver mais candidato que acrescente população.

Uma quarta fase continua a segunda até não caber mais nenhum verde ou institucional. Ela não entra na rede proposta e fica em `potencial.parquet` e na camada `potencial` do GeoPackage, só para dizer quantos mais caberiam e até onde a cobertura iria.

O espaçamento mínimo de 600 m vale em todas as fases. A tipologia é atribuída a cada candidato antes da seleção, pelo mesmo critério de `atribuir_tipologia`, e cada hexágono pode contribuir com um candidato por tipologia. As saídas deste cenário vão para `outputs/<cidade>/cenarios/90refugiosurbanos/`, para não sobrescrever o cálculo original.

## Alternativas consideradas

- **Verdes e institucionais antes dos urbanos**: aproveitaria primeiro o que já existe e mandaria os 90 urbanos para os vazios. Não foi escolhida porque a meta de 90 urbanos é o compromisso já assumido e deveria sair igual à do cálculo por cobertura, só que restrita a urbanos. Vale testar como variação.
- **Urbanos, depois verdes e institucionais, depois urbanos complementares (escolhida)**: separa o que se constrói do que se adapta e responde diretamente à pergunta da prefeitura.
- **Sem espaçamento mínimo, como no ADR-0018**: nas fases 2 e 4 empilharia praças vizinhas que cobrem a mesma gente.

## Consequências

- Resultado: os 90 urbanos cobrem 55,8% da população, quase o mesmo que as 90 áreas do ADR-0018. Com mais 103 verdes e institucionais (57 institucionais e 46 verdes) a cobertura chega a 80,0%, e a fase 3 não acrescenta nenhum urbano. A rede proposta tem 193 refúgios, 17 deles em vila, favela ou ocupação. Se entrassem todos os verdes e institucionais que cabem, seriam mais 133, e a cobertura chegaria a 84,9%. A resposta depende de que esses 103 locais possam de fato ser adaptados.
- Dos 46 verdes, 18 vêm de ponto de ônibus ou cruzamento em hexágono de NDVI alto, e não de parque ou praça. É a regra de tipologia vigente, mas vale conferir se esses locais servem como refúgio verde.
- Positivas: o número de refúgios a construir fica separado do número a adaptar, e a pergunta sobre quantos urbanos faltam para 80% passa a ter resposta com localização.
- Negativas / trade-offs: os candidatos continuam restritos aos hexágonos dos níveis V a VII, então parques e equipamentos em áreas de prioridade mais baixa não entram. A busca gulosa pelo ganho de cobertura produz um conjunto maximal de verdes e institucionais, não necessariamente o de maior número possível. Os dois refúgios já existentes excluem candidatos a 600 m, mas não entram na conta de cobertura.
- Confiança: Média. A lógica precisa ser validada com a prefeitura, em especial a ordem das fases e a regra de redundância.

## Referências

- [ADR-0018](0018-selecao-por-cobertura-da-populacao.md), que este cenário estende
- [ADR-0008](0008-espacamento-por-percurso-real.md), de onde vem o espaçamento por percurso real
