# Decomposição da variação do IPS

## Escopo
- Leitura exclusiva das abas PEDE2022, PEDE2023 e PEDE2024.
- PEDE2025 não foi carregada.
- RA é usado somente em memória para pareamento e nunca aparece nos arquivos exportados.
- Nenhum valor foi imputado, corrigido, normalizado ou removido por ser extremo.
- Fases são agrupadas sintaticamente (por exemplo, 1A/1B em FASE 1); isso não estabelece equivalência curricular.

## 1. Estatísticas por ano e fase
Composição usa todos os registros da fase; média e cobertura do IPS usam somente IPS preenchido.
| ano | fase_sintatica | n_registros | n_ips | composicao_pct | cobertura_ips_pct | ips_medio | ips_mediano | ips_desvio_padrao |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | FASE 0 | 190 | 190 | 22.093 | 100.0 | 7.0058 | 7.5 | 1.0583 |
| 2022 | FASE 1 | 192 | 192 | 22.3256 | 100.0 | 7.0844 | 7.5 | 0.8698 |
| 2022 | FASE 2 | 155 | 155 | 18.0233 | 100.0 | 6.8213 | 7.5 | 1.0634 |
| 2022 | FASE 3 | 148 | 148 | 17.2093 | 100.0 | 6.7223 | 7.5 | 1.0951 |
| 2022 | FASE 4 | 76 | 76 | 8.8372 | 100.0 | 6.6145 | 6.3 | 1.2029 |
| 2022 | FASE 5 | 60 | 60 | 6.9767 | 100.0 | 6.8633 | 7.5 | 1.1865 |
| 2022 | FASE 6 | 18 | 18 | 2.093 | 100.0 | 7.9611 | 8.1 | 1.1753 |
| 2022 | FASE 7 | 21 | 21 | 2.4419 | 100.0 | 6.5238 | 6.3 | 0.9823 |
| 2023 | ALFA | 231 | 231 | 22.7811 | 100.0 | 5.7789 | 7.52 | 2.1297 |
| 2023 | FASE 1 | 173 | 173 | 17.0611 | 100.0 | 6.1249 | 7.52 | 1.8082 |
| 2023 | FASE 2 | 200 | 200 | 19.7239 | 100.0 | 4.5256 | 5.0 | 1.99 |
| 2023 | FASE 3 | 132 | 132 | 13.0178 | 100.0 | 4.6702 | 5.0 | 2.1349 |
| 2023 | FASE 4 | 94 | 88 | 9.2702 | 93.617 | 3.7938 | 2.52 | 1.7537 |
| 2023 | FASE 5 | 65 | 65 | 6.4103 | 100.0 | 4.3465 | 5.0 | 1.5372 |
| 2023 | FASE 6 | 33 | 33 | 3.2544 | 100.0 | 5.8042 | 5.63 | 1.0993 |
| 2023 | FASE 7 | 23 | 23 | 2.2682 | 100.0 | 4.9613 | 5.0 | 2.0709 |
| 2023 | FASE 8 | 63 | 0 | 6.213 | 0.0 | nan | nan | nan |
| 2024 | ALFA | 196 | 196 | 16.955 | 100.0 | 6.2594 | 7.51 | 1.9944 |
| 2024 | FASE 1 | 185 | 185 | 16.0035 | 100.0 | 6.9688 | 7.51 | 0.8499 |
| 2024 | FASE 2 | 185 | 185 | 16.0035 | 100.0 | 6.9648 | 7.51 | 0.9884 |
| 2024 | FASE 3 | 211 | 211 | 18.2526 | 100.0 | 7.1704 | 7.51 | 1.8513 |
| 2024 | FASE 4 | 115 | 115 | 9.9481 | 100.0 | 6.6558 | 6.26 | 1.0084 |
| 2024 | FASE 5 | 100 | 100 | 8.6505 | 100.0 | 6.7408 | 6.26 | 0.7995 |
| 2024 | FASE 6 | 25 | 25 | 2.1626 | 100.0 | 6.86 | 7.51 | 0.7963 |
| 2024 | FASE 7 | 37 | 37 | 3.2007 | 100.0 | 7.2963 | 6.885 | 1.0134 |
| 2024 | FASE 8 | 64 | 0 | 5.5363 | 0.0 | nan | nan | nan |
| 2024 | FASE 9 | 38 | 0 | 3.2872 | 0.0 | nan | nan | nan |

