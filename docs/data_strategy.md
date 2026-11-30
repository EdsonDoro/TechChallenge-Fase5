# Estratégia de dados e definição do alvo

## Pergunta de negócio

É possível estimar o INDE de um estudante no ano seguinte usando somente informações disponíveis no ano de referência, para apoiar o planejamento de acompanhamento educacional?

## Unidade analítica

Uma linha representa um estudante identificado pelo RA em uma transição de ano (por exemplo, 2022 → 2023). O RA é usado somente para pareamento e não é uma variável preditora.

## Alvo

`INDE_futuro`: INDE registrado na aba do ano seguinte. O conjunto de features é extraído exclusivamente da aba do ano de referência.

## Preditores candidatos

Indicadores disponíveis no ano de referência (IAN, IDA, IEG, IAA, IPS, IPP, IPV, ITP, OE), INDE atual, idade, fase, ano de ingresso e notas de Matemática, Português e Inglês quando disponíveis. Campos ausentes permanecem ausentes; não são preenchidos com zero nesta etapa.

Nome, RA, recomendações, avaliadores, destaques e pedra/conceito são excluídos dos preditores. Variáveis do ano futuro não entram no conjunto de entrada.

## Cuidados metodológicos

- A estrutura das fases foi alterada em 2025; comparações entre anos precisam considerar a tabela de equivalência PEDE 2024 × 2025.
- A Fase 11 (Casa Mágica) tem metodologia própria: ITP e OE substituem IPP e IPV, e IAN não compõe o INDE dessa fase.
- O documento PEDE descreve fórmulas de composição do INDE. Prever o INDE do mesmo ano a partir dos indicadores daquele ano seria reconstruir uma fórmula, não uma previsão.
- A modelagem deve comparar um baseline (por exemplo, INDE atual como previsão do próximo ano) com modelos supervisionados.
- A avaliação deve respeitar o tempo. A transição 2024 → 2025 deve permanecer como teste final, sem participar do ajuste de hiperparâmetros.
- Há dependência entre observações do mesmo estudante em anos diferentes. A avaliação deve explicitar essa limitação e incluir análise complementar agrupada por RA quando viável.
- Não interpretar a previsão como diagnóstico individual nem como decisão automática. Uso deve ser de apoio, com revisão humana.

## Limitações conhecidas

Os indicadores e sua disponibilidade variam por fase e ano. A ausência de um indicador pode significar que ele não se aplica àquela fase, e não necessariamente falha de coleta. A análise de missingness precisa distinguir essas situações antes da imputação.
