# Pedidos de correção do modelo 3D do Cronos MY2024

Escrito pelo revisor (Claude) para o executor (Codex). **Rodada atual:** conferência da revisão 38 (correções C-1 a C-4), em 08/12/2026, com registro na OS-HMI-3D-39 do README. P-12 e P-13 estão aprovados. **Próximos: P-14 e P-15, com o P-20 opcional, e o [render para o proprietário](#regra-1-o-que-já-está-certo-não-pode-mudar) no fim (item 7).** As rodadas anteriores (OS-HMI-3D-35 e 37) continuam descritas abaixo.

As rodadas anteriores estão no [histórico](#histórico-rodadas-anteriores), no fim do arquivo. O texto delas foi mantido; só ganharam as marcas de situação.

Cada afirmação traz o atributo de evidência:

- **CONFIRMADO:** medido na malha ou em duas ou mais fotos;
- **PROVÁVEL:** uma fonte ou uma inferência;
- **estimativa:** valor de partida que as fotos não medem.

## Papéis

- **Executor (Codex):** é o único que altera `modelar.py`, gera o mestre e usa a ponte MCP do Blender.
- **Revisor (Claude):** não altera `modelar.py` nem o mestre. Confere cada revisão num Blender separado, em segundo plano, e registra os pedidos aqui. É o único que altera `conferencia/alvos.json` e `conferencia/zonas.json`.
- **Proprietário:** decide a prioridade, as decisões marcadas como D-xx e libera cada rodada.

Ao terminar um pedido, registre a entrada OS-HMI-3D-NN no README. Na [tabela de situação](#situação-dos-pedidos), marque o pedido como **FEITO NA OS-HMI-3D-NN**, sem apagar o texto do pedido.

## Regra 1: o que já está certo não pode mudar

Na rodada anterior, a correção da linha de caráter afinou a silhueta das portas de 6 a 9 mm por lado. A largura total continuou em 1.726 mm, e por isso a falha não apareceu nas cotas. Para não repetir, toda revisão passa pelo comparador. O método está em [conferencia/README.md](conferencia/README.md).

1. **Base desta rodada:** `tools/blender/cronos-v5-lisura-lateral/revisor/medicao.json`, medição em formato 3 da revisão 38, SHA-256 do mestre `5b3e1327c8ce13f070c1a066aecd57e82f1f58bca1bf23485da9d9cf553a33d9`. As fotos rápidas da base, em luz de estúdio e rasante e com as vistas `paralama-*`, estão em `tools/blender/cronos-v5-lisura-lateral/revisor/fotos/`. As bases anteriores ficam no histórico: revisão 36 (`cronos-v5-silhueta-linha/revisor`, OS-HMI-3D-37) e revisão 35 (`cronos-v5-linha-carater`, OS-HMI-3D-35).
2. **Declare só os pedidos que vai fazer.** Cada pedido abaixo diz as zonas que libera (definidas em `zonas.json`) e os alvos que passam a ser obrigatórios (definidos em `alvos.json`).
3. **Depois de gerar o mestre, rode:**

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\projects\os\hmi\assets\cronos-2024\conferencia\conferir.ps1 `
       -Mestre tools\blender\<frente>\revisao\cronos-2024.blend `
       -Saida tools\blender\<frente>\conferencia `
       -Base tools\blender\cronos-v5-lisura-lateral\revisor\medicao.json `
       -Pedidos P-14,P-15 -Rapido
   ```

   Declare em `-Pedidos` exatamente os pedidos da revisão, por exemplo `P-14,P-15,P-20` se fizer a lanterna junto. Use as luzes da base (`estudio,rasante`, que é o padrão) para o painel ter todos os pares. Se quiser zebra, rode `fotos.ps1 -Modo zebra` à parte.

4. **Só entregue com `CONFERÊNCIA: PASSOU`.** Fora das zonas dos pedidos declarados, qualquer mudança acima da tolerância reprova, mesmo que pareça melhora.
5. **Conflito:** se um pedido só passa mudando uma trava, um alvo ou uma zona, pare. Escreva o conflito na seção do pedido e não edite `alvos.json` nem `zonas.json`.
6. **Registro:** no README, cole o resumo de `conferencia.md` (travas, alvos e regressão) e o link de `fotos/painel/painel.md`. Rode `validar.py` antes das imagens de entrega, como de costume.
7. **Render para o proprietário (pedido do proprietário em 08/12/2026, vale para toda rodada).** No fim das modificações, depois de `CONFERÊNCIA: PASSOU` e do `validar.py`, gere as imagens de estúdio do mestre da rodada para o proprietário ver o carro:

   ```powershell
   tools\blender\blender-4.5.17-windows-x64\blender.exe -b --factory-startup `
       --python projects\os\hmi\assets\cronos-2024\modelar.py -- --render-only --out tools\blender\<frente>\revisao
   ```

   - **O que faz:** `--render-only` abre o mestre da pasta e renderiza as seis vistas do estúdio de prévia em `tools/blender/<frente>/revisao/renders/`: `dianteira-34`, com 1.920 px, e `traseira-34`, `perfil`, `superior`, `dianteira` e `traseira`, com 1.440 px. Não salva o mestre.
   - **Não use** `--out` na pasta do asset, nem copie as imagens para `renders/` da entrega sem aprovação.
   - **No README:** ponha os links das seis imagens na entrada da rodada. Na mensagem final, dê ao proprietário o caminho de `renders/`.
   - **Uma rodada de conferência não substitui o render:** as fotos de `-Rapido` têm meia resolução e luz de inspeção.
   - **Tempo:** dê ao comando no mínimo 10 min de limite, ou rode em segundo plano e espere terminar. No teste do revisor, uma execução sozinha deve levar de 4 a 5 min (estimativa). Se o limite cortar o terminal, o Blender pode continuar rodando. Confira se não há outro render na mesma pasta antes de repetir, porque duas execuções juntas gravam por cima uma da outra.

### Travas (não mudam em nenhum pedido)

| Id | Medida | Valor | Fonte |
| --- | --- | --- | --- |
| T-01 | Comprimento da carroceria | 4.364 ± 2 mm | Ficha Drive 1.3 MT MY2024 |
| T-02 | Largura da carroceria | 1.726 ± 1 | Ficha |
| T-03 | Largura sem retrovisores (nenhuma peça além da carroceria) | 1.726 ± 1 | Ficha |
| T-04 | Altura sem antena | 1.511 ± 1 | Ficha |
| T-05 | Entre-eixos | 2.521 ± 0,5 | Ficha |
| T-06 e T-07 | Bitolas | 1.463 e 1.500 ± 0,5 | Ficha |
| T-08 e T-09 | Balanços | 843 e 1.000 ± 2 | Manual 60351682 |
| T-10 | Largura com retrovisores e repetidores | 1.980 ± 3 | Manual 60351682 |
| T-11 e T-12 | Pneu 185/60 R15 | 603 ± 1,5 e 185 ± 2 | Ficha |
| T-13 e T-14 | Altura dos centros das rodas | 301,5 ± 1 | Raio do pneu |
| T-15 | Pneus no piso | z = 0 ± 0,5 | Convenção |
| T-16 | Altura mínima do solo | 155 ± 3 (local: D-01, no P-17) | Ficha |
| T-17 | Cintura em planta | 1,5 a 3,0% | OS-HMI-3D-30 |
| T-18 | Silhueta em planta por estação | Revisão 30: portas ± 1,5; topos dos arcos de 858 a 863; transições ± 2,5 | OS-HMI-3D-30 |
| T-19 | Simetria entre os lados | ≤ 1,5 mm | Modelo simétrico |
| T-20 | Raio da caixa de roda dianteira | 352, 364, 372, 362 e 350 mm a −80°, −40°, 0°, 40° e 80°, ± 4 | 826312 e MY26 conferem |
| T-21 | Lisura da pintura da lateral E (u 0,55 a 3,95; z 0,60 a 1,08) | Desvio à corda ≤ 3,0 mm ao longo de u (±25 mm) e concavidade ≤ 3,0 mm ao longo de z (±20 mm) | OS-HMI-3D-37. Revisão 30: 1,33 / −0,67 / −0,76 |

### Situação da base desta rodada

**Revisão 38, conferida na OS-HMI-3D-39.** Comando do revisor: `conferir.ps1` na revisão 38, contra a base da revisão 36, com P-12 e P-13 declarados. Relatório em `tools/blender/cronos-v5-lisura-lateral/revisor/conferencia.md`. Resultado: **PASSOU**.

- T-01 a T-21 passam. A lisura deu +1,45 / −1,35 / −1,22 mm, sem nenhum grupo acima de 2 mm.
- A-13a a A-13f passam.
- Regressão: 3.009 diferenças, todas dentro das zonas.
- A medição do revisor é idêntica à do executor (SHA-256 `a05de2468866160e…`).
- `validar.py` passou, com zero triângulos degenerados.

**Revisão 36 (OS-HMI-3D-37, histórico).** Comando do revisor: `conferir.ps1` na revisão 36, contra a base da OS-HMI-3D-35, com P-12 e P-13 declarados. Relatório em `tools/blender/cronos-v5-silhueta-linha/revisor/conferencia.md`. Resultado: **FALHOU** em 3 itens, todos da trava nova T-21.

- T-21a: 7,70 mm (limite 3,0).
- T-21b: −8,57 mm (limite −3,0).
- T-21c: −8,58 mm (limite −3,0).
- As demais travas passam: T-17 com 2,43% e T-18 em 152 de 152 estações.
- A-13a a A-13f passam.
- Regressão: 4.972 diferenças, todas dentro das zonas de P-12 e P-13.

Na rodada anterior, a base em andamento falhava em T-17, T-18 e A-13 (OS-HMI-3D-35).

## Situação dos pedidos

| Pedido | Assunto | Situação |
| --- | --- | --- |
| P-01 e P-02 | Relevo sobre as rodas e ombro traseiro (texto antigo) | FEITO NA OS-HMI-3D-32. Substituídos pelo P-11. |
| P-03 | Dobra acima da lanterna traseira | ABERTO |
| P-04 | Aresta do spoiler e ondulação da tampa | ABERTO |
| P-05 | Material da moldura e estúdio | ABERTO. Depende de decisão do proprietário. |
| P-06 | Linhas do desembaçador | ABERTO. O valor ±0,66 é **estimativa**: o parâmetro não está em metros, e ±0,76 dá ±0,464 a ±0,478 m na malha. Vale o critério de aceite. |
| P-07 | Tamanho da placa | **CORRIGIDO NESTA RODADA.** Ver o [P-07 revisado](#p-07-revisado--tamanho-da-placa). |
| P-08 | Limpadores rentes ao para-brisa | ABERTO |
| P-09 | Maçanetas | **SUBSTITUÍDO PELO P-14.** As posições e o lado do cilindro estavam errados. |
| P-10 | Juntas em canal e tampa do tanque rente | ABERTO. **Ampliado nesta rodada.** |
| P-11 | Relevo das caixas de roda | EM ANDAMENTO na base. A parte da linha de caráter passou para o P-13. |
| P-12 | Silhueta em planta da revisão 30 | **FEITO NA OS-HMI-3D-38.** C-1 passou na T-21 e nas vistas rasante e zebra. Histórico da reprovação na OS-HMI-3D-37. **Conferido e aprovado pelo revisor na OS-HMI-3D-39.** |
| P-13 | Linha de caráter: altura e perfil do ombro | **FEITO NA OS-HMI-3D-38. Conferido e aprovado pelo revisor na OS-HMI-3D-39**, com o conflito do C-3 resolvido no aceite. O executor tinha marcado EM TESTE: C-2 e C-4 conferidos, C-3 com a geometria ajustada e a última sonda fotográfica em conflito com a faixa de altura. Histórico da reprovação na OS-HMI-3D-37. |
| P-14 | Maçanetas: posição, altura, tamanho e forma | **NOVO** |
| P-15 | Juntas das portas | **NOVO** |
| P-16 | Caixa de roda traseira maior | **NOVO** |
| P-17 | Soleira mais alta e vão sob a carroceria | **NOVO.** O item 2 depende da D-01. |
| P-18 | Bordas inferiores dos para-choques | **NOVO.** Os valores de partida são estimativa. |
| P-19 | Linha da janela na porta traseira | **NOVO** |
| P-20 | Lanterna traseira: ponta dianteira e borda superior no para-lama | **NOVO na OS-HMI-3D-37.** Evidência PROVÁVEL. Pode ir junto com o C-3. |

---

## Correções da revisão 36 (prioridade 1, antes do P-14)

**Veredito do revisor (OS-HMI-3D-37).** A revisão 36 cumpre os números do P-12 e do P-13. Ela também passa no `validar.py`, que o revisor rodou de novo no mestre e no GLB. Mas criou defeitos de superfície visíveis em luz rasante e zebra, que nenhuma trava media. A trava nova **T-21** mede esses defeitos, e a revisão 36 falha nela. P-12 e P-13 ficam **EM TESTE** até C-1, C-2 e C-3 passarem.

**Mantenha:**

- a crista da linha como ponto mais largo das portas;
- as alturas da linha de u 1,40 a 3,69;
- a silhueta da T-18 e a cintura de 2,43%;
- `widest` intacto em `BODY`;
- as maçanetas, que acompanharam a pele: ficaram 29,6 a 29,9 mm salientes sobre ela, contra 28 a 29 mm na revisão 30 e 27 a 28 mm na 35. A meia-largura delas subiu para 858,5 e 862,8 mm porque a pele subiu. A posição é assunto do P-14. A T-03 aceita 1.726 ± 1 mm, isto é, 863,5 mm por lado: a maçaneta traseira fica a 0,7 mm do limite.

**Como conferir:** declare `-Pedidos P-12,P-13` e use a base indicada na Regra 1. As vistas novas `paralama-dianteiro` e `paralama-traseiro` (`fotos.ps1 -Modo rasante,zebra`) mostram os três defeitos. Os recortes e cortes do revisor estão em `tools/blender/cronos-v5-silhueta-linha/revisor/evidencias/`.

### C-1 · Dobras verticais nas pontas dos ombros dos arcos (CONFIRMADO: T-21 e luz rasante)

| u (m) | z (m) | Pior desvio | Onde |
| --- | --- | --- | --- |
| 1,13 a 1,22 | 0,60 a 0,81 | +7,5 mm em u 1,180, z 0,67 | Atrás do arco dianteiro, na frente da junta da porta |
| 3,05 a 3,135 | 0,60 a 0,91 | −8,6 mm em u 3,080, z 0,61 | Na frente do arco traseiro |
| 3,595 a 3,735 | 0,60 a 0,88 | +7,6 mm em u 3,695, z 0,70 | Atrás do arco traseiro, abaixo da lanterna |

Nos mesmos trechos, a revisão 30 não passa de 1,33 mm. A revisão 35 chega a −2,6 mm, só junto da borda do arco, em z 0,60 a 0,68.

**Causa (CONFIRMADO):** leitura de `arch_shoulders` e `side_width` (linhas 141 e 292 a 319 do `modelar.py` 9988569e), conferida avaliando as funções sem gerar o modelo.

- A altura do pico salta de 560 para 782 mm entre as estações 1,15 e 1,21, de 820 para 600 mm entre 3,06 e 3,12 e de 561 para 803 mm entre 3,66 e 3,72.
- A faixa de peso `1-smoothstep(.028,.145,abs(z-pico))` anda junto com o pico: até 240 mm de altura em 60 mm de comprimento.
- Cada estação mistura a lateral com uma parábola centrada noutra altura. A mistura vira uma dobra vertical.

**O que fazer:**

1. **Proposta:** fazer o ombro acompanhar a borda do arco. O peso passa a depender da distância radial ao centro da roda, por exemplo entre o raio da borda + 10 mm e + 150 mm, e não de uma faixa horizontal com o pico interpolado. Não foi testada na malha.
2. **Se mantiver a tabela:**
   - a altura do pico varia no máximo 0,5 mm por mm de u, ou seja, 30 mm em 60 mm;
   - nas pontas, o peso esmaece ao longo de pelo menos 120 mm de u. Hoje esmaece de 1,17 a 1,29, de 2,79 a 2,94 e de 3,89 a 4,00.
3. O alvo continua a ser a série T-18. Nenhuma estação pode depender do corte `min(WIDTH/2, broad)`.

**Aceite:**

- T-21, T-17 e T-18 passam.
- Nas vistas `paralama-*`, em luz rasante e zebra, não aparece dobra vertical junto dos arcos.

### C-2 · Sulco sob a junção do capô, no para-lama dianteiro (CONFIRMADO: T-21c, cortes e luz rasante)

T-21c: −8,6 mm em u 0,95, z 0,93. O grupo vai de u 0,775 a 1,125, em z 0,91 a 0,94. Meia-largura da `Lateral E` (mm):

| u | z | Revisão 35 | Revisão 36 |
| --- | --- | ---: | ---: |
| 0,90 | 0,925 | 836,5 | 820,2 |
| 0,90 | 0,945 | 830,7 | 830,1 |
| 1,00 | 0,935 | 830,1 | 817,6 |
| 1,00 | 0,955 | 823,2 | 823,2 |

Na revisão 36, a lateral entra 10 mm e volta para fora antes de chegar ao capô.

**Causa (CONFIRMADO, com as funções avaliadas sem gerar o modelo):**

- Para u < 1,18, `keep_rim` vale 1.
- A curvatura `(crest-rim_width-slope*rise)/rise**2` sai negativa, de −3,2 a −0,9 entre u 0,80 e 1,10. O `clamp(..., .3, 1.2)` a força para 0,3.
- Com a inclinação fixa de 0,390, o perfil chega ao topo da peça 9 a 22 mm por dentro de `rim_width`.
- `rim_blend` só devolve a largura nos últimos 9 mm (`smoothstep(rim-.009, rim, z)`), e isso abre o sulco.
- A inclinação que fecha sem sulco é de 0,14 a 0,31.

**O que fazer:**

1. Onde `keep_rim` > 0, o perfil acima da linha chega a `rim_width` no topo da peça, sempre decrescente e sem passar por dentro. Por exemplo: `slope = min(.390, (crest-rim_width)/rise)`, com curvatura ≥ 0.
2. A transição para a borda do capô ocupa pelo menos 30 mm.
3. Confira o mesmo caso no fim traseiro, onde `keep_rim` sobe de u 3,36 a 3,58.

**Aceite:**

- T-21c passa.
- Na vista `paralama-dianteiro` com luz rasante, não aparece sulco sob o capô.

### C-3 · Fim traseiro da linha: queda de 54 mm e calombo antes da lanterna (CONFIRMADO: T-21, fotos e luz rasante)

**O que está na malha:**

- `character_line` desce de 1,003 m em u 3,69 para 0,949 m em u 3,80. Ela segue a ponta da `Lanterna E · Para-lama`, que fica em u 3,795 e z de cerca de 0,945.
- `lamp_blend = smoothstep(3.74,3.785,u)*smoothstep(.810,.825,z)` troca a lateral pela anterior em 45 mm de comprimento, em toda a altura acima de 0,825.

**Resultado:**

- T-21 acusa −7,7 mm em u 3,750, z 1,07. O grupo vai de u 3,695 a 3,795, em z 0,96 a 1,08.
- Em luz rasante, aparece um calombo com dobra vertical logo à frente da lanterna. A revisão 35 não tinha esse calombo (recorte `traseira-viasul-r35-r36.png`).

**O que as fotos mostram:** as sondas do executor (`comparacao-fotos.json`) dão as alturas abaixo, em m. Este pedido já indicava o encontro com a borda superior da lanterna, por volta de 1,028 m em u 3,80.

| u (m) | Modelo | Foto 826312 | Modelo | Foto Viasul |
| --- | ---: | ---: | ---: | ---: |
| 3,72 | 0,997 | 1,008 | 0,993 | 0,998 |
| 3,76 | 0,979 | 1,009 | 0,977 | 0,998 |
| 3,80 | 0,952 | 1,026 | 0,956 | 1,009 |

**O que fazer:**

1. A linha não desce até a lanterna: fica entre 1,003 e 1,010 m de u 3,60 a 3,80. A crista recolhe devagar.
2. Enquanto o P-20 não corrige a lanterna, a linha termina sobre ela sem mudar de altura. Esmaeça a saliência ao longo de pelo menos 80 mm, e não a altura.
3. `lamp_blend` passa a ocupar pelo menos 60 mm de u e fica só abaixo da borda inferior da lanterna, em z até cerca de 0,83 m.

**Aceite:**

- T-21 passa.
- Nas sondas da 826312 e da Viasul, a linha fica a no máximo 10 mm da foto de u 3,60 a 3,80.
- A vista `paralama-traseiro` com luz rasante não mostra calombo.

**Conflito verificado na OS-HMI-3D-38.** Em `u = 3,80 m`, a sonda da 826312 lê a borda junto à ponta da lanterna a 1.026 mm. A tolerância de 10 mm permite de 1.016 a 1.036 mm para essa leitura. A faixa de 1.003 a 1.010 mm especificada para a crista termina 6 mm abaixo desse intervalo. No render do mestre, a borda mais contrastada na mesma varredura é a lanterna existente, abaixo da crista. A Viasul também registrou 10,5 mm em `u = 3,72 m` e `u = 3,76 m`, cerca de dois pixels. A medição da malha e as vistas rasante e zebra registram a correção da superfície. O aceite fotográfico permanece em aberto. [Sondas sobre as duas fotos](../../../../../tools/blender/cronos-v5-lisura-lateral/conferencia/comparacao-fotos.json) e [vista traseira em luz rasante](../../../../../tools/blender/cronos-v5-lisura-lateral/conferencia/fotos/paralama-traseiro-rasante.png).

**Resolução do conflito pelo revisor (OS-HMI-3D-39).** O conflito procede, e o erro estava no aceite deste pedido:

- **Em u 3,80, a sonda não lê a linha.** No modelo, ela pega a borda da lanterna, em 954 a 956 mm. Na foto, pega a borda junto à ponta da lanterna. Esse ponto passa para o aceite do P-20.
- **De u 3,72 a 3,76, as duas fotos discordam entre si em cerca de 10 mm:** 1.008 a 1.009 mm na 826312 e 998 mm na Viasul. Uma faixa de ±10 mm por foto é mais apertada que a concordância delas.
- **Aceite substituto:**
  - de u 3,60 a 3,76, a média das diferenças das duas fotos fica dentro de ±5 mm;
  - cada foto fica dentro de 2,5 px. Isso dá 10,7 mm na 826312 (4,27 mm por pixel) e 13,0 mm na Viasul (5,21 mm por pixel).
- **Resultado na revisão 38:**
  - 826312: de 0 a +4 mm;
  - Viasul: de −5 a −11 mm;
  - média: de −4,0 a −0,5 mm.
  - A malha registra a crista entre 1.002,5 e 1.005,0 mm, e a vista `paralama-traseiro` não mostra calombo.
  - **C-3 aprovado.**

### C-4 · Linha 4 a 9 mm abaixo das fotos nas portas (recomendado; já passa na tolerância)

**O que está medido:**

- A-13a passa, mas o modelo fica abaixo do alvo em todas as estações das portas, de 5 a 7,5 mm. Em u 2,50, a linha está em 952,5 mm, para um alvo de 960 ± 8.
- As sondas concordam. Comparando `z` com `z_foto`, a foto fica acima do modelo:
  - na 826312, 4 a 9 mm, de u 2,32 a 2,80;
  - na Viasul, 5 a 12 mm de u 1,40 a 1,92 e até 12 mm de u 2,32 a 2,72.

**O que fazer:** subir a linha 5 mm de u 1,40 a 2,90, mantendo A-13b a A-13f.

### C-5 · Emenda dianteira limitada por corte (aceita como provisória)

`bumper_joint` (linha 785) limita o tubo da emenda a `WIDTH/2 - .00145`, e isso mantém a T-03. A revisão 36 mede 1.725,8 mm.

Fica assim até o P-10 trocar os tubos por canais. Não há ação nesta rodada.

### Observação sem pedido (HIPÓTESE)

O ombro acima da linha ficou mais largo:

- Em u 2,075 e z 0,995, a meia-largura passou de 789,5 mm (revisão 30) e 799,9 mm (revisão 35) para 811,6 mm.
- A faixa entre a moldura da janela (754,5 mm) e a lateral foi de 35 para 57 mm.

Isso não foi medido nas fotos. Conferir no P-19, com a traseira reta (`drive13-mt-1385332-5`, `like-traseira`) e a traseira ¾ da Viasul.

## P-12 · Silhueta em planta da revisão 30 (prioridade 1, bloqueia a entrega)

**Problema (CONFIRMADO por `medir.py`).** A meia-largura máxima por estação caiu de 4 a 11 mm em relação à revisão 30, e a largura total não mudou.

| u (m) | Revisão 30 (mm) | Base (mm) | Δ | z do máximo: revisão 30 → base |
| --- | ---: | ---: | ---: | --- |
| 0,65 | 863,0 | 855,3 | −7,7 | 0,625 → 0,625 |
| 1,05 | 858,9 | 849,9 | −9,0 | 0,625 → 0,600 |
| 1,40 | 843,5 | 836,0 | −7,5 | 0,850 → 0,750 |
| 1,80 | 842,2 | 834,2 | −8,0 | 0,850 → 0,750 |
| 2,20 | 842,9 | 837,0 | −5,9 | 0,875 → 0,775 |
| 2,60 | 846,3 | 839,8 | −6,5 | 0,875 → 0,525 |
| 2,80 | 849,0 | 840,5 | −8,5 | 0,900 → 0,800 |
| 3,20 | 861,5 | 853,6 | −7,9 | 0,650 → 0,825 |
| 3,60 | 862,1 | 851,3 | −10,8 | 0,600 → 0,825 |

- **Portas:** na revisão 30, o ponto mais largo da seção era a linha de caráter (z 0,85 a 0,90). Na base, a linha deixou de ser saliente, e o máximo desceu para z 0,75 a 0,80, onde fica a meia-largura da tabela `BODY`.
- **Arcos:** a largura caiu, embora `widest` em `BODY` tenha subido em relação à revisão 32:

  | Estação | Revisão 32 | Base |
  | --- | ---: | ---: |
  | 0,650 | 0,847 | 0,855 |
  | 0,843 | 0,845 | 0,8609 |
  | 1,120 | 0,848 | 0,852 |
  | 3,364 | 0,842 | 0,855 |
  | 3,730 | 0,842 | 0,850 |

- **Cintura:** 3,31% na base, contra 2,42% na revisão 30.

**O que fazer.**

1. **Portas** (u 1,28 a 2,78): a linha de caráter volta a ser o ponto mais largo da seção. A meia-largura em cada estação deve ser a da revisão 30, pela série da T-18, com ± 1,5 mm.
   - Faça isso pelo perfil da linha, no P-13.
   - **Não suba** `widest` em `BODY`: isso engorda a parte de baixo da porta (z 0,75 a 0,80), que deve ficar recolhida.
2. **Arcos** (u 0,63 a 1,05 e 3,22 a 3,58): de 858 a 863 mm, com o máximo no ombro do arco (z 0,60 a 0,68), como na revisão 30.
   - Revise juntos os valores de `widest` que subiram e o relevo do P-11.
   - O alvo é a série T-18, e não um valor de `widest`.
3. **Nada além de 863 mm** (T-02 e T-03): tampa do tanque, emendas e bordas dos arcos ficam por dentro.
   - A revisão 30 falhava na T-03, pela emenda do para-choque dianteiro (866,3 mm). A base já corrigiu isso; não volte a esse estado.
4. **`min(WIDTH/2, broad)`** em `side_width` fica só como proteção. Nenhuma estação deve depender desse corte.

**Aceite.** T-17 e T-18 passam. Com `-Pedidos P-12,P-13`, nenhuma regressão fora das zonas.

**Zonas liberadas pelo P-12:**

- lateral de u 0,30 a 4,00 e z 0,20 a 1,12, em meia-largura, perfil, linha, arcos, topo, pontas e fundo;
- peças da lateral, juntas das portas, maçanetas, retrovisores e tampa do tanque;
- faróis, capô e juntas do capô, até 5 mm;
- cotas de largura, que continuam presas às travas.

**Não pode mudar:** arcos dianteiros (T-20), comprimento, entre-eixos, altura, teto, vidros, frente e traseira, salvo as peças acima.

Faça o P-12 junto com o P-13: os dois mexem na mesma função.

## P-13 · Linha de caráter: altura das fotos e perfil do ombro (prioridade 1, junto com o P-12)

**Problema 1: a linha está baixa (CONFIRMADO).** Na câmera reconstruída da 826312, conferida pela Viasul, a linha da foto fica de 18 a 31 mm acima da base.

Na mesma câmera, a linha da janela confere sem desvio. Por isso **não há desconto**: o desconto de 20 mm usado no P-11 estava errado.

| u (m) | Foto, alvo A-13a (mm) | Base (mm) | Diferença |
| --- | ---: | ---: | ---: |
| 1,40 | 892 | 867,5 | +24,5 |
| 1,60 | 905 | 880,0 | +25,0 |
| 1,80 | 920 | 892,5 | +27,5 |
| 2,00 | 931 | 910,0 | +21,0 |
| 2,50 | 960 | 937,5 | +22,5 |
| 2,60 | 966 | 940,0 | +26,0 |
| 2,80 | 975 | 950,0 | +25,0 |
| 3,20 | 988 | 970,0 | +18,0 |
| 3,40 | 997 | 977,5 | +19,5 |
| 3,60 | 1002 | 982,5 | +19,5 |

**Problema 2: faixa quase vertical e segunda linha acima da linha (CONFIRMADO).** Medido no perfil da `Lateral E`, de u 1,40 a 3,60:

| Métrica | Base | Revisão 32, nas portas | Alvo |
| --- | --- | --- | --- |
| `inclinacao_acima` (dw/dz de +10 a +35 mm) | −0,13 a −0,21 | −0,26 a −0,40 | −0,25 a −0,50 (A-13c) |
| `inclinacao_minima_acima` (até 15 mm do topo) | −0,01 a −0,08 | −0,17 a −0,28 | ≤ −0,12 (A-13d) |
| `segunda_convexidade` (1/m) | 4,8 a 20,2 | 2,5 a 5,0 | ≤ 6 (A-13e) |
| `queda_40` (mm) | 8,0 a 8,9 | 2,3 a 5,9 | 6 a 10 (A-13b); a base passa |
| `curvatura_linha` (1/m) | −35 a −40 | −25 a −31 | ≤ −30 (A-13f); a base passa |

Nas fotos, a faixa logo acima da linha é a mais clara, porque está virada para cima. O brilho cai de forma contínua até a janela: é um ombro inclinado, sem segunda linha.

**Causa provável (PROVÁVEL, pela leitura de `side_width` e pelas métricas).**

- A dobra soma `fold = -amplitude*tanh((distance-shift)/transition) - slope*distance`.
- `slope` é calculado para a queda total em 40 mm dar 9 mm. A soma esmaece com `1 - smoothstep(.028,.144,abs(distance))`.
- O termo linear endireita a lateral logo acima da linha, o que forma a faixa quase vertical.
- Onde o esmaecimento acaba (+0,03 a +0,14 m), volta a curvatura do ombro de `side_base_width`, o que forma a segunda convexidade.
- O mesmo termo também mexe na largura abaixo da linha, o que contribui para o P-12.

**O que fazer.**

1. **Alturas da `character_line`.** As alturas do modelo passam a ser as da foto. Mantenha as rampas de influência da base (0 em 0,60, 1 de 1,00 a 3,70, 0 em 3,89).

   | Trecho | Alturas de partida |
   | --- | --- |
   | Frente (**estimativa**; a 826312 mostra 0,85 a 0,89 m de u 0,59 a 1,24; conferir com `comparar_fotos.py`) | 0,60: 0,850; 1,00: 0,866; 1,25: 0,884 |
   | Portas e quarto traseiro (alvos A-13a) | 1,40: 0,892; 1,60: 0,905; 1,80: 0,920; 2,00: 0,931; 2,50: 0,960; 2,60: 0,966; 2,80: 0,975; 3,20: 0,988; 3,40: 0,997; 3,60: 1,002 |
   | Fim | Encontro com a borda superior dianteira da lanterna `Para-lama`. A 826312 dá cerca de 1,028 em u 3,80; conferir na malha da lanterna. |

2. **Perfil transversal relativo à linha.** Seja `d = z − linha`. Troque a dobra por um perfil explícito, sem o termo linear esmaecido:
   - **na linha:** crista. Nas portas, é o ponto mais largo da seção, com a meia-largura da T-18 (P-12).
   - **abaixo:** face quase vertical, que recolhe devagar: 0 a 2 mm nos primeiros 20 mm e no máximo cerca de 5 mm em 100 mm. É a faixa escura da foto.
   - **acima:** ombro com dw/dz de −0,25 a −0,50 logo acima da linha (+10 a +35 mm). Ele fica sempre ≤ −0,12 até 15 mm abaixo do topo da peça, sem segundo pico de curvatura (≤ 6 1/m).
   - **queda em 40 mm** (20 mm abaixo menos 20 mm acima): 6 a 10 mm. Vinco nítido, com curvatura ≤ −30 1/m.
   - **Forma de partida (estimativa).** Acima: `w = w_linha - .38*d - .9*d*d`, até encontrar o ombro de `side_base_width` com a mesma derivada. Abaixo: `w = w_linha - .05*abs(d) - 1.5*d*d`. Arredonde o vinco em 3 a 5 mm.
     - Pela conta do revisor, essa forma dá queda de cerca de 6,4 mm e inclinação de cerca de −0,42 logo acima. Não foi testada na malha.
     - Ajuste até passar nos alvos A-13.
3. **Guias de amostragem.** Além dos guias da linha (`fender_surface_guides`), o laço de `crease_guides` ainda amostra `door_crease` em ±0,026, de z 0,41 a 0,55, que é o vinco antigo.
   - Se esse vinco não existe mais, retire o laço e confirme pela conferência que nada muda fora das zonas.
   - Mantenha guias densos até ±40 mm da linha nova.
4. **Maçanetas e juntas** acompanham a linha nova (P-14 e P-15).

**Aceite.**

- A-13a a A-13f passam em todas as estações.
- Com `-Pedidos P-12,P-13`, nenhuma regressão fora das zonas.
- Na vista `linha-carater` com luz rasante (`fotos.ps1 -Modo rasante`), aparece uma só linha contínua do farol à lanterna, com a faixa clara logo acima.

**Zonas liberadas pelo P-13:**

- u 0,55 a 3,95 e z 0,76 a 1,12, em meia-largura, perfil, linha, topo, pontas e fundo;
- ombro junto da traseira: u 3,40 a 3,95 e z 1,12 a 1,17, até 3 mm;
- capô e juntas do capô, até 5 mm;
- peças da lateral.

**Não pode mudar:** linha da janela (é o P-19), arcos, teto e vidros.

## P-14 · Maçanetas: posição, altura, tamanho e forma (prioridade 2; substitui o P-09)

**Problema (CONFIRMADO por linhas finas na 826312 e na Viasul).**

| | Foto | Base |
| --- | --- | --- |
| Dianteira, em u | 2,034 a 2,283 m (centro 2,158; cerca de 249 mm) | 1,962 a 2,188 m (centro 2,075; 226 mm) |
| Dianteira, centro em z | 0,933 | 0,965 |
| Traseira, em u | 2,966 a 3,213 m (centro 3,091; cerca de 247 mm) | 2,857 a 3,083 m (centro 2,970; 226 mm) |
| Traseira, centro em z | 0,970 | 0,999 |

- **Forma:** barra com a face externa plana e as pontas arredondadas, sobre uma concha rebaixada na porta. Não é um elipsoide.
- **Cilindro da fechadura:** fica na **ponta de trás** da maçaneta dianteira esquerda (826312 e Viasul).
  - O lado direito não foi verificado. Não acrescente o cilindro nele até haver foto.
  - O P-09 dizia o contrário e mandava manter as posições; os dois pontos estavam errados.

**O que fazer.** O código fica em `make_body`, no laço `for u, z, name in ((2.075,.957,'dianteira'), (2.970,.991,'traseira'))`.

1. **Posições:** centro da peça em (2,158; 0,933) e (3,091; 0,970). Com o deslocamento atual de +0,008 em z, o laço passa a usar z = 0,925 e 0,962.
2. **Tamanho:** comprimento de 248 mm (meia-escala 0,124). Altura da face de 28 a 32 mm (**estimativa**). A peça não passa de 863 mm de meia-largura (T-03).
3. **Concha:** rebaixo na porta atrás da barra, com o comprimento da barra e 40 a 45 mm de altura (**estimativa**), no padrão de `recessed_joint`. Se o rebaixo ficar caro, redimensione a peça `Concha` atual.
4. **Cilindro:** disco de cerca de 22 mm (**estimativa**) na ponta de trás da maçaneta dianteira E.
5. **Depois do P-13**, confira se a barra fica de 7 a 14 mm abaixo da linha nova. Pelos alvos, a linha passa a cerca de 0,940 e 0,984 nas posições das maçanetas.

**Aceite.** A-14E1 a A-14E6 e A-14D1 a A-14D6.

**Zonas:** maçanetas, conchas e lateral em u 1,95 a 3,30 e z 0,86 a 1,03.

**Não pode mudar:** juntas das portas e linha de caráter.

## P-15 · Juntas das portas: coluna B, borda traseira e frente da porta dianteira (prioridade 2)

**Problema (CONFIRMADO por linhas finas na 826312 e na Viasul).** A base foi medida por `juntas_u_por_z`.

| Junta | z | Foto (mm) | Base (mm) | Diferença |
| --- | --- | ---: | ---: | ---: |
| Coluna B (traseira da porta dianteira) | 0,40 | 2.259 | 2.307 | −48 |
| | 0,60 | 2.284 | 2.343 | −59 |
| | 1,00 | 2.333 | 2.404 | −71 |
| Borda traseira da porta traseira | 0,60 | 3.050 | 3.107 | −57 |
| | 1,00 | 3.292 | 3.330 | −38 |
| Frente da porta dianteira | 0,50 | 1.310 | 1.319 | −9 |
| | 0,90 | 1.294 | 1.304 | −10 |

**O que fazer.** Em `door_paths`, use estes pontos de partida. O revisor interpolou cada um contra os alvos A-15; a base reproduz o próprio caminho com erro abaixo de 0,5 mm.

```python
door_paths = [
    ('Porta dianteira', [(1.298,.969),(1.289,.798),(1.305,.548),(1.341,.266),(1.369,.242),
                         (2.198,.242),(2.235,.269),(2.266,.48),(2.303,.77),(2.334,1.002)]),
    ('Porta traseira', [(2.214,.243),(2.709,.248),(2.858,.269),(2.933,.331),(3.000,.483),
                        (3.050,.600),(3.131,.700),(3.196,.800),(3.246,.900),(3.292,1.000),(3.313,1.046)]),
]
```

- A fresta entre as portas continua com 16 mm na base (2,198 e 2,214).
- Os dois pontos de baixo da frente da porta dianteira ficam como estão: o arco dianteiro é travado.
- O ponto (3,000; 0,483) mantém a folga atual de cerca de 43 mm até a caixa de roda traseira **nova** do P-16. Se o P-16 não entrar na mesma revisão, use (3,024; 0,483).
- **Confira a coluna B preta e a moldura dos vidros acima da junta.** Se elas não ficarem sobre a junta nova, pare e registre o conflito. Não mova vidros nem molduras sem pedido.
- **Confira a base do retrovisor** no canto de cima da frente da porta dianteira.

**Aceite.** A-15b4 a A-15b0, A-15t6 a A-15t0 e A-15f5 a A-15f9.

**Zonas:** juntas das portas, lateral em u 1,22 a 1,40 e em u 2,10 a 3,45.

**Não pode mudar:** arco dianteiro, maçanetas e soleira.

## P-16 · Caixa de roda traseira maior (prioridade 3)

**Problema (CONFIRMADO em 826312, Viasul e MY26).** Raio da borda, medido a partir do centro da roda traseira:

| Ângulo | −80° | −60° | −40° | −20° | 0° | 20° | 40° | 60° | 80° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fotos (alvos A-16) | 354 | 368 | 387 | 391 | 393 | 391 | 387 | 368 | 354 |
| Base | 344 | 348 | 354 | 360 | 362 | 360 | 354 | 348 | 344 |

A caixa dianteira confere (T-20).

**O que fazer.** Em `wheel_outline`, use contorno superelíptico só na traseira:

```python
half_width = .352                              # dianteira já é .352; traseira .344 → .352
rise = .374 if front else .394
n = 2.0 if front else 2.2                      # n = 2 reproduz a elipse atual
for i in range(49):
    a = pi*i/48
    c, s = cos(a), sin(a)
    points.append((axle-half_width*copysign(abs(c)**(2/n), c), midpoint+rise*abs(s)**(2/n)))
```

- Pela conta do revisor, 0,352 × 0,394 com n = 2,2 dá 354, 368, 385, 392 e 391 mm de −80° a 0°. O erro máximo é de 2,2 mm. A mesma conta reproduz exatamente os raios da base (elipse de 0,344 × 0,365). Não foi testado na malha.
- Uma elipse simples de 0,356 × 0,396 fica 11 mm abaixo do alvo a ±40°. Por isso o contorno é superelíptico.
- A borda saliente, o revestimento e a parede interna derivam de `wheel_outline` (`FENDER_ARCS` e `wheel_aperture`) e acompanham sozinhos.
- **Confira a folga** até a emenda do para-choque traseiro, em (3,676; 0,610): cai de cerca de 86 mm para cerca de 21 mm além da borda nova.
- **Confira a silhueta T-18** nos topos do arco traseiro (u 3,22 a 3,58): continua de 858 a 863 mm.

**Aceite.** A-16 (± 6 mm), com T-14, T-07 e T-18 mantidas.

**Zonas:** caixa traseira, u 2,85 a 3,95 e z até 0,85.

**Não pode mudar:** roda, pneu, arco dianteiro e linha de caráter.

## P-17 · Soleira mais alta e vão visível sob a carroceria (prioridade 4)

**Problema.**

- **Soleira (CONFIRMADO).** Na 826312, a borda inferior visível da lateral fica em z 0,242 (u 1,63), 0,251 (2,14) e 0,261 (2,65). A dobra da pintura fica em 0,285 a 0,321.
  - Na base, a lateral começa em 219 a 223 mm, de baixo para cima em x −0,80 e u 1,6 a 2,8.
  - O retorno inferior desce até cerca de 0,18 m.
- **Assoalho (PROVÁVEL).** Na 826312, o fundo da cena aparece por baixo do carro entre as rodas. Pelo raio da câmera que passa rente à soleira, o centro do assoalho entre as portas fica a 0,22 m ou mais.
  - Na base, a `Proteção inferior` fica em 0,155 m em x = 0, de u 1,6 a 2,8 (`undertray`: `z = .155 + ...`), justamente onde a foto mostra vão.

**O que fazer.**

1. **Lateral.** Suba a borda de baixo da pintura e o retorno inferior. A borda visível deve ficar de 0,245 a 0,262 m de u 1,6 a 2,8 (A-17a), subindo para trás como na foto.
   - Na tabela `BODY`, a última coluna (base da seção) vale de 0,220 a 0,225 nas estações de 1,360 a 2,850.
   - O retorno `sill` desce mais 10 mm (`z-.010*sin(pi*b)`).
   - Partida (**estimativa**): base da seção de 0,250 a 0,262 e retorno com no máximo 3 mm de descida.
   - Confira as pernas das caixas de roda.
2. **Assoalho, só depois da D-01.** Suba a `Proteção inferior` entre as portas para pelo menos 0,22 m no centro. Mantenha o ponto mais baixo em 155 ± 3 mm (T-16), no lugar que a D-01 decidir.
   - Enquanto a D-01 não sair, faça só o item 1 e não mexa em `undertray`.

**D-01 (decisão do proprietário, pendente; registrada em `docs/DECISIONS.md`).** Onde fica o ponto mais baixo de 155 mm:

- (a) sob o motor, de u 0,55 a 1,25. Hipótese do revisor, não verificada.
- (b) outro ponto indicado pelo proprietário.
- (c) manter o assoalho atual e aceitar a diferença na vista de perfil.

**Aceite.** A-17a e T-16.

**Zonas:** lateral de u 1,10 a 3,10 com z até 0,42, e fundo de u 0,30 a 4,10.

**Não pode mudar:** arcos dianteiros, portas acima de z 0,42 e para-choques.

## P-18 · Bordas inferiores dos para-choques (prioridade 5; valores de partida são estimativa)

**Problema (PROVÁVEL).** No perfil da 826312, na câmera reconstruída, a borda de baixo dos para-choques fica mais alta que no modelo: de 15 a 50 mm na frente e de 40 a 85 mm atrás.

Os ângulos do modelo são de 15,4° (entrada) e 17,0° (saída). A ficha FCA do Cronos 1.3 **CVT** dá 18,7° e 22,5°. É outra versão, então serve só de referência.

**O que fazer.** Em `bumper_limits`, suba `center_floor` (frente 0,207, traseira 0,247) e reveja `curvature` (3,45 e 3,1).

- A borda do perfil deve coincidir com a foto em `foto-826312-bordas.png`, com tolerância de ±10 mm.
- Partida (**estimativa**): frente 0,235 e traseira 0,300.
- A placa traseira e os refletores não podem cruzar a borda nova.

**Aceite.**

- Borda inferior do perfil a até ±10 mm da 826312 e da Viasul (painel e sobreposição).
- Ângulos de entrada ≥ 17,5° e de saída ≥ 21° (A-18a e A-18b, só como referência).
- T-08, T-09 e T-16 mantidas.

**Zonas:** pontas das duas extremidades até z 0,45 a 0,50, e peças dos para-choques.

**Não pode mudar:** balanços e comprimento.

## P-19 · Linha da janela mais inclinada na porta traseira (prioridade 6)

**Problema (CONFIRMADO em 826312, Viasul e MY26).** Diferença entre foto e modelo na borda renderizada da linha da janela (fim da pintura da porta):

| u (m) | 1,60 | 2,00 | 2,40 | 2,60 | 2,80 | 3,00 | 3,20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Foto − modelo (mm) | −15 | +3 | +11 | +14 | +18 | +24 | +16 |

**O que fazer.**

1. Na tabela `CABIN` (última coluna, altura da linha da janela), some Δ de partida:

   | Estação | 1,955 | 2,230 | 2,470 | 2,718 | 2,955 | 3,155 |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | Δ | +2 | +7 | +12 | +16 | +22 | +18 |

   Na estação 3,341, decida pela coluna C. Ajuste até passar A-19a.
2. Em u 1,60 a 1,72, a pintura fica 15 mm acima da foto. Confira se a causa é a base do retrovisor ou a tabela `CABIN`, e corrija sem mover o retrovisor.

**Aceite.** A-19a. A estação 2,40 foi trocada por 2,50, porque em 2,40 a fresta da coluna B corta a pintura.

**Zonas:** u 1,40 a 3,45 e z 0,92 a 1,25.

**Não pode mudar:** teto, para-brisa, vigia, linha de caráter e T-04.

## P-20 · Lanterna traseira: ponta dianteira e borda superior no para-lama (prioridade sugerida 2, junto com o C-3)

**Problema (PROVÁVEL).** O revisor comparou as três fotos de perfil com o modelo nas câmeras reconstruídas, em recortes ampliados (`revisor/evidencias/traseira-826312.png`, `traseira-viasul.png` e `traseira-my26.png`).

- **Ponta:** nas três fotos, a ponta dianteira da lanterna fica 45 a 55 mm acima da ponta do modelo.
- **Forma no carro:** a ponta fica na borda superior. Essa borda é quase horizontal e continua a linha de caráter; a borda inferior sobe até a ponta. O close de terceiros `uf-1390136-07`, traseira ¾ esquerda, mostra a mesma forma e o para-lama liso logo à frente da lanterna.
- **Forma no modelo:** a borda superior desce até a ponta, em u 3,795 e z de cerca de 0,945. A peça `Lanterna E · Para-lama` vai de z 827 a 984 mm.

| Foto | mm por pixel | Diferença na ponta, medida à mão |
| --- | ---: | ---: |
| 826312 | 4,28 | cerca de 12 px, ou 53 mm |
| Viasul | 5,41 | cerca de 9 px, ou 49 mm |
| MY26 | 4,13 | cerca de 13 px, ou 54 mm |

**Limitações:**

- A medida é manual.
- O alinhamento das câmeras varia cerca de ±15 mm, conforme as sondas do topo das janelas e da linha da cintura.
- A MY26 é de outro ano-modelo. O [acervo](REFERENCIAS.md) registra que as lanternas parecem iguais.
- A traseira reta (`drive13-mt-1385332-5`) não mostra uma diferença tão clara, porque a foto tem perspectiva de cima. Ela não foi medida.

**O que fazer:**

1. Confirmar a ponta e a borda superior na 826312 e na Viasul com `recortar.py`, e a altura da lanterna em relação à borda da tampa na traseira ¾ da Viasul e na traseira reta.
2. Ajustar o contorno da `Lanterna * · Para-lama` e da vedação: ponta dianteira na borda superior, que continua a linha de caráter, a cerca de 1,00 a 1,03 m em u 3,80. A borda inferior sobe até a ponta.
3. Ajustar a parte da tampa (`Lanterna * · Tampa`) só o necessário para manter a continuidade.
4. Fechar o encontro da linha com a borda superior, que é o item 2 do C-3.

**Aceite:**

- Na 826312 e na Viasul, a ponta fica a no máximo 10 mm da foto.
- T-21 passa.
- Nenhuma regressão fora das zonas.

**Zonas liberadas pelo P-20** (`zonas.json`):

- lateral de u 3,70 a 4,40 e z 0,80 a 1,12, em meia-largura, perfil, linha, topo e pontas;
- peças das lanternas e vedações, lateral e emenda do para-choque traseiro;
- capô e tampa, até 5 mm.

**Não pode mudar:** silhueta em planta (T-18), balanço traseiro, tampa fora do contorno da lanterna, para-choque traseiro.

## Pedidos antigos revisados nesta rodada

### P-07 revisado · Tamanho da placa

O P-07 original supunha que o contorno de `make_plate` estava em metros. Na largura, ele usa o parâmetro `q` do para-choque: ±0,235 mede 402 mm na frente e 391 mm atrás. Só a altura está em metros. Medidas da base:

| Peça | Largura (mm) | Altura (mm) |
| --- | ---: | ---: |
| Placa dianteira (`Placa de apresentação 1`) | 402,4 | 106,0 |
| Placa traseira (`Placa de apresentação -1`) | 391,0 | 106,0 |
| Alojamento dianteiro | 430,8 | 129,0 |
| Alojamento traseiro | 418,4 | 129,0 |

**O que fazer** (placa Mercosul de 400 × 130 mm):

- **Altura:** `z-.054`/`z+.052` passa a `z-.065`/`z+.065`.
- **Largura:** ajuste `q` para dar 400 ± 2 mm de cada placa. Pela razão medida, a frente fica em cerca de ±0,2336 e a traseira em cerca de ±0,2404.
- **Alojamento:** 15 a 20 mm maior que a placa em cada direção (cerca de 150 mm de altura). A faixa azul e o texto acompanham na mesma proporção.
- **Interferências:** o alojamento dianteiro não pode invadir a grade (borda de baixo em z 0,614 no centro) nem a tomada inferior. O traseiro não pode invadir refletores nem a faixa texturizada.

**Aceite.** `peca|Placa de apresentação 1|altura` e `-1` em 130 ± 2. `meia_largura_max` em 200 ± 1. Nenhuma interseção.

### P-10 ampliado

- **Junção da tampa do porta-malas:** é a peça mais atrás sem placa. O comprimento sem placa é de 4.368 mm, e o alvo A-10a é 4.364 ± 1.
- **Tampa do tanque:** canal rebaixado, como as juntas das portas, rente à lateral. Hoje é um tubo (`contour`).
  - Na revisão 32, ela passava 3 mm por lado da carroceria. A base já fica em 863,0 mm; mantenha.

### P-11 nesta rodada

- O relevo das caixas de roda continua pelo texto do P-11, itens 2 e 3.
- O item 1 (linha de caráter) foi substituído pelo P-13. Os alvos do P-11 descontavam 20 mm da câmera, e esse desconto estava errado.
- O critério "+20 ± 20 mm em `projetar.py`" deixa de valer. Valem os alvos A-13a a A-13f.

## Ordem sugerida

0. **Correções da revisão 36: C-1, C-2 e C-3**, com `-Pedidos P-12,P-13`. O C-4 é recomendado. O P-20 pode ir junto (`-Pedidos P-12,P-13,P-20`). Bloqueiam a entrega. **Feitas na OS-HMI-3D-38 e aprovadas na OS-HMI-3D-39.**
1. **P-12 e P-13 juntos.** Mexem na mesma função (`side_width`) e bloqueiam a entrega. **Aprovados na OS-HMI-3D-39.**
2. **P-14 e P-15.** Maçanetas e juntas acompanham a linha nova.
3. **P-16.** Depois dele, confira a borda da porta traseira perto do arco.
4. **P-17**, item 1. O item 2 vem depois da D-01.
5. **P-18.**
6. **P-19.**
7. **P-03 e P-04.**
8. **Pequenos:** P-06, P-07 revisado, P-08 e P-10. O P-05 entra quando o proprietário decidir.

Uma revisão pode juntar pedidos, desde que declare todos em `-Pedidos`.

---

## Histórico (rodadas anteriores)

Texto das rodadas anteriores sem alteração, exceto pelos níveis de título e pelas marcas de situação.

### Conferência do mestre OS-HMI-3D-30 (07/12/2026)

Escrito pelo revisor (Claude) para o executor (Codex), em 07/12/2026. Este arquivo lista o que corrigir, onde fica no `modelar.py`, por que corrigir e como provar que ficou certo. Os valores de partida vêm de medições. Profundidades de relevo que as fotos não medem estão marcadas como **estimativa**. Ajuste esses valores se a conferência visual pedir, sem perder o critério de aceite.

### Papéis

- **Executor (Codex):** é o único que altera `modelar.py`, gera o mestre e usa a ponte MCP do Blender.
- **Revisor (Claude):** não altera `modelar.py` nem o mestre. Confere cada revisão num Blender separado, em segundo plano, e registra os pedidos aqui.
- **Proprietário:** decide a prioridade e libera cada rodada.

Ao terminar um pedido, registre a entrada OS-HMI-3D-NN no README, como de costume. Marque o pedido abaixo como **FEITO NA OS-HMI-3D-NN**, sem apagar o texto.

### Mestre conferido e método

- Mestre: `tools/blender/cronos-v5-cintura/revisao/cronos-2024.blend`, SHA-256 `1d8894561caf1375fac9957d0ae1068d580a17d114a962e710b529ca0d1c9f50`.
- Scripts do revisor, em `tools/blender/cronos-v5-conferencia-30/`:

| Script | O que faz |
| --- | --- |
| `conferir.py` | Mapa de meias-larguras por raios laterais (grade de 50 mm), perfil radial sobre as rodas e renders de conferência |
| `ondulacoes.py` | Meia-largura e altura a cada 10 mm ao longo do carro, para achar ondulações |
| `dobras.py` | Ângulo entre normais vizinhas, para achar dobras |
| `coluna.py` e `linhas.py` | Luminância de linhas e colunas de pixels das fotos |

- Rode cada script assim (substitua `SCRIPT.py` e os argumentos):

```powershell
& .\tools\blender\blender-4.5.17-windows-x64\blender.exe -b <mestre.blend> --python .\tools\blender\cronos-v5-conferencia-30\SCRIPT.py -- <argumentos>
```

- **Coordenadas:** `u` é a distância longitudinal a partir da ponta dianteira, de 0 a 4,364 m. `y = 2,182 − u`. `z` é a altura sobre o piso. A meia-largura é `|x|`.
- **Escala da foto 826312:** cerca de 4,29 mm/px, pelo entre-eixos de 2.521 mm (centros das rodas em x ≈ 297 e 885 px). Base dos pneus em y ≈ 605 px. As alturas tiradas da foto saem cerca de 26 mm acima do modelo, desvio já medido na OS-HMI-3D-14. Por isso uso **distâncias medidas a partir da borda da caixa de roda**, que não dependem desse desvio.

### Restrições para todos os pedidos

- Manter comprimento de 4.364 mm (±5), largura máxima de 1.726 mm, entre-eixos de 2.521 mm, bitolas de 1.463 e 1.500 mm, altura de 1.511 mm e balanços de 843 e 1.000 mm.
- Manter a sobreposição de perfil (`v6/ajuste_silhueta.py`) na 826312 e na Viasul sem piorar mais de 3 mm o desvio médio de topo, frente e traseira.
- Rodar `validar.py` no mestre e no GLB antes dos renders. Não sobrescrever o `.blend`, o GLB nem os renders de entrega sem aprovação.

---

### P-01 · Relevo sobre as rodas: borda saliente e face do para-lama (prioridade 1, pedido do proprietário)

**FEITO NA OS-HMI-3D-32** · [Registro e validação](README.md#os-hmi-3d-32--07122026--relevo-dos-para-lamas-e-ombro-traseiro)

**SUBSTITUÍDO PELO P-11.** A conferência da OS-HMI-3D-32 mostrou dois erros nesta especificação. O vinco de cima não é concêntrico ao arco, e o perfil da borda saliente estava mal descrito. O texto abaixo fica como histórico.

**Problema.** Sobre as duas rodas, o modelo tem só o recorte da caixa de roda e a borda dobrada de 8 mm. Falta o relevo que as fotos mostram em volta do arco. Veja o close `mestre30/roda-dianteira.png` contra `ref-826312-roda-d.png` e `mestre30/roda-traseira.png` contra `ref-viasul-quarto.png`.

**Evidência nas fotos.** Medi a luminância numa coluna de pixels acima do centro de cada roda na 826312, com `coluna.py` nas colunas 300 e 885. De baixo para cima, a partir da borda da caixa de roda:

| Faixa | Dianteira | Traseira |
| --- | --- | --- |
| Borda saliente, cinza médio | 0 a 39 mm | 0 a 47 mm |
| Sulco, linha escura | 39 a 64 mm | 47 a 77 mm |
| Face do para-lama, com brilho logo acima do sulco | 64 a 165 mm | 77 a 250 mm, convexa, com gradiente contínuo |
| Vinco que fecha a face | ≈ 165 mm | ≈ 250 mm (é o "ombro" da traseira; ver P-02) |

**Evidência na malha.** Perfil radial de `conferir.py`: meia-largura medida ao longo de raios saindo do centro da roda esquerda, a 0° (vertical) e ±30°.
- A meia-largura fica em exatamente 863,0 mm de r = 0,37 a 0,43 m e cai devagar até 846 a 856 mm em r = 0,55 m. Não há borda, sulco nem vinco.
- O valor 863,0 é `WIDTH/2`. A soma da base com o anel do arco passa do limite e é cortada por `return min(WIDTH/2, broad)` em `side_width`. O mapa de meias-larguras tem pontos com o valor máximo (marcados `CAP`) em u = 0,68 a 0,98 m na frente e u = 3,38 a 3,48 m atrás, todos em z = 0,65 a 0,70 m.

**Causa no código (`side_width`, `modelar.py`).**
- O anel `.012*exp(-((r-.376)/.048)**2)` está centrado na própria borda da abertura (o arco da caixa de roda fica em r ≈ 0,374 m). Metade da gaussiana cai dentro do recorte.
- A base `widest` da tabela `BODY` já é 0,859 a 0,863 m nos eixos. Somado ao anel, o resultado passa de `WIDTH/2` e é achatado.

**O que fazer.**
1. Em `BODY`, baixar a coluna `widest` nas estações perto das rodas para dar espaço ao relevo sem passar de 1.726 mm. Valores de partida: 0,650 → 0,847; 0,843 → 0,845; 1,120 → 0,848; 3,364 → 0,845; 3,730 → 0,849. Não mexer nas estações das portas (1,360 a 2,850). A cintura medida na OS-HMI-3D-30 (2,42%) deve continuar entre 1,5% e 3%.
2. Trocar o anel atual por um relevo em dois níveis, em função de `r = sqrt((u-axle)**2 + (z-TIRE_RADIUS)**2)`. Valores de partida:

```python
def smooth(a, b, x):            # 0 em a, 1 em b, com derivada nula nas pontas
    s = clamp((x-a)/(b-a)); return s*s*(3-2*s)

def arch_relief(u, z):
    total = 0
    for axle, front in ((FRONT_AXLE, True), (REAR_AXLE, False)):
        r = sqrt((u-axle)**2 + (z-TIRE_RADIUS)**2)
        lip_out = .413 if front else .421      # fim da borda saliente: abertura + 39/47 mm
        face_out = .539 if front else .624     # vinco: abertura + 165/250 mm
        start = smooth(.368, .380, r)          # nasce na borda da abertura, sem invadir o recorte
        lip = .006 * (1 - smooth(lip_out, lip_out+.014, r))      # degrau de 6 mm (estimativa)
        face = .012 * (1 - smooth(face_out-.045, face_out, r))   # face de 12 mm (estimativa)
        total += start * (lip + face) * reach(u, front)
    return total
```

   - O degrau curto da `lip` forma o sulco visto na foto. A queda da `face` forma o vinco de cima.
   - Amplitude total de partida: 0,018 m. Somada à base de 0,845, dá 0,863, que é `WIDTH/2`.
   - `reach(u, front)` limita o alcance ao longo do carro:
     - **Dianteira:** vale 1 até u = 1,20 e cai a 0 em u = 1,29, antes da junta da porta dianteira (1,298 a 1,341). Para a frente, deixe o relevo seguir pelo para-lama até a emenda do para-choque. Na foto ele continua até z ≈ 0,45 na frente do arco.
     - **Traseira:** vale 1 em todo o arco. Ele passa pela borda traseira da porta, que contorna o arco, e vai até a emenda do para-choque traseiro (u ≈ 3,68 a 3,88). Na foto, a faixa continua sobre a porta traseira.
3. Manter `min(WIDTH/2, broad)` só como proteção. O relevo novo não deve depender dele.
4. As peças `Borda dobrada da caixa de roda`, `Revestimento` e `Parede interna` são geradas a partir de `side_surface` e acompanham sozinhas. Confira se não aparecem frestas.

**Critério de aceite.**
- **Perfil radial** (`conferir.py`, a 0° e ±30°, nas duas rodas):
  - meia-largura máxima entre r = 0,38 e 0,41 m, de 860 a 863 mm;
  - queda de pelo menos 4 mm entre o fim da borda e o meio do sulco;
  - queda de pelo menos 10 mm ao atravessar o vinco (r = `face_out` ± 0,03);
  - no máximo 3% da grade de 50 mm marcados com o valor máximo (`CAP`), e só sobre a borda das rodas.
- **Largura máxima** de 1.726 mm, entre-eixos e balanços inalterados. Cintura em planta de 1,5% a 3%.
- **Renders rasantes:** com as câmeras `roda-dianteira`, `roda-traseira` e `roda-*-rasante` de `conferir.py`, o sulco e o vinco aparecem como linhas de brilho concêntricas ao arco, como na 826312 e na Viasul.
- **Posição das linhas no perfil alinhado:** a cerca de 40/64/165 mm da borda na frente e 47/77/250 mm atrás, com tolerância de ±15 mm.

### P-02 · Ombro sobre a roda traseira, até a lanterna (prioridade 2)

**FEITO NA OS-HMI-3D-32** · [Registro e validação](README.md#os-hmi-3d-32--07122026--relevo-dos-para-lamas-e-ombro-traseiro)

**SUBSTITUÍDO PELO P-11.** As alturas da tabela abaixo estavam de 45 a 60 mm baixas demais, pela projeção com câmera da OS-HMI-3D-34. O texto fica como histórico.

**Problema.** Na Viasul ¾ traseira e na 826312, uma linha de caráter sai da porta traseira, na altura das maçanetas, passa sobre a roda traseira e encontra a ponta da lanterna. Abaixo dela, a lateral é convexa: é o "ombro". No modelo, o quarto traseiro é liso. A linha de caráter atual só existe nas portas: o termo `.013*exp(-((t-.85)/.060)**2)` é multiplicado por `doors = exp(-((u-2.13)/.97)**6)`, que zera perto de u = 3,1.

**O que fazer.** Criar em `side_width` um vinco do ombro traseiro, no estilo de `door_crease` (tabela `Profile` com estação, altura e influência). Traçado de partida:

| u (m) | Altura do vinco (m) | Influência |
| --- | --- | --- |
| 2,85 | 0,905 | 0 |
| 3,00 | 0,910 | 1 |
| 3,36 | 0,920 | 1 |
| 3,70 | 0,940 | 1 |
| 3,82 | 0,950 | 1 |
| 3,88 | 0,950 | 0 |

- Os pontos foram estimados pela 826312: o vinco está ≈ 250 mm acima da borda da caixa de roda traseira, que fica em z ≈ 0,664 no modelo. No fim, ele encontra a ponta dianteira da lanterna `Para-lama`.
- Abaixo do vinco, somar uma convexidade de até 0,010 m (**estimativa**) que se dissolve na face do P-01.
- Acima do vinco, a superfície recolhe para o ombro, como o termo `tanh` de `door_crease`, com o sinal invertido.
- Na transição para a porta (u = 2,85 a 3,00), unir com a linha de caráter da porta sem degrau.

**Critério de aceite.**
- Em `ondulacoes.py`, nas linhas z = 0,90, 0,95 e 1,00, entre u = 3,0 e 3,8, a meia-largura cai de 6 a 12 mm ao atravessar o vinco, numa faixa de no máximo 40 mm de altura.
- Nenhuma ondulação nova acima de 1 mm.
- Em `traseira-34` e `roda-traseira`, o vinco aparece como linha contínua da porta até a lanterna, como na Viasul.

### P-03 · Dobra acima da lanterna traseira (prioridade 3)

**Problema.** Nos closes `roda-traseira.png` e `traseira-34.png`, há uma dobra amassada no canto entre lateral, tampa e lanterna.

`dobras.py -- 3.55 4.36 5` mede saltos de 6° a 22° entre normais vizinhas, a cada 10 mm:

| Peça | u (m) | z (m) | Meia-largura (m) |
| --- | --- | --- | --- |
| Lateral | 3,94 a 4,10 | 0,84 a 1,06 | 0,76 a 0,85 |
| Capô e linha dos ombros (tampa) | 3,91 a 4,12 | 1,03 a 1,09 | 0,65 a 0,79 |

**Causa provável.**
- Em `body_position`, `rear_round` chega a cerca de 0,30 m nessa altura: `tail(z)` mais `.168+.023*exp(...)`.
- Com a queda `.23*max(1, rear_round/.24)`, a razão de dobra fica em cerca de 0,9, perto do limite de 1 documentado no próprio código. As estações se comprimem, e a variação das linhas 4,025 e 4,215 de `BODY` vira dobra.

**O que fazer.**
1. Usar `rear = exp(-((LENGTH-u)/(.23*max(1, rear_round/.20)))**2)`, para a razão ficar ≤ 0,75. Se o balanço traseiro sair de 1.000 ± 2 mm, compensar em `tail`.
2. Rever as linhas 4,025 e 4,215 de `BODY`, para que `upper`, `shoulder` e `widest` variem de forma monótona entre 3,73 e `LENGTH`.

**Critério de aceite.**
- `dobras.py -- 3.55 4.36 5` sem saltos acima de 5° em `Lateral` e `Capô` entre u = 3,90 e 4,15. Só ficam as bordas reais do vidro e das juntas.
- Silhueta traseira na 826312 e na Viasul sem piorar mais de 3 mm.

### P-04 · Tampa do porta-malas: borda do spoiler integrado e ondulação no centro (prioridade 4)

**Problema.**
- Nas fotos 10 e Viasul, a tampa tem uma aresta horizontal nítida no alto da face traseira, na altura do topo das lanternas: é o spoiler integrado. No modelo, essa transição é arredondada.
- No centro (x = 0), `ondulacoes.py` mede uma ondulação de 2,5 mm em u = 4,10 a 4,14. É um mínimo seguido de máximo antes do termo do lábio `.015*exp(-((LENGTH-u-.065)/.102)**2)`, em `deck`.

**O que fazer.**
1. Fazer `deck` subir de forma monótona da base do vigia até o lábio.
2. Afinar o lábio para uma aresta: por exemplo, reduzir a largura de 0,102 para cerca de 0,05 e, abaixo da aresta, deixar a face quase vertical.
3. Conferir a altura da aresta contra o topo das lanternas da tampa (z ≈ 0,97 na tabela da lanterna `Tampa`).

**Critério de aceite.**
- Em `ondulacoes.py`, na linha "de cima x=0", entre u = 3,80 e 4,36, só um extremo local: o topo do lábio.
- No perfil alinhado da 826312, o contorno da tampa sem piorar mais de 3 mm.
- No render `traseira-34`, aresta visível em toda a largura.

### P-05 · Material da moldura, coluna B, divisor e vidros no estúdio (prioridade 2, decisão do proprietário)

**Problema.**
- `Polímero preto acetinado` (rugosidade 0,46) aparece cinza-claro em todos os renders de estúdio. Nas fotos, a moldura, a coluna B e o divisor são pretos. Isso faz os vidros parecerem menores.
- O vigia traseiro aparece quase branco em `traseira-34` pelo reflexo do softbox superior. Nas fotos ele é escuro.

**O que fazer.** Rodar um ensaio A/B sem mudar o arquivo de entrega:
- (a) moldura com rugosidade 0,60 e Specular IOR Level 0,25;
- (b) material atual, mas com o estúdio usando teto escuro: reduzir `Reflexo superior` ou trocá-lo por luz que não apareça em reflexos (`visible_glossy = False`).

Mostrar as duas versões ao proprietário em `perfil` e `traseira-34` e registrar a escolha.

**Critério de aceite.** Na escolha aprovada, a luminância média da coluna B no perfil fica abaixo de 0,15, como na 826312 (0,00 a 0,09).

### P-06 · Linhas do desembaçador visíveis acima do teto (prioridade 5)

**Nota da OS-HMI-3D-35:** o valor ±0,66 é estimativa. O parâmetro não está em metros: ±0,76 dá ±0,464 a ±0,478 m na malha. Vale o critério de aceite.

**Problema.** As oito linhas de `make_cabin` (`contour(f'Desembaçador traseiro {i+1}', [(u,-.76),(u,.76)], ...)`) chegam à parte curva do vigia. No perfil aparecem como traços claros acima da silhueta, em `z-perfil-traseira.png` da conferência anterior.

A faixa escura do vigia no alto da coluna C **está certa**: ela também aparece na 826312. Não mexer no contorno do vigia.

**O que fazer.** Trocar ±0,76 por ±0,66.

**Critério de aceite.** Em vista lateral ortográfica, nenhum vértice das linhas aparece fora da região do vidro.

### P-07 · Tamanho da placa (prioridade 5)

**CORRIGIDO NA OS-HMI-3D-35.** Este texto supunha a largura em metros. Ver o [P-07 revisado](#p-07-revisado--tamanho-da-placa).

**Problema.** `make_plate` desenha uma placa de 470 × 106 mm (±0,235 por −0,054/+0,052). A placa Mercosul de carro mede 400 × 130 mm.

**O que fazer.**
- Placa: ±0,200 por ±0,065.
- Alojamento: ±0,215 por ±0,075.
- Ajustar a faixa azul e o texto na mesma proporção.
- Conferir que o alojamento dianteiro não invade a grade (borda de baixo em z = 0,614 no centro) nem a tomada inferior. Se invadir, baixar o centro da placa dianteira (hoje z = 0,516).

**Critério de aceite.**
- Medidas da placa na malha de 400 × 130 mm (±2 mm).
- Nenhuma interseção com as aberturas da frente.

### P-08 · Limpadores flutuando sobre o para-brisa (prioridade 6)

**Problema.** Em `roda-dianteira.png`, os braços dos limpadores aparecem como hastes cinza afastadas do vidro. O `contour` usa `roof(u,t,.009)` com raio de 0,0057. Nas fotos, os limpadores ficam rentes à base do para-brisa, em parte escondidos pela borda traseira do capô.

**O que fazer.**
- Afastamento de 0,009 para 0,004.
- Raio de 0,0057 para 0,004.
- Recuar os pontos de `u` cerca de 0,03 m em direção à junta traseira do capô (u = 1,065 a 1,12).

**Critério de aceite.** No perfil, os limpadores não passam da linha do capô em mais de 10 mm.

### P-09 · Maçanetas (prioridade 7, já registrado)

**SUBSTITUÍDO PELO P-14 NA OS-HMI-3D-35.** As posições, o tamanho e o lado do cilindro da fechadura estavam errados.

**Problema.** As maçanetas ainda são elipsoides (`ellipsoid` em `make_body`, escala 0,015 × 0,113 × 0,021). As fotos 826312 e Viasul mostram puxadores em barra, com a face externa plana e uma concha rebaixada atrás. O puxador dianteiro tem o cilindro da fechadura na ponta da frente.

**O que fazer.** Fazer o puxador por `mirror_loft` ou `rounded_block`, com cerca de 190 × 30 mm de face, e a concha como rebaixo na superfície, no padrão de `recessed_joint`. Manter as posições atuais: (2,075; 0,957) e (2,970; 0,991).

### P-10 · Juntas do capô e emendas dos para-choques feitas de tubos (prioridade 7, já registrado)

**AMPLIADO NA OS-HMI-3D-35.** Ver o [P-10 ampliado](#p-10-ampliado).

**Problema.** As juntas do capô, as emendas dos para-choques e a junção da tampa são feitas com `contour`, ou seja, tubos sobre a superfície. A junção da tampa fica 4 mm além do extremo do para-choque traseiro (y = −2,1861 contra −2,1819).

**O que fazer.** Trocar por canais rebaixados, como `recessed_joint` faz nas portas:
- uma versão para `deck`, no capô e na tampa;
- uma versão para `fascia`, nas emendas.

**Critério de aceite.** Nenhuma peça de junta além dos extremos da carroceria. Comprimento com as juntas igual a 4.364 mm ±1.

---

### P-11 · Refazer o relevo das rodas e a linha de caráter (substitui P-01 e P-02; prioridade 1)

**PARCIALMENTE SUBSTITUÍDO NA OS-HMI-3D-35.** A linha de caráter (item 1 e alvos com desconto de 20 mm) passou para o P-13. O relevo continua por este texto.

Conferência do mestre OS-HMI-3D-32 (`tools/blender/cronos-v5-paralamas/revisao/cronos-2024.blend`, SHA-256 `004236d533d3a06c14d1c825832d7ff7d3f4a7987859029d63245ff3d4f984b3`), feita em 07/12/2026.

O executor cumpriu os critérios numéricos do P-01 e do P-02. O resultado ainda não confere com as fotos, e a causa principal está nas especificações do revisor:
- o P-01 tratava o vinco de cima como um anel concêntrico ao arco;
- o P-02 punha o ombro muito baixo.

A primeira versão deste P-11, que não chegou a ser executada, ainda tinha três erros. Os três foram corrigidos aqui depois da projeção com câmera reconstruída (OS-HMI-3D-34):
- dizia que a linha estava 55 mm alta na porta dianteira; na verdade ela está baixa;
- dava alturas do ombro baixas demais;
- pedia uma máscara de ângulo para o sulco sem evidência suficiente.

#### O que está errado no mestre 32

Renders: `tools/blender/cronos-v5-conferencia-30/mestre32/`. Painel do executor: `tools/blender/cronos-v5-paralamas/comparacao-paralamas.png`.

1. **Anel de largura constante em volta de cada arco, com um degrau na borda externa (`face_out`).** Lembra um alargador de plástico aplicado. Na 826312, nas colunas a cerca de 15° a 23° do eixo vertical da roda, só aparecem o sulco junto à borda e a linha de caráter. Não aparece nenhuma linha concêntrica a 165 ou 250 mm. Nesses ângulos, um degrau desses seria quase horizontal e faria sombra com a luz de cima do estúdio.
2. **A borda virou um cordão, com a beirada para dentro.**
   - No código, em `fender_relief`, `lip*(crown-width-raised_face+groove)` leva a borda a `crown` ≈ `WIDTH/2` em todo o arco. E `smoothstep(.371,.392,radius)` deixa a beirada para dentro.
   - Na malha, o perfil radial a ±30° e ±60° mede 838 a 847 mm junto à beirada e 860 mm 20 mm acima.
   - Nas pernas dos arcos, onde a lataria em volta é mais estreita, isso dá saliências de +15 a +26 mm em relação à revisão 30:
     - porta traseira em u = 2,78 a 2,98 m, z de 0,30 a 0,65 m;
     - dianteira em u = 0,38 a 0,48 m, z de 0,30 a 0,50 m.
   - Na foto, a borda aparece em cinza médio, mais escura que a face acima. Por isso é **PROVÁVEL** que esteja virada para baixo: a beirada é o ponto mais externo e a borda recolhe ao subir até o sulco.
3. **Linha de caráter baixa demais.** O método (`projetar.py`) é este:
   - montar a câmera da 826312 com `v6/ajuste_silhueta.py`;
   - no modelo, achar em cada estação o ponto de maior convexidade da lateral entre z = 0,74 e 0,98 m e projetá-lo na foto;
   - na foto, achar a transição mais forte de claro (acima) para escuro (abaixo) a ±35 px da projeção.

| u (m) | Linha da foto na câmera (m) | Mestre 32 (m) | Diferença |
| --- | ---: | ---: | ---: |
| 1,44 | 0,892 | 0,860 | +32 mm |
| 1,76 | 0,913 | 0,865 | +48 mm |
| 2,00 | 0,930 | 0,870 | +60 mm |
| 2,24 | 0,951 | 0,875 | +76 mm |
| 2,56 | 0,960 | 0,890 | +70 mm |
| 2,80 | 0,973 | 0,900 | +73 mm |
| 3,20 | 0,990 | 0,850 | +140 mm |
| 3,44 | 1,003 | 0,860 | +143 mm |
| 3,60 | 0,998 | 0,845 | +153 mm |
| 3,80 | 1,028 | — | encontro com a lanterna |

- No para-lama dianteiro, as colunas 240 a 390 px (u ≈ 0,59 a 1,24 m) mostram a linha a 0,85 a 0,89 m na mesma câmera.
- No quarto traseiro, o "ombro" da revisão 32 aparece onde está a convexidade de `rear_shoulder` (≈ 0,85 m). A foto mostra a linha a ≈ 1,00 m, 60 a 70 mm abaixo da linha dos vidros e na altura da maçaneta traseira (0,991).
- **Incerteza:** na mesma câmera, o topo da foto fica em média 26 mm acima do topo do modelo (OS-HMI-3D-14). Por isso os alvos abaixo descontam 20 mm, com tolerância de ±20 mm.

#### O que fazer

1. **Uma só linha de caráter.**
   - Criar uma tabela `Profile` (`character_line`), com u, z e influência. Ela substitui:
     - o termo `t = .85` das portas;
     - o `door_line`;
     - o `rear_shoulder` da revisão 32.
   - Alvos em z do modelo:

| u (m) | z (m) |
| --- | ---: |
| 0,60 | 0,84 (início, atrás da ponta do farol) |
| 1,00 | 0,85 |
| 1,25 | 0,86 |
| 1,44 | 0,87 |
| 1,76 | 0,89 |
| 2,00 | 0,91 |
| 2,24 | 0,93 |
| 2,56 | 0,94 |
| 2,80 | 0,95 |
| 3,00 | 0,97 |
| 3,20 | 0,97 |
| 3,44 | 0,98 |
| 3,70 | 0,985 |
| ≈ 3,80 | encontro com a borda superior dianteira da lanterna `Para-lama` |

   - Perfil transversal como em `door_crease`, com o sinal da foto: acima da linha a lataria recolhe e fica virada para cima (clara); abaixo dela, fica virada para fora (escura). Queda de 6 a 10 mm em 40 mm (**estimativa**).
   - Passa pelas juntas das portas sem degrau.
2. **Borda saliente como deslocamento relativo, contínua em todo o arco.**
   - Remover `crown` e `face_out`.
   - Somar à superfície local `A_borda * (1 - smoothstep(0, largura_borda, d))`, onde `d` é a distância ao contorno real do recorte (`wheel_aperture`, que é elíptico), e não um raio fixo.
     - `largura_borda` = 39 mm na frente e 47 mm atrás.
     - `A_borda` = 6 a 8 mm (**estimativa**).
   - Logo depois, um canto côncavo de 2 a 3 mm, com 15 a 25 mm de largura, faz o sulco.
   - A borda **continua até a soleira** e pode diminuir nas pontas de baixo. Ela nunca fica mais de 10 mm acima da lataria a 100 mm do recorte.
3. **Face sobre a roda.** Uma convexidade larga e suave entre o sulco e a linha de caráter, sem borda externa definida.
   - Até 8 mm no alto da roda (**estimativa**), dissolvendo-se em 150 a 250 mm para os lados.
   - Atrás, a face sobe até a linha de caráter: é o "ombro" da Viasul.
4. **Largura máxima.** A meia-largura máxima continua em 863 mm, sem ficar presa no limite `min(WIDTH/2, …)`. Ajustar `widest` em `BODY` só se for preciso.

#### Critério de aceite

- **Linha de caráter:** `projetar.py` no mestre novo.
  - Diferença entre a linha da foto e a do modelo de +20 ± 20 mm em todas as estações de 1,44 a 3,76 m. O valor esperado é +20 por causa do desvio de topo.
  - Contraste da foto acima de 0,25 nas estações usadas.
- **Borda e sulco:**
  - pelo perfil radial (`conferir.py`), a meia-largura é máxima na beirada do recorte (0 a 5 mm para fora dela) a 0°, ±30° e ±60°, e cai de 6 a 8 mm até o fim da borda;
  - na 826312 alinhada, o sulco fica a 14 a 20 px da borda nas colunas 270 a 330 e 860 a 910.
- **Mapa de meias-larguras:** nenhuma célula com mais de +10 mm em relação à revisão 30 abaixo de z = 0,55 m.
- **Visual:**
  - nada de anel em volta dos arcos nos renders `roda-dianteira`, `roda-traseira`, `traseira-34` e `dianteira-34`;
  - linha de caráter contínua do farol à lanterna, como na 826312, na Viasul e no Drive 1.3 2024 (foto 05).
- Restrições gerais mantidas: cotas, silhueta e `validar.py`.

### Itens conferidos sem pedido

- **Parte de baixo do para-choque traseiro, no perfil:** a borda traseira medida por linhas de pixels na 826312 (`linhas.py`) recua cerca de 21, 56 e 99 mm a 90, 130 e 170 mm abaixo do ponto mais saliente. O modelo, pela tabela `tail`, recua 26, 46 e cerca de 100 mm nas mesmas alturas. Confere.
- **Capô:** sem ondulações acima de 1 mm na linha central (`ondulacoes.py`).
- **Cintura em planta:** corrigida na OS-HMI-3D-30. Nas vistas de frente e de trás, os pneus ficam por dentro da carroceria.
- **Manchas brancas nos vidros da vista superior:** são reflexos de luz. No sombreamento sólido elas não aparecem.

### Ordem sugerida

P-11 (substitui P-01 e P-02) → P-03 → P-05 (decisão do proprietário) → P-04 → P-06, P-07 e P-08 juntos (pequenos) → P-09 → P-10.
