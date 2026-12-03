# Relatório Executivo

**Escopo:** 14 hotéis fictícios de Port Alder, 2027–2028. Valores em dólares dos EUA. Dados sintéticos.

## 1. Desempenho dos hotéis

O conjunto gerou receita de quartos de **US$ 202.759.645** em 2027–2028. A ocupação ponderada foi **70,71%**, o ADR ponderado foi **US$ 223,79** e o RevPAR foi **US$ 158,25**.

O Marisol Bay Resort, o Seabright Grand e o Alder & Quay Hotel foram os três maiores em receita de quartos nos dois anos. Receita absoluta, no entanto, não mede desempenho relativo: hotéis têm capacidades e tiers diferentes.

O RGI compara RevPAR com o grupo de concorrentes: 100 representa par. Na média diária do período, The Lantern House ficou em aproximadamente 138, Northgate Inn em 117 e The Foxglove em 76. O primeiro e o segundo ficaram acima do par em RevPAR; The Foxglove ficou abaixo.

Para detalhar o posicionamento, o mapa usa a média diária de dois índices no período: **MPI** para ocupação e **ARI** para diária. Em ambos, 100 representa o resultado do grupo de comparação. Um hotel pode ter um ADR em dólares alto por pertencer a uma categoria mais cara; por isso, para comparar seu preço com concorrentes, o ARI é mais apropriado do que comparar ADRs de categorias diferentes.

- **Acima do par em ocupação (MPI > 100):** Northgate Inn (105,3), The Wren Rooms (102,1), Marisol Bay Resort (101,3), Kestrel Park Hotel (100,9), Paloma Court Hotel (100,7), Alder & Quay Hotel (101,1) e Harborlight Suites (103,0). Os demais ficaram abaixo de 100.
- **Acima do par em diária (ARI > 100):** The Lantern House (138,3), Northgate Inn (111,5), Marisol Bay Resort (110,7), Alder & Quay Hotel (102,6) e Harborlight Suites (113,0). Os demais ficaram abaixo de 100.

**Leitura dos quadrantes (ARI; MPI):**

- **Acima do par nos dois índices — tarifa acima e ocupação acima:** Northgate Inn, Marisol Bay Resort, Alder & Quay Hotel e Harborlight Suites.
- **Tarifa acima e ocupação ligeiramente abaixo do par:** The Lantern House (ARI 138,3; MPI 99,9). Sua ocupação ficou praticamente no par, não muito abaixo.
- **Tarifa abaixo e ocupação acima do par:** The Wren Rooms, Kestrel Park Hotel e Paloma Court Hotel.
- **Abaixo do par nos dois índices:** The Foxglove, Ridgeline Motor Inn, The Copper Meridian, Cedar & Salt Hotel, Seabright Grand e Willowmere Lodge.

Esses quadrantes descrevem o posicionamento relativo médio no período, não provam que o preço causou a ocupação observada. Os índices comparam cada hotel ao seu grupo de concorrentes; não se deve concluir que hotéis de categorias diferentes cobram preços absolutos equivalentes.

## 2. Decisões de preço

Na análise observacional, o resultado “melhor” na semana seguinte ocorreu em aproximadamente:

- Aumentar: **38,3%**
- Manter: **37,6%**
- Reduzir: **42,9%**

Reduzir teve a maior proporção observada, mas a diferença não demonstra que reduzir causou melhora. O dataset não simula o contrafactual — o resultado que teria ocorrido sem a decisão.

## 3. Avaliações e resultado financeiro

A média geral das avaliações foi **3,31 estrelas**. Aproximadamente **29,2%** das avaliações foram 1 ou 2 estrelas.

A correlação entre nota média semanal e receita semanal foi aproximadamente **0,17** no conjunto. Dentro de cada tier, ficou próxima de zero (aproximadamente -0,10 a 0,05). Assim, uma relação global fraca pode refletir diferenças entre categorias e não uma influência direta da nota sobre a receita.

Em noites com evento, a ocupação média foi 80,2%, contra 70,3% sem evento; o ADR médio foi US$ 246,24, contra US$ 204,40. Isso descreve associação nos dados simulados, não um efeito causal isolado do evento.

## Limitações

- Dados sintéticos da cidade fictícia de Port Alder.
- Apenas dois anos completos.
- Não é possível transformar associação em causalidade.
- Extrapolações para 2029 são frágeis e não incluem inflação ou choques externos.
- Eventos, decisões e avaliações são observações históricas, não resultados experimentais.

## Recomendações

1. Rever preços dos hotéis que ficam abaixo do par de ocupação e RevPAR.
2. Priorizar recuperação em hotéis com concentração elevada de avaliações negativas.
3. Testar mudanças de preço em ciclos controlados antes de concluir sobre causalidade.
