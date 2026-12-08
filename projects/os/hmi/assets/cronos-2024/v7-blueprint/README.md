# Cronos v7 · blueprint e espelho em X

Experimento pedido pelo proprietário em 08/12/2026. Modelar só a metade X+ do carro, com o modificador Mirror em X e clipping ligado. As referências ortográficas de frente, lado e topo vêm de um blueprint, na escala das cotas que ele oferece. O trabalho tem cinco etapas, nesta ordem:

1. rodas e entre-eixos;
2. silhueta lateral;
3. vista de topo;
4. vista frontal;
5. detalhes.

Ao fim de cada etapa, renderizo as vistas ortográficas de frente, lado e topo, comparo com o blueprint e listo as diferenças em centímetros. **Se alguma diferença passar de 2 cm, o trabalho não avança.**

O [AGENTS.md](../AGENTS.md) da pasta atribui `modelar.py` e o mestre ao Codex. Por isso o experimento fica nesta pasta e não altera `modelar.py`, os mestres nem os arquivos de entrega. Também não altera a sessão aberta do Blender, que em 08/12/2026 tinha 18 cenas não salvas. Tudo roda no Blender 4.5.17 LTS em segundo plano.

**PAUSADO em 08/12/2026 por decisão do proprietário: o mestre v5 da revisão 38 é o modelo oficial do Cronos OS até a próxima atualização ([DECISIONS](../../../../../../docs/DECISIONS.md#modelo-do-cronos-2024-em-uso-mestre-v5-revisão-38-oficial-para-o-cronos-os-com-o-v7-pausado-em-08122026)).** O v7 não foi descartado; a retomada abaixo vale quando o proprietário reabrir o experimento.

**Estado em 08/12/2026: etapas 1 a 4 APROVADAS, com maior diferença de 1,8 cm. Etapa 5, os detalhes, REPROVADA só nas quinas: lanternas (até 11,5 cm) e farol visto de cima (até 35,6 cm) ([V7-08](#v7-08--08122026--etapa-5-casco-corrigido-pela-d-03-a)).** O proprietário decidiu a [D-03](../../../../../../docs/DECISIONS.md#pendente-zonas-de-material-fora-da-vista-de-origem-na-etapa-5-do-cronos-v7-d-03-aberta-em-08122026) pela alternativa (a), corrigir o casco. Com os cortes da cabine, para-brisa, vigia e janelas passam em todas as vistas. Rodas, retrovisores, antena, caixas de roda e silhuetas passam, com até 2,0 cm. Primeiro, a etapa 1 foi reprovada por 3,1 cm ([V7-02](#v7-02--08122026--etapa-1-rodas-e-entre-eixos)). Depois, o proprietário escolheu a regra (a) da decisão [D-02](../../../../../../docs/DECISIONS.md#pendente-rodas-do-blueprint-na-etapa-1-do-cronos-v7-d-02-aberta-em-08122026) e a etapa foi refeita ([V7-03](#v7-03--08122026--etapa-1-refeita-pela-regra-a-da-d-02)).

## V7-01 · 08/12/2026 · Blueprint e calibração

**Evidência:** CONFIRMADO para as medidas da imagem. **Trabalho:** CONCLUÍDO. **Escopo:** APROVADO como referência do experimento.

**Fonte.** É a prévia pública, com marca d'água, do desenho vetorial "Fiat Cronos Drive Plus" (2023 em diante) do the-blueprints.com. A imagem tem 1280 × 906 px e SHA-256 `dd0f1ce1c5eb38629a6862bdad55595312c0e2ea0621f43e2c78ae5583d1dc5d`. Baixei em 08/12/2026 para `referencias/blueprints/`, uma pasta fora do Git. O arquivo vetorial custa US$ 25 e não foi comprado. O desenho traz lado, frente, topo e traseira, com as cotas 4364, 2521, 1724 e 1516 mm. A grade com o letreiro FIAT é a do facelift MY2023, a mesma do MY2024 brasileiro, segundo o [acervo](../REFERENCIAS.md#atenção-à-geração-do-carro). As rodas de liga e os faróis de neblina são da versão desenhada, não do carro do projeto. [Página do desenho](https://the-blueprints.com/vectordrawings/show/28390/fiat_cronos_drive_plus)

**Escalas.** `blueprint.py` encontra as pontas das setas das cotas com precisão de subpixel, pela travessia de meia intensidade:

| Cota | Comprimento na imagem | mm/px |
|---|---:|---:|
| Comprimento 4364 (vista lateral) | 751,52 px | 5,8069 |
| Entre-eixos 2521 (vista lateral) | 434,24 px | 5,8056 |
| Largura 1724 (vista frontal) | 291,47 px | 5,9148 |
| Altura 1516 (vista frontal) | 265,90 px | 5,7013 |

**Achado: o desenho não tem escala única.** No perfil, comprimento e entre-eixos concordam a 0,02%. Na vista frontal, largura e altura diferem 3,7% entre si. Com uma escala única de 5,807 mm/px, o desenho daria 1.693 mm de largura e 1.544 mm de altura. A ficha do Drive 1.3 MT dá 1.726 e 1.511 mm, uma diferença de −3,3 e +3,3 cm.

**Decisão de método:** escala por eixo, como pedido ("nas escalas da medida que oferecidas"). Comprimento e entre-eixos usam 5,8069 mm/px, a largura usa 5,9148 e a altura 5,7013. As alternativas eram duas:

- escala única, que deixa largura e altura 3,3 cm fora da ficha;
- escala tirada das rodas desenhadas, que deixa o comprimento 4,4 cm curto.

Com a escala por eixo, as vistas concordam entre si dentro de 1 cm:

| Medida no desenho | Valor | Referência |
|---|---:|---|
| Comprimento no perfil e no topo | 4.366,8 e 4.372,6 mm | 4.364 mm |
| Altura no perfil, na frente e na traseira | 1.516,9, 1.511,2 e 1.522,2 mm | 1.516 mm (desenho) e 1.511 mm (ficha) |
| Largura sem retrovisores, no topo e na frente | 1.733,0 e 1.733,0 mm | 1.724 mm (desenho) e 1.726 mm (ficha) |
| Balanços dianteiro e traseiro | 852,1 e 993,7 mm | 843 e 1.000 mm (manual) |

Os contornos usam os centros dos pixels externos da máscara. Como o traço tem cerca de 1 px, as larguras ficam cerca de 1 px maiores que a cota, o que dá uns 6 mm.

**Método das silhuetas.** A marca d'água é texto branco com halo cinza. Sobre o fundo branco, a luminância mínima dela é 0,827, e alguns contornos do carro são traços cinza-claros na mesma faixa. A autocorrelação não mostrou uma grade de repetição limpa, então não removi a marca d'água por subtração. Considero tinta o que tem luminância abaixo de 0,80 ou saturação acima de 0,25. Aplico um fechamento morfológico de raio 2 para unir os trechos do traço claro e preencho o fundo a partir das bordas de cada vista. Depois, uma abertura de raio 1 remove linhas de chamada e fico com o maior componente. A antena é retirada do perfil superior, por ser um pico estreito, e das vistas frontal e traseira, pelas linhas com menos de 12 px. Nos pneus do perfil, ajustei um círculo à borda inferior, com 157 e 158 pontos e RMS de 0,14 e 0,19 px.

**Limitações.**

- Resolução de 5,8 mm/px, com ±1 px ≈ ±0,6 cm.
- A escala por eixo deforma círculos em até 1,8% entre Y e Z.
- Na vista frontal, os pneus dianteiros e traseiros se sobrepõem. A face externa desenhada é a do pneu traseiro, de bitola 1.500 mm, e a interna é a do dianteiro, de bitola 1.463 mm.
- A prévia da versão 2018 (`tb-cronos-2018-*`) foi baixada, mas não é usada, porque é anterior ao facelift.

## V7-02 · 08/12/2026 · Etapa 1: rodas e entre-eixos

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint. **Trabalho:** BLOQUEADO na tolerância de 2 cm, depois refeito em [V7-03](#v7-03--08122026--etapa-1-refeita-pela-regra-a-da-d-02). **Escopo:** decidido em D-02, alternativa (a).

**Modelo.** As rodas seguem a ficha do Drive 1.3 MT:

- pneu 185/60 R15, com 603 mm de diâmetro e largura nominal de 185 mm;
- aro 6J, simplificado;
- bitolas de 1.463 e 1.500 mm e entre-eixos de 2.521 mm;
- pneu tocando o solo, sem deflexão estática.

Só as rodas X+ são geometria editável (x de 0,639 a 0,842 m). Cada malha tem Mirror em X com clipping e merge ligados, e a malha avaliada vai de −0,842 a +0,842 m. A cena tem os quatro blueprints como *image empties* ortográficos, cada um visível só na vista alinhada, com a escala por eixo. A vista lateral é dupla face, para aparecer espelhada na vista direita do Blender.

Pela convenção do projeto, a frente fica em +Y. Assim, a frente do carro aparece em Ctrl+Numpad 1, e a traseira em Numpad 1, com o blueprint traseiro. [Cena](cronos-v7.blend)

**Renders** em Workbench, a 2 mm/px:

- [lado](etapa-1/render-lado.png), [frente](etapa-1/render-frente.png) e [topo](etapa-1/render-topo.png);
- com o contorno derivado do blueprint em vermelho: [lado](etapa-1/contorno-lado.png), [frente](etapa-1/contorno-frente.png) e [topo](etapa-1/contorno-topo.png).

As sobreposições sobre a imagem do blueprint ficam em `local/etapa-1/`, fora do Git.

**Diferenças, com o modelo menos o blueprint:**

| Vista | Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |
|---|---|---:|---:|---:|---|
| lado | roda dianteira · centro Y | 1267,4 | 1260,8 | −0,7 | ok |
| lado | roda dianteira · centro Z | 302,6 | 301,7 | −0,1 | ok |
| lado | roda dianteira · borda dianteira Y | 1580,0 | 1560,9 | −1,9 | ok |
| lado | roda dianteira · borda traseira Y | 954,9 | 960,6 | +0,6 | ok |
| lado | roda dianteira · topo do pneu Z | 609,5 | 601,9 | −0,8 | ok |
| lado | roda dianteira · base do pneu Z | −4,2 | 1,6 | +0,6 | ok |
| lado | roda traseira · centro Y | −1279,6 | −1260,3 | +1,9 | ok |
| lado | roda traseira · centro Z | 301,7 | 301,7 | 0,0 | ok |
| lado | roda traseira · borda dianteira Y | −967,5 | −960,1 | +0,7 | ok |
| lado | **roda traseira · borda traseira Y** | −1591,6 | −1560,5 | **+3,1** | **acima de 2 cm** |
| lado | roda traseira · topo do pneu Z | 608,1 | 601,9 | −0,6 | ok |
| lado | roda traseira · base do pneu Z | −4,7 | 1,5 | +0,6 | ok |
| lado | **entre-eixos pelos centros dos pneus desenhados** | 2547,0 | 2521,0 | **−2,6** | **acima de 2 cm** |
| frente | pneus X+ · face externa (pneu traseiro) | 855,1 | 842,0 | −1,3 | ok |
| frente | pneus X+ · face interna (pneu dianteiro) | 621,8 | 640,0 | +1,8 | ok |
| frente | pneus X− · face externa (pneu traseiro) | 859,1 | 842,0 | −1,7 | ok |
| frente | pneus X− · face interna (pneu dianteiro) | 623,4 | 638,0 | +1,5 | ok |
| topo | rodas | — | — | — | sem referência: no blueprint, a carroceria cobre os pneus |

**Resultado: REPROVADA.** A maior diferença é de 3,1 cm. As causas estão no próprio desenho e foram conferidas nas linhas brutas da imagem, sem depender do ajuste de círculo:

- o pneu traseiro desenhado tem centro em x ≈ 683,0 px, 3,2 px (18,5 mm) atrás da ponta da seta da cota de 2.521 mm. O dianteiro fica 1,2 px (6,9 mm) à frente da sua seta. Entre os centros desenhados há 2.547 mm;
- o pneu desenhado tem 107,6 px de diâmetro, o que dá 625 mm na escala do comprimento ou 614 mm na da altura. O 185/60 R15 tem 603 mm.

Hipótese não verificada: o desenho pode ter sido feito sobre uma roda de 16 polegadas. Um 195/55 R16 tem 621 mm.

Nenhuma ancoragem com as rodas da ficha passa na etapa. Com o desenho centrado nos pneus, o centro de cada roda fica a 1,3 cm, mas a borda dianteira do pneu dianteiro fica a 2,4 cm. Ancorado no pneu dianteiro, o traseiro fica a 2,6 cm. Seguindo a regra, **não avancei para a etapa 2.**

**Limitações.**

- Não conferi visualmente o alinhamento dos *image empties* no viewport. O modo em segundo plano não desenha o viewport, e a sessão aberta tem cenas não salvas. O posicionamento segue a convenção do Blender, em que o maior lado da imagem é o tamanho do empty, e as medições não dependem dele.
- O pneu é um perfil de revolução simplificado. A largura máxima real no aro 6J pode passar alguns milímetros dos 185 nominais.

## V7-03 · 08/12/2026 · Etapa 1 refeita pela regra (a) da D-02

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint. **Trabalho:** VALIDADO. **Escopo:** APROVADO pelo proprietário (D-02 (a)).

**Regra.** As rodas continuam as da ficha, sem nenhuma mudança no modelo. Os centros são conferidos contra as pontas das setas da cota de 2.521 mm, que estão a 2.521,6 mm uma da outra na escala do comprimento. As bordas, o topo e a base dos pneus desenhados, assim como o entre-eixos medido entre os centros desenhados, passam a ser informativos. A tabela os marca como erro do desenho. As faces dos pneus na vista frontal continuam no escopo, porque são a única referência das bitolas.

**Mudança na conferência.** Desde a etapa 2, a carroceria cobre parte das rodas. Por isso, `conferir.py` mede as rodas num render separado, só com a coleção Rodas, gravado em `local/etapa-N/rodas-*.png`. Os outros objetos são escondidos.

| Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |
|---|---:|---:|---:|---|
| roda dianteira · centro Y (seta) | 1.260,5 | 1.260,8 | 0,0 | ok |
| roda dianteira · centro Z | 302,6 | 301,7 | −0,1 | ok |
| roda traseira · centro Y (seta) | −1.261,1 | −1.260,3 | +0,1 | ok |
| roda traseira · centro Z | 301,7 | 301,7 | 0,0 | ok |
| entre-eixos (setas) | 2.521,6 | 2.521,0 | −0,1 | ok |
| frente · pneus X+ · face externa / interna | 855,1 / 621,8 | 842,0 / 640,0 | −1,3 / **+1,8** | ok |
| frente · pneus X− · face externa / interna | 859,1 / 623,4 | 842,0 / 638,0 | −1,7 / +1,5 | ok |
| informativo: borda traseira do pneu traseiro desenhado | −1.591,6 | −1.560,5 | +3,1 | erro do desenho |
| informativo: entre-eixos pelos centros desenhados | 2.547,0 | 2.521,0 | −2,6 | erro do desenho |

**Resultado: APROVADA.** A maior diferença no escopo é de 1,8 cm, na face interna do pneu dianteiro X+ na vista frontal. Os demais itens informativos estão em [etapa-1/relatorio.md](etapa-1/relatorio.md), com os mesmos valores de V7-02.

## V7-04 · 08/12/2026 · Etapa 2: silhueta lateral

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint. **Trabalho:** VALIDADO. **Escopo:** APROVADO.

**Modelo.** A carroceria é um objeto, `Carroceria X+`. Ele é a extrusão em X do contorno lateral do blueprint, de x = 0 a x = 862 mm, metade da cota de 1.724 mm. Nesta etapa, a largura é constante: topo e frente ficam para as etapas 3 e 4.

- O contorno vem de `blueprint.json` (`lado.contorno_YZ`). É o contorno externo da máscara lateral sem antena, traçado em ordem pelos centros dos pixels de borda, com 1.745 pontos. Um autoteste pelo teorema de Pick confere que o traçado passa por toda a borda.
- Uma média móvel de 5 pontos tira o serrilhado dos pixels.
- Nos vãos das rodas, o trecho de baixo do contorno é o pneu desenhado. Ele sai, e a carroceria passa reta entre as bordas dos pneus desenhados. O pneu do modelo aparece por baixo, e as caixas de roda ficam para a etapa 5.
- A malha não tem faces em x = 0. O Mirror em X com clipping e merge fecha a malha. Um autoteste no `cronos_v7.py` exige que toda aresta da malha espelhada tenha exatamente duas faces. Resultado: 2.982 faces, fechada.

**Comparação de silhueta.** A conferência mede a distância entre o contorno do modelo, no render a 2 mm/px, e o contorno do blueprint, pelos centros dos pixels de borda levados a mm. A medida é feita nos dois sentidos:

- do blueprint ao modelo, mostra onde falta modelo;
- do modelo ao blueprint, mostra onde sobra modelo.

O sinal é positivo quando o modelo é maior. O critério é o maior desvio absoluto, que equivale à distância de Hausdorff. Ficam fora da comparação, pela regra D-02 (a), os pontos dentro dos pneus desenhados (elipse ajustada) e dos pneus do modelo (círculo medido no render só das rodas), com margem de 10 mm. As áreas excluídas aparecem em cinza em `contorno-lado.png`.

**Tentativas, na ordem em que aconteceram:**

1. **Seções retangulares por coluna do blueprint, do topo à base do perfil: REPROVADA, 4,8 cm.** O desvio estava na traseira, em Y = −2.097 mm e Z = 918 mm. Abaixo da lanterna, a face traseira recua cerca de 10 px (57 mm) antes do para-choque, que avança mais. A coluna 827 cruza a máscara duas vezes, nas linhas 132–164 e 175–269. Uma seção por coluna preenche esse recuo. A falha era do método do modelo, e não da referência. Por isso troquei as seções pela extrusão do contorno, que representa reentrâncias.
2. **Extrusão do contorno: REPROVADA, −2,3 cm.** O ponto estava em Y = 1.178 mm e Z = −11 mm, abaixo do solo, sob o pneu dianteiro. Na imagem ampliada, é a tinta da seta da cota de 2.521 mm, que encosta na base do pneu e desce 2 px abaixo da linha do solo, nas linhas 332 e 333. É o mesmo vazamento de cota já corrigido na caixa da vista em V7-01. Correção na referência: a máscara lateral limpa perde os pixels abaixo do solo, com centro abaixo de −2,85 mm. Nada do carro fica abaixo do solo. A zona de exclusão dos pneus não mudou.
3. **Extrusão do contorno com a máscara corrigida: APROVADA.**

**Renders:**

- [lado](etapa-2/render-lado.png), [frente](etapa-2/render-frente.png) e [topo](etapa-2/render-topo.png);
- com o contorno do blueprint: [lado](etapa-2/contorno-lado.png), [frente](etapa-2/contorno-frente.png) e [topo](etapa-2/contorno-topo.png).

**Diferenças da etapa 2,** com o modelo menos o blueprint. Os itens de roda repetem V7-03 e estão em [etapa-2/relatorio.md](etapa-2/relatorio.md).

| Vista | Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |
|---|---|---:|---:|---:|---|
| lado | frente do carro Y | 2.112,6 | 2.111,0 | −0,2 | ok |
| lado | traseira do carro Y | −2.254,2 | −2.251,0 | +0,3 | ok |
| lado | comprimento (ficha: 4.364 mm) | 4.366,8 | 4.362,0 | −0,5 | ok |
| lado | altura sem antena (ficha: 1.516 mm) | 1.516,9 | 1.511,0 | −0,6 | ok |
| lado | silhueta · maior desvio do blueprint ao modelo, em Y = −1.058 e Z = 1.517 mm. p95 de 3,4 mm e média de 1,6 mm | — | — | −0,8 | ok |
| lado | silhueta · maior desvio do modelo ao blueprint, em Y = −2.207 e Z = 411 mm. p95 de 4,0 mm e média de 2,3 mm | — | — | −0,6 | ok |
| lado | rodas (V7-03): maior diferença | — | — | +1,8 | ok |
| topo | silhueta · maior desvio, nos dois sentidos | — | — | +19,0 / +26,3 | fora do escopo, é a etapa 3 |
| frente | silhueta · maior desvio, nos dois sentidos | — | — | +19,0 / +25,5 | fora do escopo, é a etapa 4 |

**Resultado: APROVADA.** A maior diferença no escopo é de 1,8 cm, no pneu dianteiro da vista frontal, da etapa 1. Na silhueta lateral, a maior é de 0,8 cm, no ponto mais alto do teto, que a média móvel arredonda.

**Limitações.**

- A comparação é contra o próprio blueprint, de onde o contorno foi tirado. Ela confirma que o modelo reproduz o desenho na escala das cotas, mas não que o desenho reproduz o carro. O desenho está a +0,3 cm da ficha no comprimento e a +0,1 cm na altura.
- A quantização é de 5,8 mm/px no blueprint e 2 mm/px no render. A distância é medida até o ponto mais próximo do outro contorno, e não até o segmento, o que soma até cerca de 3 mm.
- As saias e para-choques sob os vãos são uma linha reta entre as bordas dos pneus desenhados. A forma real só aparece com as caixas de roda, na etapa 5.
- A frente e o topo desta etapa são uma caixa de 1.724 mm de largura. As máscaras dessas vistas ainda têm antena e retrovisores, o que só importa para as etapas 3 e 4.

## V7-05 · 08/12/2026 · Etapa 3: vista de topo

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint. **Trabalho:** VALIDADO. **Escopo:** APROVADO.

**Referência.** `blueprint.py` tira os retrovisores da máscara de topo, que vira `mascara-topo-limpa.npy`, e grava o perfil `topo.meia_largura`. O método:

1. Em cada metade, o retrovisor é o pico da meia largura, que chega a 1.014 mm contra cerca de 849 mm da carroceria.
2. A partir do pico, o trecho vai até as colunas, de cada lado, que voltam à mediana de ±60 colunas.
3. Nesse trecho, a borda é interpolada em linha reta.

As âncoras ficaram em Y = 701,5 e 457,6 mm (X+) e 707,3 e 457,6 mm (X−). A meia largura é a média das duas metades do desenho, que diferem no máximo 11,8 mm, com p95 de 5,9 mm.

**Achado.** A largura máxima do topo sem retrovisores é de 1.750,8 mm. O valor vem de dois ressaltos estreitos na lateral, de +6 a +9 mm sobre ela: um em Y ≈ −20 mm, com 875 mm de meia largura, e outro em Y ≈ −1.100 mm, com 870 mm. A posição sugere as maçanetas das portas dianteira e traseira, mas isso é HIPÓTESE, não conferida. Fora deles, a carroceria tem 866,5 mm de meia largura, 1.733 mm no total, como em V7-01, e fica 0,9 cm acima da cota.

**Modelo.** A face externa da carroceria passa de x = 862 mm a x = w(Y), a meia largura do topo com média móvel de 5 pontos:

- a malha da etapa 2 é cortada (`bmesh.ops.bisect_plane`) em cada uma das 754 estações do topo;
- cada vértice fora do plano de simetria recebe a meia largura da sua estação, interpolada em Y. Entre duas estações, a face é plana.

A silhueta lateral não muda, porque o contorno continua o mesmo. A malha espelhada segue fechada, com 5.742 faces. Até a etapa 4, a largura não depende da altura. Por isso a vista frontal ainda é um retângulo, e as caixas de roda e os ressaltos laterais atravessam toda a altura.

**Renders:**

- [lado](etapa-3/render-lado.png), [frente](etapa-3/render-frente.png) e [topo](etapa-3/render-topo.png);
- com o contorno do blueprint: [lado](etapa-3/contorno-lado.png), [frente](etapa-3/contorno-frente.png) e [topo](etapa-3/contorno-topo.png).

As listras verticais no render lateral vêm do sombreamento das facetas planas entre estações. Não afetam a silhueta.

**Diferenças da etapa 3,** com o modelo menos o blueprint. Os itens de roda e as medidas gerais da lateral repetem V7-03 e V7-04 e estão em [etapa-3/relatorio.md](etapa-3/relatorio.md).

| Vista | Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |
|---|---|---:|---:|---:|---|
| topo | largura máxima sem retrovisores (cota: 1.724 mm; ficha: 1.726 mm) | 1.750,8 | 1.750,0 | −0,1 | ok |
| topo | silhueta · maior desvio do blueprint ao modelo, em Y = 2.118 e X = 68 mm. p95 de 4,0 mm e média de 2,3 mm | — | — | −0,8 | ok |
| topo | silhueta · maior desvio do modelo ao blueprint, em Y = 2.111 e X = 71 mm. p95 de 4,7 mm e média de 2,9 mm | — | — | −0,8 | ok |
| lado | silhueta · maior desvio nos dois sentidos, igual à etapa 2 | — | — | −0,8 / −0,6 | ok |
| lado | rodas (V7-03): maior diferença | — | — | +1,8 | ok |
| frente | silhueta · maior desvio, nos dois sentidos | — | — | +19,8 / +26,2 | fora do escopo, é a etapa 4 |

**Resultado: APROVADA** na primeira tentativa. A maior diferença no escopo continua de 1,8 cm, no pneu da vista frontal. No topo, a maior é de 0,8 cm, na ponta dianteira. Ali, o topo do desenho começa uma coluna (5,8 mm) à frente do perfil lateral, e o modelo segue o perfil lateral.

**Limitações.**

- A comparação é contra o próprio desenho, como na etapa 2. A largura máxima do desenho, de 1.750,8 mm, inclui os ressaltos laterais e fica 2,5 cm acima da ficha. Esse item compara modelo e desenho, não desenho e ficha.
- A largura é uma só em cada estação, da base ao teto, até a etapa 4.
- A conferência de topo usa a máscara sem retrovisores. Os retrovisores do modelo entram na etapa 5, que vai compará-los com a máscara completa.

## V7-06 · 08/12/2026 · Etapa 4: vista frontal

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint. **Trabalho:** VALIDADO. **Escopo:** APROVADO.

**Referência.** `blueprint.py` gera `mascara-frente-limpa.npy`, sem as linhas da antena e sem os retrovisores.

- **Retrovisor:** é o trecho em volta do pico de meia largura, de 1.020 mm, que passa do máximo que a carroceria atinge fora de ±40 linhas dele, 866,5 mm. O critério da vista de topo, a mediana, não serve aqui: o ombro da carroceria, logo abaixo do retrovisor, chega a 872 mm e passaria da mediana. As âncoras ficaram em Z = 975,3 e 1.157,7 mm, nas duas metades. Entre elas, a borda é uma reta de 866,5 a 742,3 mm.
- **Contorno:** fica em `frente.contorno_XZ_metade_X_mais`. É o contorno externo da máscara limpa, traçado em ordem, com 1.048 pontos e o autoteste de Pick. Uso a metade X+ do desenho (esquerda da imagem), espelhada no eixo da vista, porque o modelo é a metade X+. As duas metades diferem no máximo 2 px.

**Por que uma intersecção.** A base da vista frontal fica em Z = 183 mm no centro e em 160 a 166 mm perto dos pneus, enquanto a soleira lateral desce a 154 mm. Isso não cabe numa largura única por altura, porque o vão entre os pneus precisa ficar vazio. A etapa 4 faz então a intersecção da carroceria da etapa 3 com o prisma do contorno frontal (média móvel de 5 pontos), extrudado em Y de −2,6 a +2,6 m. É o casco visual das três vistas:

1. a metade X+ é espelhada numa malha temporária;
2. a malha é intersectada com o prisma (`BOOLEAN`, solver `MANIFOLD` do Blender 4.5);
3. o resultado é cortado em x = 0, e a metade X− sai.

O objeto final continua sendo só a metade X+, com Mirror em X e clipping. Malha espelhada: 7.844 faces e 7,07 m³.

**Falha no caminho e correção.** A primeira tentativa abortou no autoteste, com 1.294 arestas sem duas faces. Investiguei por partes:

- as duas entradas eram fechadas e os contornos não tinham pontos repetidos nem cruzamentos;
- o solver `EXACT` devolvia buracos e o `MANIFOLD` recusava as entradas ("non-manifold inputs");
- deslocar o prisma 0,01 mm em Z, para afastar faces coplanares, não resolveu. Ficaram 3.889 arestas de borda.

**Causa:** `bmesh.ops.mirror` copia a metade sem inverter o sentido das faces. A malha temporária tinha 1.490 arestas com orientação inconsistente e volume com sinal igual a zero. A correção é recalcular as normais depois do espelhamento. O autoteste `check_closed` passou a exigir também orientação consistente e volume positivo. As malhas das etapas 2 e 3, que usam o Mirror modifier e já estavam corretas, passam no teste reforçado: 7,61 e 7,41 m³. Nenhuma medida de etapa foi refeita.

**Conferência.** Na vista frontal, a regra D-02 (a) exclui os retângulos dos pneus, desenhados e do modelo, de |X| = 611,8 a 869,1 mm e do solo até 619,5 mm. A tabela ganhou a largura e a altura da vista frontal.

**Renders:**

- [lado](etapa-4/render-lado.png), [frente](etapa-4/render-frente.png) e [topo](etapa-4/render-topo.png);
- com o contorno do blueprint: [lado](etapa-4/contorno-lado.png), [frente](etapa-4/contorno-frente.png) e [topo](etapa-4/contorno-topo.png).

**Diferenças da etapa 4,** com o modelo menos o blueprint. Os itens de roda e as medidas gerais da lateral repetem as etapas anteriores e estão em [etapa-4/relatorio.md](etapa-4/relatorio.md).

| Vista | Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |
|---|---|---:|---:|---:|---|
| frente | largura máxima sem retrovisores (cota: 1.724 mm; ficha: 1.726 mm) | 1.744,9 | 1.740,0 | −0,5 | ok |
| frente | altura sem antena (ficha: 1.511 mm) | 1.511,2 | 1.511,0 | 0,0 | ok |
| frente | silhueta · maior desvio do blueprint ao modelo, em X = −766 e Z = 1.089 mm. p95 de 5,6 mm e média de 2,1 mm | — | — | +1,5 | ok |
| frente | silhueta · maior desvio do modelo ao blueprint, em X = −775 e Z = 1.103 mm. p95 de 5,5 mm e média de 2,6 mm | — | — | +1,4 | ok |
| topo | largura máxima sem retrovisores | 1.750,8 | 1.740,0 | −1,1 | ok |
| topo | silhueta · maior desvio nos dois sentidos. p95 de 4,3 e 4,8 mm | — | — | −0,8 / −0,8 | ok |
| lado | silhueta · maior desvio nos dois sentidos, igual à etapa 2 | — | — | −0,8 / −0,6 | ok |
| lado e frente | rodas (V7-03): maior diferença | — | — | +1,8 | ok |

**Resultado: APROVADA.** A maior diferença no escopo continua de 1,8 cm, no pneu da vista frontal. Na silhueta frontal, a maior é de 1,5 cm, atrás do retrovisor X−. Lá, o desenho mostra fundo entre o retrovisor e a coluna a partir de Z ≈ 1.101 mm no lado X−, e só a partir de 1.112 mm no lado X+. Como o modelo segue o lado X+, sobra 1,5 cm no lado X−. A largura do topo caiu de −0,1 para −1,1 cm porque o envelope frontal, com no máximo 872 mm de meia largura, corta os ressaltos laterais do topo, que chegam a 875 mm. A etapa 3 tinha previsto cerca de 0,9 cm.

**Limitações.**

- O modelo é o casco visual: o maior sólido compatível com as três silhuetas. As superfícies são retas entre estações e não têm a curvatura real entre as vistas. Os ressaltos laterais e as caixas de roda atravessam a carroceria como faixas. As listras e os retângulos internos nos renders são o sombreamento dessas facetas.
- Atrás dos retrovisores, a borda da carroceria é uma reta, tanto na frente quanto no topo. O desenho não mostra essa região.
- A frente usa só a metade X+ do desenho, e o topo usa a média das metades. As duas escolhas ficam dentro de 1 px da outra metade, exceto a folga atrás do retrovisor descrita acima.
- O traseiro do carro não tem vista própria na conferência. O contorno frontal limita o carro todo, inclusive a traseira, que no desenho é mais estreita em cima.

## V7-07 · 08/12/2026 · Etapa 5: detalhes

**Evidência:** CONFIRMADO para as medidas dos renders e do blueprint; as causas de cada falha estão marcadas abaixo. **Trabalho:** BLOQUEADO, com a etapa reprovada e à espera da D-03. **Escopo:** APROVADO. O proprietário aprovou a proposta de escopo da [Retomada](#retomada) anterior com "parece bom, pode prosseguir". A ordem é:

1. caixas de roda;
2. retrovisores;
3. antena;
4. zonas de material;
5. sombreamento.

A conferência passou a usar as máscaras completas, com antena e retrovisores.

### 5a · caixas de roda, retrovisores, antena e sombreamento

**Construção** (`cronos_v7.py`):

- **Caixas de roda.** `blueprint.py` acha o lábio da caixa no perfil por raios a partir do centro do pneu desenhado, de 4° a 176°. Em cada raio vale a primeira passagem para claro, com L > 0,75 por 5 amostras seguidas. Os pontos recebem um círculo ajustado com rejeição (`caixas_de_roda_lado`):

  | Caixa | Y (mm) | Z (mm) | Raio Y × Z (mm) | RMS (px) |
  |---|---:|---:|---|---:|
  | Dianteira | 1.268,0 | 319,2 | 357,8 × 351,3 | 0,38 |
  | Traseira | −1.278,1 | 357,0 | 354,9 × 348,4 | 0,18 |

  O recorte é um U: metade de cima da elipse e um retângulo até abaixo do solo. Ele é extrudado em X da face interna do pneu do modelo menos 30 mm até 1.200 mm e subtraído da carroceria inteira (`DIFFERENCE`, `MANIFOLD`). A parede interna fecha a caixa, e a silhueta lateral não muda.
- **Retrovisor.** É a intersecção de dois prismas: o contorno do topo extrudado em Z e o contorno da frente extrudado em Y. Cada contorno é a máscara do desenho entre as âncoras do retrovisor, de X = 700 mm para fora. Malha fechada com 582 faces e 0,017 m³.
- **Antena.** Vem do contorno lateral da diferença entre a máscara completa e a limpa, com a meia largura frontal de 8,9 mm. Tem 124 faces.
- **Sombreamento.** As faces são suaves, com aresta viva acima de 30°. A geometria não muda. Carroceria: 8.022 faces e 6,80 m³.

**Primeira rodada, reprovada, e correções.**

- As medidas "sem retrovisores" e "sem antena" mediam o modelo já com esses detalhes. Passaram a valer só até a etapa 4. Na etapa 5 entraram a altura com antena e as larguras com retrovisores.
- No topo houve −8,5 cm, porque a região do retrovisor deixava uma folga até a carroceria. Na frente houve −4,8 cm, porque faltava a parte interna do retrovisor. As duas regiões passaram a cobrir a máscara inteira entre as âncoras para X ≥ 700 mm.

**Resultado de 5a:**

- silhuetas: lado −0,7 e −0,9 cm, topo +1,0 e +0,9 cm, frente +1,97 e +1,7 cm;
- altura com antena: 1.669,0 contra 1.670,8 mm (−0,2 cm);
- largura com retrovisores: no topo, 2.024,0 contra 2.028,8 mm (−0,5 cm); na frente, 2.024,0 contra 2.034,7 mm (−1,1 cm).

Os +1,97 cm da silhueta frontal estão no limite e ficam em X = −790 e Z = 1.089 mm. É a folga assimétrica atrás do retrovisor X− descrita em V7-06, agora com a máscara completa.

### 5b · zonas de material

**Extração** (`blueprint.py`, lista `ZONAS`):

- **Marca d'água.** Ela escurece o branco até L = 0,827 e clareia ou dessatura a tinta que cruza. Nenhum critério usa a faixa de cinza claro. Os limiares são:
  - tinta: L < 0,60;
  - escuro: L < 0,30;
  - vermelho: saturação > 0,30 e R − G > 0,15.

  Nas vistas simétricas (frente, traseira e topo), a imagem é combinada com o próprio espelho: L mínima e saturação máxima. O carro é simétrico e a marca d'água, em diagonal, não é. Por isso a tinta que ela clareia de um lado volta pelo outro.
  - Exemplo: no farol X+ havia uma célula clara na faixa escura de cima. Ela continua depois da combinação, portanto existe nos dois lados e é desenho, não marca d'água.
  - A conferência visual das máscaras (`local/blueprint/zonas-*.png`) mostra a marca d'água só por dentro das zonas que ela cruza. Ela não forma nem alarga nenhuma zona.
- **Métodos:**
  - `celula`: região sem tinta a partir de sementes, com a tinta fechada em 1 px e um teste de vazamento até a borda da vista;
  - `escuro`: componente escuro fechado e aberto em 2 px, a partir de sementes;
  - `farol`: tudo o que não se alcança do fundo de uma caixa local sem cruzar tinta, menos a grade dilatada em 1 px e aberto em 1 px;
  - `vermelho`: componentes com pelo menos 6 px.

  Em todos os métodos, os furos são preenchidos. As sementes foram escolhidas no mapa de células de cada vista e estão no código.
- **Zonas extraídas:**

  | Vista | Zonas | Uso |
  |---|---|---|
  | Frente | para-brisa, grade (superior e entrada inferior), faróis | Projetadas no modelo |
  | Lado | três janelas, lanterna e refletor | Projetadas no modelo |
  | Traseira | vigia, lanternas e refletores | Projetadas no modelo |
  | Topo | para-brisa, vigia, faixas das janelas, lanternas | Só conferência |

- **Fora das zonas:**
  - os faróis de neblina, porque o carro do projeto tem tampões ([REFERENCIAS](../REFERENCIAS.md));
  - as molduras escuras dos vidros, porque a zona é só a área clara;
  - as faixas do para-brisa e da vigia na lateral, que o desenho não fecha;
  - os faróis na lateral e no topo, que não foram extraídos.

  Nenhum desses itens foi conferido.

**Modelo** (`build_zones`):

- Cada contorno da metade X+ é triangulado com Delaunay restrito e uma grade interna de 15 mm. O autoteste confere que a soma das áreas é a área do contorno.
- Cada vértice vai para o primeiro ponto da carroceria no raio da vista de origem (`BVHTree`), afastado 2 mm para fora. Todos os raios acertaram.
- Objetos `Zona <zona> <vista> X+`, com Mirror e materiais Vidro, Grade, Farol e Lanterna.
- A conferência (`zone_pass`) renderiza cada vista com luz plana. Cada zona tem uma cor, e o resto do modelo sai preto, só para ocultar. Cada zona é comparada com a máscara da vista em que foi extraída, pela mesma distância entre contornos das silhuetas. A vista traseira entrou só para as zonas.

**Tentativa 1, reprovada (−25,9 cm).** Nas vistas de origem, o modelo tinha 5 a 10 vezes mais pontos de contorno que o blueprint: faixas horizontais finas dentro das zonas. Os raios mostraram que, nas quinas do casco, a corda de um triângulo de 15 mm passa até 2,3 mm por baixo da superfície (por exemplo, Z = 1.152 a 1.156 mm no para-brisa). Como o afastamento era de 2 mm, a zona sumia atrás da carroceria. **Correção:** dividir as arestas cujo meio fica a mais de 0,5 mm do ponto projetado, até 8 rodadas. As zonas passaram a ter de 761 a 13.520 faces.

**Tentativa 2, atual: REPROVADA.** Diferenças das zonas (modelo menos blueprint):

| Vista | Zona | Origem | Blueprint → modelo (cm) | Modelo → blueprint (cm) | Situação |
|---|---|---|---:|---:|---|
| frente | para-brisa | esta vista | −0,4 | −0,6 | ok |
| frente | farol | esta vista | −0,4 | −0,5 | ok |
| frente | grade | esta vista | −0,4 | −2,2 | **acima** |
| traseira | vigia | esta vista | −0,4 | −0,5 | ok |
| lado | janelas | esta vista | −1,8 | −2,7 | **acima** |
| lado | lanterna | lado e traseira | −4,2 | +6,7 | **acima** |
| traseira | lanterna | lado e traseira | +3,5 | +7,1 | **acima** |
| topo | para-brisa | frente | −13,5 | +11,4 | **acima** |
| topo | vigia | traseira | −7,9 | −8,0 | **acima** |
| topo | janelas | lado | +8,0 | +8,7 | **acima** |
| topo | lanterna | lado e traseira | −17,6 | +9,8 | **acima** |

As silhuetas e medidas de 5a não mudaram com as zonas. A tabela completa está em [etapa-5/relatorio.md](etapa-5/relatorio.md).

**Renders:**

- [lado](etapa-5/render-lado.png), [frente](etapa-5/render-frente.png) e [topo](etapa-5/render-topo.png);
- com o contorno do blueprint: [lado](etapa-5/contorno-lado.png), [frente](etapa-5/contorno-frente.png) e [topo](etapa-5/contorno-topo.png);
- zonas com o contorno das zonas do blueprint: [frente](etapa-5/contorno-zonas-frente.png), [lado](etapa-5/contorno-zonas-lado.png), [topo](etapa-5/contorno-zonas-topo.png) e [traseira](etapa-5/contorno-zonas-traseira.png).

**Causas, por item:**

- **Grade, −2,2 cm.** É um furo de 1 px (2 mm) no render, no lado X−. A distância entre contornos conta o furo como contorno a 2,2 cm da borda. Causa: CONFIRMADO o furo. Que seja uma aresta não refinada em 8 rodadas é HIPÓTESE.
- **Janelas no lado, −2,7 cm.** O retrovisor do modelo cobre o canto dianteiro inferior da janela dianteira. O retrovisor vem só do topo e da frente, onde sobe até Z = 1.157,7 mm. No desenho lateral ele parece terminar mais baixo, perto de 1.135 mm, mas isso foi estimado na imagem, sem medida (HIPÓTESE). É uma diferença real do modelo que a conferência de silhuetas não via, porque o retrovisor fica dentro da silhueta lateral.
- **Lanternas, até 7,1 cm.** Renderizei cada projeção sozinha.
  - A da lateral, na lateral, tem −4,2 e −1,6 cm. Os −4,2 cm são a ponta fina do refletor, apagada pela abertura de 1 px antes do traçado (PROVÁVEL).
  - A da lateral, vista de trás, passa 7,1 cm da lanterna desenhada, em X = −845 mm.
  - A da traseira, vista do lado, passa 6,7 cm.

  A lanterna dá a volta na quina traseira, e a quina do casco não é a do carro.
- **Topo, de 7,9 a 17,6 cm.** É o limite do casco visual (CONFIRMADO nas imagens de conferência). O casco é o maior sólido compatível com as silhuetas e não tem a forma do carro entre elas:
  - as janelas ficam na largura da carroceria, com X de cerca de 760 a 870 mm, enquanto o desenho as põe entre cerca de 640 e 760 mm. O casco não tem o estreitamento da cabine (tumblehome);
  - a base do para-brisa e a da vigia são retas no plano, enquanto as do desenho são curvas;
  - a lanterna, vista de cima, quase não aparece no modelo.

**Limitações.**

- Nas vistas de origem, a conferência das zonas mede só a projeção. A zona sai da mesma máscara com que é comparada. As vistas cruzadas, a do topo e a da quina das lanternas, são as que medem a forma.
- A distância entre contornos é sensível a furos de 1 px.
- A abertura de 1 px antes do traçado apaga pontas finas das zonas.

## V7-08 · 08/12/2026 · Etapa 5: casco corrigido pela D-03 (a)

**Evidência:** CONFIRMADO para as medidas dos renders. **Trabalho:** EM TESTE; a etapa continua REPROVADA nas quinas. **Escopo:** APROVADO pelo proprietário. Ele escolheu "a" na D-03: corrigir o casco com as linhas internas do desenho e conferir as zonas em todas as vistas.

**Tentativa 3: correções de construção, antes da D-03.**

- **Furo da grade.** A refinação passou a dividir também as arestas de faces cujo centroide fica a mais de 0,5 mm do ponto projetado.
- **Retrovisor sobre a janela.** O retrovisor ganhou o prisma do contorno lateral (`retrovisor_contorno_YZ`).
- **Ponta do refletor.** O contorno passou a ser traçado na máscara ampliada 2x, sem a abertura de 1 px.
- **Pixel classificado como vidro.** `zone_pass` passou a renderizar sem antisserrilhado. Um pixel de borda entre farol, grade e fundo, (0,37; 0,51; 0,35), contava como janela a 156 cm.

As vistas de origem passaram. As cruzadas continuaram acima de 2 cm:
- topo: para-brisa −13,5 cm, janelas +8,7 cm, lanterna −17,6 cm;
- lanternas: até 7,1 cm.

**Medição antes de mudar o casco** (`medir_cabine.py`). Em cada estação, a linha vem de duas vistas, e o raio na carroceria dá a posição no casco (casco menos desenho):

| Linha | Média (cm) | Máx. (cm) |
|---|---:|---:|
| vidro lateral · cintura | +5,2 | +8,6 |
| vidro lateral · borda de cima | +0,5 | +3,7 |
| para-brisa · base / borda de cima | +6,4 / +8,2 | +15,9 / +24,4 |
| vigia · base / borda de cima | +3,5 / +5,1 | +8,8 / +19,2 |

**Implementação.**

- `blueprint.py` (`cabin_lines`) grava em `blueprint.json` as linhas da cabine (`cabine`), tiradas das máscaras das zonas:
  - vidro lateral: borda externa e interna do topo, base e topo do lado, coluna a coluna;
  - para-brisa e vigia: Y da base e do topo no topo, linha a linha; Z vem da frente ou da traseira.
- `cronos_v7.py` (`cabin_cutters`) faz três lâminas de corte. Cada uma é um campo de altura numa grade de 10 × 3 mm e entra em `boolean_full` como DIFFERENCE:
  - **vidro lateral (tumblehome):** acima de um degrau, x ≤ c0(Y) + k(Y)·Z, limitado à borda externa do vidro no topo. A reta de cada coluna passa por (borda externa, base do vidro) e (borda interna, topo);
  - **para-brisa:** y ≤ F(Z) − dY(X, Z), com F o perfil do próprio casco em x = 1 mm. O recuo dY é o medido na base e no topo do vidro;
  - **vigia:** o mesmo pela traseira.
- O retrovisor perde a parte do lado de dentro do vidro, porque a borda interna dele (X = 701 mm) é o limite da extração e não uma linha do desenho. Os parâmetros e as regras estão nos comentários do código.

**Tentativas e causas** (cada uma foi rodada e conferida com `--etapa 5`):

1. **Recuo relativo ao centro, filtro de 60% nas linhas e degrau pela base bruta. REPROVADA.**
   - Desvios no topo: para-brisa +5,8 cm, vigia +4,3 cm, janelas +8,7 cm.
   - **Lascas nas pontas das janelas.** O degrau era interpolado entre os cantos das janelas e subia nos vãos das colunas. Os quadriláteros entre colunas da grade também o subiam. Os pontos da zona caíam no ombro (X = 847 mm).
   - **Para-brisa no centro.** O recuo do centro estava contaminado pelo entalhe do topo do para-brisa, a caixa do retrovisor interno, que aparece na frente e no topo.
   - **Pontas sem recuo.** O filtro de 60% tirava as linhas das pontas dos vidros.
2. **Degrau, pontas e recuo corrigidos. REPROVADA.**
   - Correções: degrau = mínimo entre a cintura das colunas internas e a base bruta, menos 6 mm, e o menor a até uma coluna da grade; recuo absoluto, mantido no entalhe; todas as linhas.
   - Para-brisa no topo: −3,3 cm, no entalhe.
3. **Recuo próprio no entalhe. REPROVADA.**
   - O para-brisa no topo passou: −0,6 / +0,7 cm.
   - O recuo mantido acima do vidro cortou a crista do teto: silhueta lateral −1,5 cm.
   - Com o recuo caindo a zero em 150 mm acima do topo, o teto avançou sobre o vidro onde o recuo é grande: para-brisa −5,5 cm na frente e −7,5 cm no topo.
   - Correção: a face cortante nunca volta para fora subindo em Z (mínimo e máximo acumulados).
4. **Inclinação por coluna no vidro lateral.** O canto dianteiro tem k de −0,55 a −1,2; o resto, cerca de −0,25.
   - Mantida à frente do vidro, a inclinação do canto cortou o braço do retrovisor: silhueta frontal −6,0 cm em X = 857 mm, Z = 1.039 mm.
   - Correção: à frente do vidro, a reta mediana da porta; recorte do retrovisor só onde há vidro e até a borda externa do vidro.
5. **Pé do retrovisor (Y = 463 a 469 mm).** O lado tem vidro de Z = 1.004 a 1.032 mm e acima de 1.135 mm, com um vão entre eles; o topo mostra a faixa contínua até X = 760 mm.
   - Correção: a borda externa do topo forma par com a base do trecho de cima, e a face fica limitada à borda externa.
   - Janelas no topo: −1,9 / −1,5 cm. **Atual.**

**Pedido do proprietário durante a etapa: farol na vista de cima.** A zona `topo/farol` entrou em `ZONAS` só para conferência:
- método `farol`;
- caixa (118, 482, 213, 556);
- semente (150, 518);
- combinação simétrica, como as outras.

É a faixa hachurada no canto dianteiro, de X = 488 a 772 mm e Y de cerca de 1.490 a 1.955 mm. A marca d'água cruza a região e não entra: a tinta é L < 0,60.

**Resultado atual: REPROVADA** (modelo menos blueprint; tabela completa em [etapa-5/relatorio.md](etapa-5/relatorio.md)):

| Vista | Item | Blueprint → modelo (cm) | Modelo → blueprint (cm) | Situação |
|---|---|---:|---:|---|
| lado / topo / frente | silhuetas | −1,4 / +1,0 / +2,0 | −1,1 / +0,9 / +1,7 | ok (frente no limite) |
| frente | para-brisa, grade, farol | até +0,2 | até +0,4 | ok |
| lado | janelas | +0,2 | −0,4 | ok |
| traseira | vigia | +0,2 | −0,4 | ok |
| topo | para-brisa | −0,6 | +0,7 | ok |
| topo | vigia | −1,2 | −1,2 | ok |
| topo | janelas | −1,9 | −1,5 | ok |
| lado | lanterna | +3,0 | +7,0 | **acima** |
| traseira | lanterna | +3,5 | +7,0 | **acima** |
| topo | lanterna | −11,5 | +10,1 | **acima** |
| topo | farol | −35,6 | +13,4 | **acima** |

**Medição depois** ([etapa-5/medicao-cabine.md](etapa-5/medicao-cabine.md)):
- médias de −0,2 a +0,1 cm;
- máximos de +1,3 a +2,6 cm, em estações isoladas nas pontas dos vidros (para-brisa em X = 606 mm, vigia em X = 559 mm, janela em Y = 533 mm).

A medição é diagnóstico: o critério da etapa é a conferência das zonas nos renders, que passa nesses pontos.

**Causa do que falta: a quina do casco** (CONFIRMADO nos renders das zonas).

- **Farol.** O desenho de topo mostra o farol como uma faixa longa que sobe pelo para-lama, até cerca de 0,6 m atrás da frente. Para isso, a quina dianteira do carro precisa ser mais baixa e inclinada que a do casco visual. No modelo, a zona projetada da frente fica só na face dianteira (Y ≈ 2.070 mm).
- **Lanternas.** Mesmo caso na quina traseira, já registrado em V7-07.

**Limitações.**

- Que a borda interna da faixa no topo seja a borda de cima do vidro é HIPÓTESE.
- O pé do retrovisor e o entalhe do para-brisa têm regras locais, descritas no código.
- A silhueta frontal está em 2,0 cm, no limite, e não mudou com os cortes.
- A carroceria tem 85.574 faces e o `.blend`, 4,6 MB.
- **Cuidado do proprietário:** os contornos de zona do farol vêm de uma prévia de cerca de 5,9 mm/px e são escadas de pixels. Usados como linhas de corte, precisam ser suavizados primeiro.

## Reprodução

Na pasta `v7-blueprint`, com o Blender do projeto (`tools/blender/blender-4.5.17-windows-x64/blender.exe`):

```text
blender.exe -b --factory-startup --python blueprint.py -- ../referencias/blueprints/tb-cronos-drive-plus-2023-wm.jpg local/blueprint blueprint.json
blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 1
blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 2
blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 3
blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 4
blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 5
blender.exe -b --factory-startup --python medir_cabine.py
```

O último comando mede o casco da etapa 5 contra as linhas da cabine e grava `etapa-5/medicao-cabine.json` e `.md`.

O primeiro comando calibra o blueprint e grava `blueprint.json`. O arquivo traz escalas, âncoras, perfis em mm, contornos, rodas, caixas de roda, retrovisores, antena e contornos das zonas de material. O comando também grava as máscaras em `local/blueprint/`, inclusive as das zonas (`zona-<vista>-<zona>.npy`), e as imagens de conferência das zonas (`zonas-<vista>.png`). Essas imagens contêm pixels do blueprint. Os outros geram `cronos-v7.blend` com a cena da etapa pedida (rode na ordem: a máscara de topo limpa muda os itens fora do escopo das etapas anteriores), renderizam as três vistas e gravam `etapa-N/relatorio.json` e `etapa-N/relatorio.md`. O `.blend` fica com a última etapa rodada. Cada execução leva cerca de 20 s.

| Arquivo | Função |
|---|---|
| [imgutil.py](imgutil.py) | Leitura e gravação de imagens pelo Python do Blender, sem PIL |
| [blueprint.py](blueprint.py) | Calibração, máscaras limpas (lateral sem antena e sem tinta abaixo do solo; topo e frente sem retrovisores; frente sem antena) e completas, perfis, meia largura do topo, contornos lateral e frontal, rodas, caixas de roda, retrovisores, antena e zonas de material do blueprint |
| [blueprint.json](blueprint.json) | Medidas e contornos derivados, em mm, sem pixels da imagem |
| [cronos_v7.py](cronos_v7.py) | Cena: referências, rodas, carroceria X+ com Mirror em X e clipping, caixas de roda, retrovisores, antena e zonas de material projetadas |
| [conferir.py](conferir.py) | Renders ortográficos, sobreposições, medidas das rodas (D-02 (a)), desvio de silhuetas e de zonas de material e tabela de diferenças |
| [medir_cabine.py](medir_cabine.py) | Diagnóstico da D-03: distância do casco às linhas da cabine, estação por estação ([etapa-5/medicao-cabine.md](etapa-5/medicao-cabine.md)) |

## Retomada

**Pausado em 08/12/2026:** o modelo em uso é o mestre v5 da revisão 38 (ver o início deste README).

Ponto de partida registrado pelo Claude em 08/12/2026. Na V7-08, a etapa 5 estava reprovada nas quinas. A [V7-09](#v7-09--08122026--retrovisor-vidro-lateral-e-conjunto-traseiro) registra a retomada e a conferência mais recente. O escopo continua o da D-03 (a).

**Próxima tarefa: cortes das quinas, um por vez, com o mesmo método das lâminas da cabine.**

1. **Quina dianteira (farol).**
   - Para cada X do farol, a frente dá Z da base e do topo do farol, e o topo (`topo/farol`) dá Y da frente e de trás da faixa.
   - A face do casco deve passar por (Y da frente, Z da base) e (Y de trás, Z do topo), como no para-brisa: y ≤ F(Z) − dY(X, Z) entre essas linhas, com o recuo caindo acima.
   - **Antes, suavizar os contornos do farol.** São escadas de pixels de cerca de 5,9 mm/px, e o proprietário pediu cuidado com isso.
   - Conferir a silhueta frontal, que está em 2,0 cm, no limite.
2. **Quina traseira (lanternas).** O mesmo, com a traseira (X, Z), o lado (Y, Z) e o topo (X, Y) da lanterna.
3. Rodar `--etapa 5` e `medir_cabine.py`. Registrar cada tentativa aqui e atualizar `SHA256SUMS.txt` da pasta de cima.

**Fora do escopo, sem pedido:** os faróis redondos nos cantos do para-choque (vista frontal, px 924–962 × 235–256) não são zona. O contorno deles fecha sem fechamento morfológico, se o proprietário quiser incluí-los.

**Regras desta pasta:**
- só esta pasta é alterada, nunca `modelar.py` nem os mestres;
- a marca d'água nunca define zona (tinta L < 0,60 e combinação simétrica);
- pixels do blueprint ficam em `local/`, fora do Git;
- se alguma diferença passar de 2 cm, a etapa não avança.

A proposta original da etapa 5 está na seção V7-07.

## V7-09 · 08/12/2026 · Retrovisor, vidro lateral e conjunto traseiro

**Evidência CONFIRMADA** no experimento v7, pelo blueprint calibrado, pelos renders ortográficos e por raios na malha. **Escopo APROVADO** para a correção das quinas e da oclusão do vidro pelo retrovisor.

- **Vidro lateral e retrovisor.** Todas as faces do retrovisor apontavam para o primeiro slot de material, que estava vazio. A remoção desse slot recuperou a carcaça escura. O recorte da janela causado pela oclusão no perfil do blueprint ganhou uma extensão sob o retrovisor. Em `Y = 495 mm` e `Z = 1.065 mm`, um raio lateral encontra a carcaça a `X = 1.013,2 mm` e o vidro a `X = 762,0 mm`. A porção encoberta é inferida do contorno, como permite o perfil. Comparei o resultado com o perfil 826312.
- **Farol.** A lâmina passa pelos limites das vistas frontal e de topo. A mediana e a média móveis suavizam os degraus do blueprint antes do corte. A pequena aba interna do capô cobre a parte vertical da lente em planta.
- **Lanterna e refletor.** As lâminas longitudinal e lateral formam a quina. A face pintada acima da lente permanece recuada. As duas projeções da lente se apoiam na mesma superfície com deslocamento pela normal. A interseção confere se a outra vista vê o ponto ou se a carroceria o encobre. O assento do refletor recua no para-choque. A foto três quartos `uf-1390136-07` serviu para distinguir a lanterna superior do refletor e conferir a junção óptica da traseira.

**Tentativas em Blender 4.5.17 LTS, Windows, em segundo plano**

| Evidência local | Resultado |
|---|---|
| [Primeiro corte dianteiro](local/quina-01/relatorio.md) e [transição inferior](local/quina-02/relatorio.md) | Em planta, a falta de cobertura caiu de 35,6 para 1,7 cm. A sobra projetada caiu de 11,5 para 4,9 cm. |
| [Aba interna dianteira](local/quina-03/relatorio.md) | Farol passou no topo e de frente. Silhuetas mantiveram o limite. |
| [Primeiro corte traseiro](local/quina-04/relatorio.md) e [quina com as duas lâminas](local/quina-05/relatorio.md) | A tampa encobria a lente. O recuo superior e o corte lateral restituíram a faixa em planta. O refletor ainda aparecia como uma linha fora da zona de topo. |
| [Assento dos refletores](local/quina-06/relatorio.md) e [projeções cruzadas](local/quina-07/relatorio.md) | Planta passou. O recorte cruzado aproximou o perfil, com sobras e falhas localizadas no encontro das projeções na traseira. |
| [Recuo inferior na quina](local/quina-08/relatorio.md), [reentrância](local/quina-09/relatorio.md) e [ensaio de aba na lateral](local/quina-10/relatorio.md) | Perfil e planta passaram no nono ensaio. O maior desvio traseiro caiu para 2,74 cm. A aba da décima tentativa deixou um desvio semelhante de 2,72 cm. |
| [Sobreposição maior](local/quina-11/relatorio.md) e [sombreamento contínuo da lente](local/quina-12/relatorio.md) | A vista traseira passou com 1,9 cm. A sobreposição encobriu uma reentrância de perfil, que voltou a falhar com 3,5 cm. As normais contínuas tiraram o aspecto facetado da lente no close. |
| [Recorte subpixel](local/quina-13/relatorio.md) | A lanterna ficou em 1,8 cm de perfil e 1,6 cm de topo. A vista traseira ainda registrou 2,47 cm, em X = −633 mm e Z = 959 mm. |
| [Diagnóstico das falhas pequenas](local/quina-14.log) | O fechamento de laços internos não encontrou aberturas desse tipo nas duas malhas da lente. O resultado ficou idêntico ao do recorte subpixel. O experimento foi retirado do gerador. |
| [Afastamento maior da lente](local/quina-15/relatorio.md) | A vista traseira caiu para 2,34 cm. O contorno de perfil voltou a ultrapassar 2 cm e o close manteve pequenas falhas. O gerador voltou ao afastamento do ensaio 13. |

**Resultado em teste.** O ensaio 13 é a versão selecionada. O vidro lateral passou com até 1,4 cm de perfil e 1,5 cm de topo. Farol e silhuetas passaram. A lanterna passou de perfil e de topo. A única medida acima de 2 cm é a do contorno da lente visto de trás, com 2,47 cm. O close mostra o sombreamento mais contínuo e pequenas falhas junto à borda de encontro. A etapa 5 permanece em teste.

- [Modelo em teste](local/quina-13/cronos-v7.blend) · SHA-256 `cf1a80d65221ed07ea15e16f76b2df0ca011f70bd44ec7b88d63e27d9113fbec`.
- [Perfil](local/quina-13/render-lado.png), [topo](local/quina-13/render-topo.png), [lanterna em três quartos](local/quina-13/render-lanterna-34.png) e [relatório da etapa](local/quina-13/relatorio.md).
- [Medição da cabine](local/quina-13/medicao-cabine.md) com `medir_cabine.py` no mestre em teste. A oclusão e o slot de material do retrovisor foram conferidos no mesmo Blender.
- Gerador `cronos_v7.py`, SHA-256 `58ed3bc216491dd179b6fd29f6bd11bd4185a82fc14b462b6bda1d4babb2cc7d`. Calibração `blueprint.json`, SHA-256 `931b04746ff020e84c4716e9a631009c5a6001c6066f37eb0ef5f87011f4ac93`. A versão anterior da v7 e os arquivos de entrega da v5 foram preservados.

**Próxima tarefa.** Resolver a pequena interrupção da lente em X = −633 mm e Z = 959 mm na vista traseira, mantendo o recorte de perfil. O teste por laços e o aumento do afastamento indicam que a junção entre as projeções precisa ser ajustada na superfície.