## 2. Decomposição agregada: composição versus variação dentro das fases
A decomposição de Kitagawa simétrica é calculada sobre as fases sintáticas presentes nos dois anos e usa, como pesos, a participação de cada fase entre os registros com IPS observado. O componente de composição mede a parcela associada à mudança desses pesos; o componente dentro das fases mede a parcela associada à mudança das médias de IPS em cada fase. A soma dos dois componentes reproduz a diferença entre as médias ponderadas restritas às fases comuns. Fases não comuns ficam fora desta decomposição e são reportadas implicitamente pelo número de fases comuns.
| ano_origem | ano_destino | fases_comuns | ips_observados_origem_fases_comuns | ips_observados_destino_fases_comuns | media_ponderada_origem_fases_comuns | media_ponderada_destino_fases_comuns | delta_total_fases_comuns | componente_composicao | componente_dentro_fases | soma_componentes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 2023 | 7 | 670 | 714 | 6.8764 | 4.9064 | -1.97 | -0.0233 | -1.9467 | -1.97 |
| 2023 | 2024 | 8 | 945 | 1054 | 5.1197 | 6.8297 | 1.71 | -0.0275 | 1.7375 | 1.71 |

## 3. Contribuições por fase
Valores positivos elevam a média agregada do ano destino em relação à origem; valores negativos reduzem. São contribuições descritivas, não efeitos causais.
| ano_origem | ano_destino | fase_sintatica | n_ips_origem | n_ips_destino | peso_origem_pct | peso_destino_pct | media_ips_origem | media_ips_destino | delta_media_fase | contrib_composicao | contrib_dentro_fase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 2023 | FASE 1 | 192 | 173 | 28.6567 | 24.2297 | 7.0844 | 6.1249 | -0.9595 | -0.2924 | -0.2537 |
| 2022 | 2023 | FASE 2 | 155 | 200 | 23.1343 | 28.0112 | 6.8213 | 4.5256 | -2.2957 | 0.2767 | -0.5871 |
| 2022 | 2023 | FASE 3 | 148 | 132 | 22.0896 | 18.4874 | 6.7223 | 4.6702 | -2.0521 | -0.2052 | -0.4163 |
| 2022 | 2023 | FASE 4 | 76 | 88 | 11.3433 | 12.3249 | 6.6145 | 3.7938 | -2.8207 | 0.0511 | -0.3338 |
| 2022 | 2023 | FASE 5 | 60 | 65 | 8.9552 | 9.1036 | 6.8633 | 4.3465 | -2.5169 | 0.0083 | -0.2273 |
| 2022 | 2023 | FASE 6 | 18 | 33 | 2.6866 | 4.6218 | 7.9611 | 5.8042 | -2.1569 | 0.1332 | -0.0788 |
| 2022 | 2023 | FASE 7 | 21 | 23 | 3.1343 | 3.2213 | 6.5238 | 4.9613 | -1.5625 | 0.005 | -0.0497 |
| 2023 | 2024 | ALFA | 231 | 196 | 24.4444 | 18.5958 | 5.7789 | 6.2594 | 0.4805 | -0.352 | 0.1034 |
| 2023 | 2024 | FASE 1 | 173 | 185 | 18.3069 | 17.5522 | 6.1249 | 6.9688 | 0.8439 | -0.0494 | 0.1513 |
| 2023 | 2024 | FASE 2 | 200 | 185 | 21.164 | 17.5522 | 4.5256 | 6.9648 | 2.4392 | -0.2075 | 0.4722 |
| 2023 | 2024 | FASE 3 | 132 | 211 | 13.9683 | 20.019 | 4.6702 | 7.1704 | 2.5002 | 0.3582 | 0.4249 |
| 2023 | 2024 | FASE 4 | 88 | 115 | 9.3122 | 10.9108 | 3.7938 | 6.6558 | 2.8621 | 0.0835 | 0.2894 |
| 2023 | 2024 | FASE 5 | 65 | 100 | 6.8783 | 9.4877 | 4.3465 | 6.7408 | 2.3944 | 0.1447 | 0.1959 |
| 2023 | 2024 | FASE 6 | 33 | 25 | 3.4921 | 2.3719 | 5.8042 | 6.86 | 1.0558 | -0.0709 | 0.031 |
| 2023 | 2024 | FASE 7 | 23 | 37 | 2.4339 | 3.5104 | 4.9613 | 7.2963 | 2.335 | 0.066 | 0.0694 |

