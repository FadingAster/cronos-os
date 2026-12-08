# Cronos MY2024 · reconstrução v6

**Evidência HIPÓTESE quanto à fidelidade final. Trabalho EM TESTE. Escopo APROVADO pelo proprietário em 07/12/2026.** A v6 substitui a geração procedural da v5 por modelagem em gaiola de quads com subdivisão. A v5 continua sendo o modelo entregue até a v6 superá-la nas comparações por ângulo e passar na validação. [Decisão](../../../../../../docs/DECISIONS.md#reconstrução-do-modelo-3d-do-cronos-em-07122026) · [Versão arquivada](../../../../../../tools/blender/cronos-v5-procedural-final) · [Acervo](../REFERENCIAS.md)

## Método

- **Gaiola:** a carroceria é uma gaiola de quads da metade esquerda. O modificador Mirror fecha a outra metade, e a subdivisão Catmull-Clark é aplicada por cima. Gerado por [casca.py](casca.py), que roda no Blender e não reinicia a cena.
- **Seções:** cada seção tem 14 pontos com papel fixo: piso, soleira, porta inferior, ponto mais largo, porta superior, ombro, cintura, vidro, calha do teto e centro. Entre eles há um spline Catmull-Rom centrípeto com densidade fixa. O spline se quebra nas linhas de caráter, e os loops correspondentes recebem vinco de subdivisão: soleira 0,55, ombro 0,35, cintura 0,85 e calha 0,75.
- **Dados de entrada:** as estações vêm das tabelas `BODY` e `CABIN` e dos recuos de frente e traseira por altura calibrados na v5. Só os dados foram reaproveitados, não a geometria.
- **Pontas:** frente e traseira fecham em superelipses em planta, até uma linha central. Assim não há tampas nem polos no meio das superfícies. Ajustei os parâmetros por raios contra a v5 em 40 pontos por ponta, entre z = 0,40 e 0,80 m. Frente: 0,30 m e expoente 2,2, com desvio médio de 17 mm e máximo de 44 mm. Traseira: 0,34 m e expoente 2,4, com desvio médio de 8 mm e máximo de 26 mm.
- **Recortes:** caixas de roda, vidros e juntas entram como booleanos exatos sobre a superfície já subdividida. Isso dá bordas limpas, em vez de regiões de material trianguladas.

## Estado em 07/12/2026

Etapa 1, casca: **EM TESTE.** O perfil está ajustado à foto oficial, mas planta, frente e traseira ainda não foram conferidas. A casca mede 1.722,5 × 4.364,5 × 1.510 mm. Tem 96 anéis de 37 pontos, cintura e calha vivas e caixas de roda recortadas. [Prévia inicial](previa-casca-etapa1.png) · [Prévia após o ajuste de perfil](previa-casca-etapa1b.png)

### Ajuste do perfil (OS-HMI-3D-11)

- **Referência:** [stellantis-my23-826312.jpg](../referencias/oficial/stellantis-my23-826312.jpg), perfil esquerdo de estúdio, MY23. A carroceria é a mesma do MY24, mas acabamentos podem variar.
- **Câmera reconstruída (PROVÁVEL):** centros das rodas nos pixels (298,3; 536,7) e (885,3; 534,0), 587 px para o entre-eixos de 2,521 m no plano das rodas. Pontas nas colunas 119,9 e 1099,6 para 4,364 m no plano central. Resultado: câmera a 20,4 m da lateral, Y = 0,043 m, Z = 0,90 m, foco de 4580 px, centro óptico em (600; 392).
- **Método:** [ajuste_silhueta.py](ajuste_silhueta.py) dispara raios pela câmera reconstruída. Para cada coluna, ou linha nas pontas, procura de fora para dentro o primeiro pixel que atinge a casca, com passo de 2 px e refino até 0,25 px. Compara com as bordas da foto, extraídas por gradiente com limiar 0,03 em [silhueta-826312.json](silhueta-826312.json). A primeira versão usava bisseção direta e falhava, porque os raios passam pelas caixas de roda e sob o carro.
- **Saídas:** [ajuste-casca.json](ajuste-casca.json) com as diferenças em mm, e [ajuste-casca.png](ajuste-casca.png) com a foto em azul e o modelo em vermelho.

**Diferenças encontradas antes do ajuste:**

- vigia e coluna C entre 40 e 100 mm abaixo da foto, em u = 3,1 a 3,85 m;
- tampa do porta-malas entre 20 e 45 mm abaixo;
- traseira de 50 a 105 mm para fora entre a lanterna e o para-choque;
- canto superior do nariz à frente e acima da foto: o capô deve descer até o farol;
- capô entre 15 e 30 mm abaixo em u = 0,6 a 1,0 m.

**Correções em [casca.py](casca.py):**

- `CABIN`: centro e calha do teto elevados de u = 2,955 a 3,865 m.
- `BODY`: capô em u = 0,65 e 0,843; deque traseiro em 3,73, 4,025 e 4,215.
- `NOSE_SETBACK` e `TAIL_SETBACK` refeitos pela foto. Depois foram deslocados 10,5 mm (frente) e 12,5 mm (traseira) para fora, para que a casca subdividida mantenha os 4.364 mm da ficha.

| Silhueta (desvio absoluto) | Média antes | Média depois | Máximo depois |
|---|---|---|---|
| Topo, 92 colunas entre u = 0,05 e 4,25 m | ≈ 35 mm | 13 mm | 36 mm |
| Frente, z ≈ 0,29 a 0,91 m | ≈ 40 mm | 15 mm | 42 mm |
| Traseira, z ≈ 0,29 a 1,09 m | ≈ 50 mm | 16 mm | 42 mm |

No topo, ficaram fora da conta a antena (u ≈ 3,03 m) e os cantos extremos (u < 0,05 e > 4,25 m), onde a borda da foto é o para-choque visto de cima.

**Limitações:**

- A foto dá teto a 1.528 mm. O modelo mantém 1.511 mm, pela ficha, por isso o teto fica de 10 a 20 mm abaixo da foto. A diferença de cerca de 1 % está dentro da incerteza da câmera reconstruída.
- Só o perfil esquerdo foi conferido. A planta, a frente e a traseira continuam com as superelipses ajustadas contra a v5, e na prévia 3D as pontas ainda parecem volumosas, com ondulações na tampa traseira.

**Tabelas v5 substituídas, preservadas para histórico:**

```
NOSE_SETBACK = ((.19,.048),(.25,.025),(.32,.030),(.365,.015),(.431,0),(.51,.012),
                (.595,.025),(.69,.039),(.79,.058),(.85,.067),(1.2,.12))
TAIL_SETBACK = ((.23,.078),(.32,.046),(.355,.038),(.41,.015),(.525,0),(.56,.005),(.62,.027),
                (.70,.053),(.82,.058),(.93,.034),(1.015,.025),(1.105,.042),(1.145,.062),(1.4,.12))
CABIN centro/calha antes: 2.955 1.483/1.429, 3.155 1.442/1.377, 3.341 1.365/1.286,
                    3.545 1.250/1.177, 3.780 1.142/1.082, 3.865 1.122/1.067
BODY topo/borda antes: 0.650 .953/.909, 0.843 .991/.937, 3.730 1.129/1.054,
                       4.025 1.118/1.040, 4.215 1.114/1.025
```

### Reanálise do perfil (OS-HMI-3D-12)

**Motivo.** O ajuste OS-HMI-3D-11 foi feito e medido contra a mesma foto. Esta rodada confere a casca contra outras duas fotos de perfil e verifica a qualidade das superfícies.

**Ferramenta.** [ajuste_silhueta.py](ajuste_silhueta.py) passou a tratar várias fotos:

- **Câmera de cada foto:** resolvida a partir dos centros das rodas, medidos à mão em recortes ampliados com grade, e das pontas da carroceria.
- **Bordas:** só entra o componente conexo que contém as rodas. Ruído e vinheta do fundo ficam de fora.
- **Hipóteses de câmera:** plano do cubo a 0,73 m do centro, centro óptico no meio da imagem, sem guinada.
- **Sinais:** no topo, positivo é modelo acima da foto. Nas pontas, positivo é modelo além da foto.
- **Saídas:** `ajuste-826312`, `ajuste-viasul` e `ajuste-my26`, em `.json` e `.png`.

Os arquivos `ajuste-casca.*` são da rodada anterior, feita com a câmera manual de 20,4 m.

| Foto | Câmera resolvida |
|---|---|
| [826312](../referencias/oficial/stellantis-my23-826312.jpg), oficial MY23, usada no ajuste | D = 21,7 m, foco 4890 px, z = 0,90 m |
| [viasul-perfil](../referencias/viasul-perfil.webp), provável oficial, independente | D = 23,7 m, foco 4384 px, z = 0,93 m |
| [MY26 lateral](../referencias/oficial/fiat-site-my26-fiat-cronos-lateral.webp), oficial, frente diferente | D = 16,4 m, foco 3980 px, z = 0,73 m |

**Mediana do topo, em mm (positivo = modelo acima da foto):**

| u (m) | 826312 | Viasul | MY26 |
|---|---|---|---|
| 0,30–0,70 (capô) | −21 | −58 | −63 |
| 0,70–1,10 (capô e cowl) | −27 | −54 | −64 |
| 1,10–1,60 (para-brisa) | 1 | −28 | −36 |
| 2,10–2,90 (teto) | −31 a −34 | −39 a −40 | −46 a −47 |
| 3,15–3,50 (coluna C) | −33 | −35 | −34 |
| 3,85–4,10 (tampa) | −34 | −26 | −31 |

**Soleira medida à mão.** Linhas 548, 434 e 571, lidas em recortes com grade. Nas três fotos, a soleira está 21, 26 e 22 mm acima da do modelo.

**Observações:**

1. **Carroceria deslocada para cima (PROVÁVEL).** Nas três fotos, a carroceria está cerca de 24 mm mais alta em relação às rodas do que no modelo. Soleira e teto se deslocam juntos, então o deslocamento é vertical e não de forma. Com o teto em 1.511 mm pela ficha, as fotos indicariam cerca de 1.535 mm. Causas possíveis, não verificadas:
   - altura de suspensão dos carros de imprensa;
   - pneus de outra medida nas versões fotografadas (16" e 17");
   - critério de medição da ficha.
   É uma **divergência entre a ficha e as fotos**, mantida em aberto. O modelo segue a ficha até decisão do proprietário.
2. **Perfil (PROVÁVEL).** Descontado o deslocamento, teto, coluna C e tampa ficam entre 0 e 13 mm abaixo nas três fotos.
3. **Capô (HIPÓTESE).** Descontado o deslocamento, as duas fotos independentes ainda mostram o capô de 28 a 42 mm abaixo. A 826312 não mostra isso, e foi a foto usada no ajuste. Não corrigi, porque as fotos discordam entre si.
4. **Pontas.** A traseira fica de 14 a 30 mm além da foto, entre z = 0,28 e 1,10 m, na 826312 e na Viasul. Na MY26, de 42 a 97 mm, mas o para-choque MY26 pode ser outro. A frente fica entre 0 e 29 mm até z = 0,70 m. Acima disso, a ponta medida é o próprio capô, então a diferença repete o item 3.
5. **Incerteza do método.** A 826312 dá 13 mm de desvio médio no topo com a câmera manual e 23 mm com a resolvida, porque D passou de 20,4 para 21,7 m. Diferenças de até cerca de 20 mm estão dentro da incerteza das hipóteses de câmera.
6. **Superfícies.** Com matcap de reflexo ([zebra](zebra-casca-etapa1b.png)), as laterais mostram faixas longas e contínuas. Frente e traseira mostram faixas finas e emaranhadas, sinal de curvatura irregular nas tampas de superelipse. Verifiquei que não há anéis dobrados: o `u` decresce de forma monotônica em todas as 37 linhas longitudinais. A causa provável é a tabela de recuo por altura, com muitos pontos próximos e valores que sobem e descem. Ela aplica o recuo ponto a ponto, o que cria variação rápida entre anéis vizinhos.

### Teste de continuidade (OS-HMI-3D-13)

O proprietário decidiu continuar na v6 com um teste curto. A v6 seria corrigida nas pontas e ganharia as aberturas; depois, v5 e v6 seriam comparadas na mesma câmera e luz. Se a carroceria da v6 não ficasse claramente melhor, a recomendação seria voltar à v5.

**1. Pontas: FEITO.** Em [casca.py](casca.py), cada linha longitudinal das tampas usa agora um recuo único, tirado na altura do seu ponto na seção extrema. A tabela de recuo é suavizada por gaussiana com `SETBACK_SIGMA` = 0,02 m. A frente perdeu as faixas emaranhadas na zebra.

| Foto | Antes (topo / frente / traseira, mm) | Depois |
|---|---|---|
| 826312 | 23 / 37 / 25 | 23 / 36 / 25 |
| Viasul | 35 / 68 / 23 | 35 / 68 / 22 |
| MY26 | 42 / 78 / 64 | 42 / 78 / 64 |

O perfil não mudou com a correção, e o comprimento ficou em 4.362,9 mm.

**2. Aberturas: FEITO em parte.** [aberturas.py](aberturas.py) recorta as janelas laterais, o para-brisa e a vigia com os contornos da v5 medidos no perfil oficial. Vidros e moldura preta são cópias da casca deslocadas pela normal, e o divisor do vidro traseiro é uma peça separada. A face interna da carroceria fica escura até a etapa de interior. [Prévia](previa-aberturas-etapa2.png). As caixas de roda continuam sem aba e sem revestimento.

**3. Comparação: a v6 está PIOR.** A câmera é a `dianteira-34` da própria v5, em EEVEE com 16 amostras. [v5](comparacao-dianteira34-v5.png) · [v6](comparacao-dianteira34-v6.png)

Mesmo comparando só a carroceria, a v6 perde:

- **Frente:** quadrada em planta, uma parede vertical. O capô não afina, e os cantos não recuam como no carro.
- **Laterais:** lisas. O vinco da cintura e o ombro quase não aparecem.
- **Cabine:** o para-brisa ainda se funde ao capô sem a linha do cowl.

A v5 tem os volumes da frente, as linhas laterais e todos os detalhes.

**Conclusão (CONFIRMADO para esta câmera):** pelo critério combinado, a carroceria da v6 não superou a da v5. O ajuste de perfil por medição deu certo. A construção da forma em 3D por seções e superelipses, não.

## Critérios de aceitação da carroceria

**Decisão de escopo: SUGERIDO, aguardando aprovação do proprietário.** Os critérios saem das falhas observadas no teste OS-HMI-3D-13. A v6 só substitui a v5 se cumprir todos. Cada critério é conferido com evidência registrada neste arquivo.

1. **Frente em planta.** Os cantos da frente recuam, e o capô afina para a frente.
   - Referência: [desenho cotado](../referencias/fiat-cvt-cotas-p21.jpg), vista superior.
   - Conferência: no ângulo ¾ da [826318](../referencias/oficial/stellantis-my23-826318.jpg) e na câmera `dianteira-34`, a frente não pode parecer uma parede vertical nem caixa.
2. **Traseira em planta.** Os cantos recuam até as lanternas, com o mesmo método e conferência no ângulo ¾ traseiro (`viasul-traseira-34`).
3. **Linhas laterais.** O ombro, que vai do farol à lanterna e passa acima das maçanetas, e o vinco da cintura aparecem como linhas nítidas no render. A posição confere com o perfil oficial: diferença menor que 15 mm na altura da linha, no plano das rodas.
4. **Cowl e base dos vidros.** O para-brisa encontra o capô numa linha definida, e a vigia encontra a tampa do porta-malas da mesma forma. Nada de transição derretida.
5. **Superfícies.** Na zebra, faixas contínuas em todos os painéis, sem emaranhado nem bicos. Mudança brusca de curvatura só onde houver vinco intencional.
6. **Perfil.** Desvio médio de até 20 mm no topo e nas pontas, nas três fotos de perfil (826312, Viasul e MY26), descontado o deslocamento vertical da divergência de altura. Esse limite é a incerteza do método.
7. **Cotas da ficha.** Comprimento 4.364 mm, largura 1.726 mm, altura 1.511 mm e entre-eixos 2.521 mm, com tolerância de 5 mm. Isso vale enquanto o proprietário não decidir a divergência de altura.
8. **Comparação final.** Na câmera `dianteira-34` e na de perfil, com a mesma luz, a carroceria da v6, comparada só com a carroceria da v5, precisa ser julgada melhor pelo proprietário.

**Dados da ficha CVT** ([fiat-cvt-cotas-p21](../referencias/fiat-cvt-cotas-p21.jpg), CONFIRMADO para o Drive 1.3 CVT):

| Medida | Valor |
|---|---|
| Altura vazio | 1.513 mm |
| Altura vazio, com antena | 1.528 mm |
| Altura carregado | 1.461 mm |
| Altura carregado, com antena | 1.467 mm |
| Bitolas | 1.469 e 1.502 mm |
| Altura mínima do solo, vazio | 135 mm |
| Balanços dianteiro e traseiro | 843 e 1.000 mm |

A ficha MT, usada no modelo, dá 1.511 mm, bitolas de 1.463 e 1.500 mm e altura mínima do solo de 155 mm.

Entre vazio e carregado, a altura varia 52 mm. Isso torna plausível que os 24 mm da divergência com as fotos venham da condição de carga ou da preparação dos carros fotografados, mas não prova. A divergência continua aberta. O desenho da ficha tem uma vista superior pequena, com cerca de 2 cm por pixel, que serve para o critério 1.

Situação em 07/12/2026: atende o 6 em parte (só o topo, descontado o deslocamento) e o 7, exceto o comprimento (4.362,9 mm, dentro da tolerância). **Não atende** 1, 2, 3, 4 e 8. O 5 vale só para a frente, depois da correção.

## Etapas

1. **Casca:** ajustar a silhueta de perfil, frente e traseira por sobreposição com fotos de estúdio de fundo liso. As referências são o [perfil oficial](../referencias/oficial/stellantis-my23-826312.jpg), o perfil direito do [anúncio 1390136](../referencias/terceiros/uf-1390136-09.jpg) e a [frente MY23](../referencias/oficial/fiat-br-2023-ahj-cor-249.png). A métrica é a área de diferença entre a máscara do render ortográfico e a máscara da foto, com escala dada pelo entre-eixos.
2. **Aberturas:** vidros com espessura, moldura preta e borracha; para-brisa e vigia; caixas de roda com aba e revestimento.
3. **Painéis:** juntas recortadas de verdade em capô, portas, para-lamas, tampa do porta-malas e para-choques, com folgas de 3 a 4 mm e bordas dobradas.
4. **Frente e traseira:** grade, faróis com refletores e lentes, tampões de neblina, tomada inferior, lanternas em duas partes, emblemas, placa e sensores.
5. **Detalhes laterais:** retrovisores com repetidor, maçanetas embutidas, antena, palhetas e tampa do tanque à direita.
6. **Rodas e pneus:** perfil 185/60 R15 com flanco, banda e calota ou roda de liga, conforme a unidade do proprietário.
7. **Interior** visível pelos vidros.
8. **Materiais e cena de apresentação** com o HDRI do Blender (`datafiles/studiolights/world`).
9. **Integração:** novo `modelar.py`, GLB para a HMI, adaptação do `validar.py` mantendo a verificação de cotas e substituição da v5.

**Situação em 07/12/2026, depois da retomada abaixo:** a v6 está **PAUSADA**. O proprietário aprovou voltar à v5 como base. A ferramenta de medição desta pasta passou a corrigir a v5 ([OS-HMI-3D-14](../README.md#os-hmi-3d-14--07122026--volta-à-v5-e-correção-do-perfil-por-medição)). A retomada abaixo fica como histórico.

**Retomada (substituída):** a v6 continua, por decisão do proprietário. Próximo passo: critério 1, frente em planta.

1. Medir no desenho cotado `fiat-cvt-cotas-p21` o contorno da frente em planta, na altura do capô e do para-choque.
2. Substituir a tampa em superelipse de profundidade única por larguras que afinam por estação nos primeiros 0,6 m, com recuo dos cantos diferente por altura.
3. Conferir na `dianteira-34` e contra a 826318.

Depois vêm o critério 3 (ombro com vinco forte e posição medida no perfil), o 4 (anel transversal com vinco na base do para-brisa e da vigia) e o 2 (traseira).