## 4. Pareamento dos mesmos estudantes por fase de origem
O pareamento exige RA único e IPS preenchido nos dois anos. A fase usada para estratificar é a fase sintática do ano de origem. O pareamento é uma análise complementar: não deve ser confundido com a decomposição agregada, pois a amostra pareada é um subconjunto.

**Nota sobre a população analisada:** a decomposição agregada considera apenas fases sintaticamente comuns entre os anos comparados. Na transição 2022→2023, a FASE 0 de 2022 não é equiparada à categoria ALFA de 2023 e, por isso, não integra a decomposição. A análise pareada por estudante utiliza os registros com IPS preenchido nos dois anos e pode incluir estudantes originários da FASE 0. Portanto, os tamanhos e as médias das duas análises não devem ser interpretados como se representassem a mesma população.
| ano_origem | ano_destino | n_pares_ips_completos |
| --- | --- | --- |
| 2022 | 2023 | 577 |
| 2023 | 2024 | 689 |

| ano_origem | ano_destino | fase_origem_sintatica | n_pares | ips_medio_origem | ips_medio_destino | delta_medio_pareado | delta_mediano_pareado | pct_aumentou | pct_reduziu | pct_sem_mudanca |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 2023 | FASE 0 | 148 | 6.9716 | 5.7493 | -1.2224 | -0.58 | 46.6216 | 53.3784 | 0.0 |
| 2022 | 2023 | FASE 1 | 142 | 7.0472 | 5.0613 | -1.9858 | -1.88 | 32.3944 | 66.1972 | 1.4085 |
| 2022 | 2023 | FASE 2 | 112 | 6.8268 | 4.5202 | -2.3066 | -2.48 | 25.0 | 73.2143 | 1.7857 |
| 2022 | 2023 | FASE 3 | 82 | 6.6976 | 4.2233 | -2.4743 | -2.49 | 21.9512 | 76.8293 | 1.2195 |
| 2022 | 2023 | FASE 4 | 49 | 6.5571 | 4.1947 | -2.3624 | -2.5 | 8.1633 | 91.8367 | 0.0 |
| 2022 | 2023 | FASE 5 | 38 | 6.7737 | 5.3079 | -1.4658 | -1.24 | 31.5789 | 65.7895 | 2.6316 |
| 2022 | 2023 | FASE 6 | 5 | 8.26 | 6.644 | -1.616 | -1.21 | 40.0 | 60.0 | 0.0 |
| 2022 | 2023 | FASE 7 | 1 | 7.5 | 5.63 | -1.87 | -1.87 | 0.0 | 100.0 | 0.0 |
| 2023 | 2024 | ALFA | 174 | 5.7478 | 6.4497 | 0.7019 | -0.01 | 40.8046 | 59.1954 | 0.0 |
| 2023 | 2024 | FASE 1 | 138 | 6.0792 | 6.8564 | 0.7772 | -0.01 | 43.4783 | 56.5217 | 0.0 |
| 2023 | 2024 | FASE 2 | 153 | 4.53 | 6.9403 | 2.4103 | 2.49 | 71.8954 | 28.1046 | 0.0 |
| 2023 | 2024 | FASE 3 | 94 | 4.829 | 6.8239 | 1.9949 | 2.51 | 69.1489 | 28.7234 | 2.1277 |
| 2023 | 2024 | FASE 4 | 64 | 3.8639 | 6.5425 | 2.6786 | 3.7362 | 87.5 | 12.5 | 0.0 |
| 2023 | 2024 | FASE 5 | 41 | 4.2627 | 6.4728 | 2.2101 | 2.51 | 95.122 | 4.878 | 0.0 |
| 2023 | 2024 | FASE 6 | 14 | 6.215 | 8.1307 | 1.9157 | 1.565 | 92.8571 | 7.1429 | 0.0 |
| 2023 | 2024 | FASE 7 | 11 | 3.9964 | 6.855 | 2.8586 | 4.05 | 72.7273 | 27.2727 | 0.0 |

## 5. Valores de IPS mais frequentes
O percentual tem como denominador somente os IPS preenchidos no respectivo ano, não o total de registros.
| ano | valor_ips | n | pct_ips_preenchido | n_ips_preenchido_ano |
| --- | --- | --- | --- | --- |
| 2022 | 7.5 | 501 | 58.2558 | 860 |
| 2022 | 5.6 | 103 | 11.9767 | 860 |
| 2022 | 5.0 | 87 | 10.1163 | 860 |
| 2022 | 6.9 | 50 | 5.814 | 860 |
| 2022 | 6.3 | 45 | 5.2326 | 860 |
| 2022 | 8.1 | 32 | 3.7209 | 860 |
| 2022 | 4.4 | 19 | 2.2093 | 860 |
| 2022 | 8.8 | 12 | 1.3953 | 860 |
| 2022 | 9.4 | 7 | 0.814 | 860 |
| 2022 | 10.0 | 2 | 0.2326 | 860 |
| 2022 | 3.8 | 1 | 0.1163 | 860 |
| 2022 | 2.5 | 1 | 0.1163 | 860 |
| 2023 | 7.52 | 291 | 30.7937 | 945 |
| 2023 | 2.52 | 265 | 28.0423 | 945 |
| 2023 | 5.0 | 101 | 10.6878 | 945 |
| 2023 | 3.77 | 78 | 8.254 | 945 |
| 2023 | 6.27 | 38 | 4.0212 | 945 |
| 2023 | 3.14 | 36 | 3.8095 | 945 |
| 2023 | 6.89 | 34 | 3.5979 | 945 |
| 2023 | 6.26 | 26 | 2.7513 | 945 |
| 2023 | 5.63 | 24 | 2.5397 | 945 |
| 2023 | 5.02 | 19 | 2.0106 | 945 |
| 2023 | 4.39 | 10 | 1.0582 | 945 |
| 2023 | 8.76 | 6 | 0.6349 | 945 |
| 2023 | 5.64 | 4 | 0.4233 | 945 |
| 2023 | 4.38 | 3 | 0.3175 | 945 |
| 2023 | 8.14 | 3 | 0.3175 | 945 |
| 2023 | 3.76 | 2 | 0.2116 | 945 |
| 2023 | 8.13 | 1 | 0.1058 | 945 |
| 2023 | 9.38 | 1 | 0.1058 | 945 |
| 2023 | 10.0 | 1 | 0.1058 | 945 |
| 2023 | 7.51 | 1 | 0.1058 | 945 |
| 2024 | 7.51 | 523 | 49.6205 | 1054 |
| 2024 | 6.26 | 148 | 14.0417 | 1054 |
| 2024 | 2.51 | 58 | 5.5028 | 1054 |
| 2024 | 5.635 | 42 | 3.9848 | 1054 |
| 2024 | 6.885 | 37 | 3.5104 | 1054 |
| 2024 | 8.13 | 34 | 3.2258 | 1054 |
| 2024 | 8.135 | 22 | 2.0873 | 1054 |
| 2024 | 5.63 | 19 | 1.8027 | 1054 |
| 2024 | 6.255 | 18 | 1.7078 | 1054 |
| 2024 | 6.88 | 15 | 1.4231 | 1054 |
| 2024 | 9.38 | 15 | 1.4231 | 1054 |
| 2024 | 8.755 | 15 | 1.4231 | 1054 |
| 2024 | 5.625 | 12 | 1.1385 | 1054 |
| 2024 | 5.005 | 11 | 1.0436 | 1054 |
| 2024 | 5.01 | 9 | 0.8539 | 1054 |
| 2024 | 4.38 | 7 | 0.6641 | 1054 |
| 2024 | 8.76 | 7 | 0.6641 | 1054 |
| 2024 | 3.76 | 6 | 0.5693 | 1054 |
| 2024 | 3.755 | 6 | 0.5693 | 1054 |
| 2024 | 10.0 | 5 | 0.4744 | 1054 |

## 6. Limitações e interpretação
A decomposição quantifica contabilmente a mudança entre médias observadas, mas não identifica por que a distribuição ou os valores mudaram. Alterações podem decorrer de composição, cálculo, instrumento, codificação, coleta ou consolidação; estes resultados não distinguem tais causas. A análise pareada reduz a influência da troca de indivíduos, mas continua sujeita a mudanças de fase, cobertura e regras de mensuração.

Não concluir mudança de fórmula ou escala sem documentação. Não tratar zero como ausência. Não equiparar fases por código além do agrupamento sintático explicitado. Não usar este diagnóstico para corrigir IPS ou alterar os preditores/modelo sem validação adicional.
