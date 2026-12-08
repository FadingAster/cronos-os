# Conferência do Cronos MY2024: medidas, travas e fotos

Ferramentas do revisor para medir um mestre, impedir regressões e fotografar as alterações. Nenhum script altera ou salva o `.blend`. O executor (Codex) roda estes scripts antes de entregar uma revisão. O revisor (Claude) roda os mesmos scripts para conferir.

## Arquivos

| Arquivo | Para que serve |
| --- | --- |
| `medir.py` | Mede o mestre inteiro e grava um JSON: peças, cotas, grades de meia-largura, perfil lateral, topo, pontas, fundo, arcos, janelas, linha de caráter, juntas e lisura da lateral. |
| `comparar.py` | Confere a medição contra as travas e os alvos de `alvos.json` e contra a medição da base, por zonas de `zonas.json`. |
| `alvos.json` | Travas (`TRAVADO`), alvos de pedidos (`PENDENTE`) e referências (`INFORMATIVO`), cada um com sua fonte. |
| `zonas.json` | O que cada pedido pode mudar: seções e caixas em u e z, peças e cotas. |
| `fotos.py` | Renders padronizados das vistas (estúdio, rasante, zebra) e o modelo sobre as fotos reais 826312, Viasul e MY26. |
| `painel.py` | Antes e depois de duas pastas de fotos: imagens lado a lado e mapa em magenta do que mudou. |
| `fotos.ps1` | Atalho no Windows: `fotos.py` e, com `-Antes`, `painel.py`. |
| `conferir.ps1` | Atalho no Windows: medição, comparação, fotos e painel num comando. |
| `comparar_fotos.py` | Sondas de bordas: linha de caráter, juntas e soleira, modelo contra foto, na câmera reconstruída. |
| `recortar.py` | Recorte ampliado com grade de pixels, para medir à mão fotos e renders. |

## Protocolo anti-regressão (obrigatório em toda revisão)

O objetivo é impedir que uma correção desfaça outra. Exemplo real: na revisão em andamento da linha de caráter, a largura total continuou em 1.726 mm, mas a silhueta das portas afinou de 6 a 9 mm por lado.

1. **Antes de mexer**, tenha a medição e as fotos da base, que é o mestre de partida. As bases medidas estão na tabela abaixo. Para outra base, rode `conferir.ps1` nela sem `-Base`.
2. **Declare os pedidos** que a revisão vai fazer (P-xx de `PEDIDOS-REVISAO.md`). Só eles liberam mudanças, e só nas zonas de `zonas.json`.
3. **Gere o mestre novo** fora do arquivo de entrega, como de costume.
4. **Rode a conferência:**

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\projects\os\hmi\assets\cronos-2024\conferencia\conferir.ps1 `
       -Mestre tools\blender\<frente>\revisao\cronos-2024.blend `
       -Saida tools\blender\<frente>\conferencia `
       -Base tools\blender\cronos-v5-lisura-lateral\revisor\medicao.json `
       -Pedidos P-14,P-15 -Rapido
   ```

5. **Leia `<Saida>/conferencia.md`:**
   - **Travas** (`TRAVADO`): nenhuma pode falhar. Elas vêm da ficha do Drive 1.3 MT, do manual e da última silhueta aprovada.
   - **Alvos dos pedidos declarados**: precisam passar. Alvos de pedidos não declarados aparecem como `pendente`, sem reprovar.
   - **Regressão fora das zonas**: toda mudança acima da tolerância fora das zonas dos pedidos declarados reprova, mesmo que pareça melhora. Desfaça a mudança ou peça um novo pedido ao revisor.
6. **Conflito:** se uma trava impede um pedido, pare e registre o conflito em `PEDIDOS-REVISAO.md`. Não mude a trava nem o alvo para passar.
7. **Quem altera `alvos.json` e `zonas.json`:** só o revisor, ou outra pessoa com aprovação do proprietário. Toda alteração entra no README do modelo, com o motivo e a fonte.
8. **Entrega:** a revisão só fica pronta com `conferir.ps1` retornando 0 (`CONFERÊNCIA: PASSOU`), `validar.py` sem erros e o painel de antes e depois anexado ao registro.
9. **Render para o proprietário:** no fim de cada rodada, rode `modelar.py -- --render-only --out tools/blender/<frente>/revisao`. As seis imagens de estúdio saem em `revisao/renders/`. O comando completo está no item 7 da Regra 1 de `PEDIDOS-REVISAO.md`.

### Bases medidas

As pastas `tools/blender/*` ficam fora do Git. Cada medição pode ser refeita com `medir.py` no mesmo mestre, e o resultado sai idêntico. Isso foi conferido em 08/12/2026 nos mestres 30, 32 e 35, em formato 2, e nos 36 e 38, em formato 3. Fora `formato` e `lisura`, a medição em formato 3 da revisão 36 é idêntica à do executor, em formato 2. A da revisão 38 é idêntica à do executor.

| Mestre | Pasta da conferência | SHA-256 do mestre | Uso |
| --- | --- | --- | --- |
| Revisão 30 (`cronos-v5-cintura`) | `tools/blender/cronos-v5-cintura/conferencia/` | `1d8894561caf1375…` | Origem da silhueta em planta travada (T-18). Falha só na T-03: a emenda do para-choque passava 3,25 mm por lado. |
| Revisão 32 (`cronos-v5-paralamas`) | `tools/blender/cronos-v5-paralamas/conferencia/` | `004236d533d3a06c…` | Medição e fotos rápidas de referência. |
| Revisão 35, em andamento (`cronos-v5-linha-carater`) | `tools/blender/cronos-v5-linha-carater/conferencia/` | `25a4487d702c8ba3…` | Base da rodada de P-12 e P-13. Medição, conferência contra a 32, fotos rápidas e painel. |
| Revisão 36 (`cronos-v5-silhueta-linha`), conferência do executor | `tools/blender/cronos-v5-silhueta-linha/conferencia/` | `8f7e3e7958a1e66f…` | Formato 2, sem `lisura`. Passou nas travas que existiam então. |
| Revisão 36, conferência do revisor | `tools/blender/cronos-v5-silhueta-linha/revisor/` | `8f7e3e7958a1e66f…` | Base das correções C-1 a C-4. Formato 3. Falha na T-21. Fotos com as vistas `paralama-*`, painel contra a 35, evidências e scripts da OS-HMI-3D-37. |
| Revisão 38 (`cronos-v5-lisura-lateral`), conferência do executor | `tools/blender/cronos-v5-lisura-lateral/conferencia/` | `5b3e1327c8ce13f0…` | Formato 3. Passou. Fotos em luz rasante e zebra. |
| Revisão 38, conferência do revisor | `tools/blender/cronos-v5-lisura-lateral/revisor/` | `5b3e1327c8ce13f0…` | **Base da próxima rodada.** Formato 3. Passou. Fotos em estúdio e rasante, painel contra a 36 e evidências da OS-HMI-3D-39. |

## Fotos para ver as alterações

```powershell
# Conjunto de revisão (12 vistas, luz de estúdio e rasante, 3 fotos reais), meia resolução
powershell -ExecutionPolicy Bypass -File .\projects\os\hmi\assets\cronos-2024\conferencia\fotos.ps1 `
    -Mestre <mestre.blend> -Saida <pasta> -Rapido

# O mesmo, com antes e depois contra outra rodada feita com as mesmas opções
powershell -ExecutionPolicy Bypass -File .\projects\os\hmi\assets\cronos-2024\conferencia\fotos.ps1 `
    -Mestre <mestre.blend> -Saida <pasta> -Antes <pasta-da-base> -Rapido

# Só algumas vistas, todas as luzes
... fotos.ps1 -Mestre <mestre.blend> -Saida <pasta> -Vistas linha-carater,roda-traseira -Modo todos

# Nomes das vistas
... fotos.ps1 -Listar
```

- **Vistas do conjunto `conferencia`:** `perfil-esq`, `perfil-dir`, `topo`, `frente`, `traseira`, `dianteira-34`, `traseira-34`, `linha-carater`, `roda-dianteira`, `roda-traseira`, `paralama-dianteiro` e `paralama-traseiro`. As duas últimas, acrescentadas na OS-HMI-3D-37, olham a lateral E de perto e quase de perfil (u 0,6 a 1,3 e 3,4 a 4,0). Em luz rasante e zebra, mostram dobras e sulcos que as vistas `roda-*` não mostram. Uma base gerada antes delas fica sem esse par no painel; as fotos novas saem mesmo assim. `-Vistas todas` acrescenta `dianteira-34-dir`, `traseira-34-dir`, `roda-*-rasante`, `tampa-traseira` e `frente-detalhe`.
- **Luzes:**
  - `estudio` é a luz da cena;
  - `rasante` é um sol baixo, que mostra vincos, linha de caráter e relevos;
  - `zebra` reflete faixas horizontais na pintura e mostra ondulações e quebras de continuidade.
- **Fotos reais:**
  - `foto-<foto>-modelo.png` é o modelo na câmera reconstruída da foto;
  - `-bordas` é a foto com as bordas do modelo em vermelho;
  - `-mistura` é metade foto e metade modelo.
- **Tempo:** com `-Rapido`, o conjunto completo leva cerca de 2 a 2,5 minutos por mestre. A medição leva cerca de 20 s.
- **Painel** (`<pasta>/painel/painel.md`):
  - para cada imagem, mostra a porcentagem de pixels alterados e os trechos das mudanças;
  - nas vistas de perfil, os trechos vêm em u e z (m). A orientação foi conferida pela maçaneta dianteira, que caiu em u 1,96–2,18.
  - magenta marca diferença de cor, não a direção da mudança. Confira no par antes e depois e nas medidas.
- O painel só compara imagens do mesmo tamanho. Gere a base e a revisão com as mesmas vistas, luzes e `-Rapido`.
- **Limite das fotos:** em pintura branca, mudanças de 10 a 40 mm na linha de caráter quase não aparecem no perfil ortográfico. Use a vista `linha-carater` com luz rasante e, para números, `comparar.py` (`perfil|u|...`) e `comparar_fotos.py`.

## Uso direto, sem os atalhos

Na raiz do repositório, com caminhos absolutos:

```text
tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup <mestre.blend> --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/medir.py -- <saida.json>
tools/blender/blender-4.5.17-windows-x64/4.5/python/bin/python.exe projects/os/hmi/assets/cronos-2024/conferencia/comparar.py --novo <novo.json> [--base <base.json>] [--pedidos P-12,P-13] [--relatorio <saida.md>] [--limite 12]
tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup <mestre.blend> --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/fotos.py -- <pasta> [--vistas a,b] [--modo estudio,rasante] [--fotos 826312,viasul,my26|nenhuma] [--rapido]
tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/painel.py -- <antes> <depois> <saida> [--limiar 0.06]
```

- Sem `--python-exit-code 1`, um erro de Python no script termina o Blender com código 0. Isso foi testado no Blender 4.5.17.
- O Blender não abre imagens por caminho relativo. Os atalhos `.ps1` já convertem os caminhos.
- Os códigos de saída de `comparar.py` são 0 (passou), 1 (falhou) e 2 (pedido sem zona ou erro de uso).

## Medição (`medir.py`, formato 3)

- **Eixos:** x é lateral, com o lado esquerdo (motorista) em x negativo; y é longitudinal, com a frente em +y; z é a altura sobre o piso. `u = 2,182 − y` é a distância a partir da ponta dianteira.
- **Unidades:** milímetros, salvo indicação. Mudar a grade de amostragem muda `FORMATO`.
- **Seções:**
  - `pecas`: caixa, centroide e hash da geometria de cada peça;
  - `cotas`: ficha, ângulos e vão livre;
  - `meia_largura`: grade y × z de raios vindos de −x, na pele da carroceria;
  - `perfil_lateral`: só a `Lateral E`, em u de 0,50 a 3,90 a cada 0,10 m e em z a partir de 0,60 a cada 2,5 mm;
  - `simetria`: lado direito contra o esquerdo, sem emblemas e sem a tampa do tanque;
  - `topo`, `pontas` e `fundo`: linhas de raios de cima, das pontas e de baixo;
  - `arcos`: raio da borda da chapa por ângulo, a partir do centro de cada roda;
  - `janelas_perfil`: sequência de materiais por estação;
  - `linha_carater`: sonda antiga de curvatura;
  - `juntas_u_por_z`: u das juntas das portas e das emendas em cada altura, pela interseção das arestas com o plano;
  - `lisura` (formato 3): dobras, sulcos e calombos na pintura da lateral E. Veja abaixo.
- **Origem:** `arquivo_sha256` identifica o mestre medido.

**Seção `lisura`** (formato 3, trava T-21):

- **Grade:** raios horizontais de −x para +x, de u 0,55 a 3,95 m a cada 5 mm e de z 0,60 a 1,08 m a cada 10 mm. Só valem impactos na pintura de uma peça `Lateral E`, com |n_x| ≥ 0,5.
- **Desvio:** meia-largura do ponto menos a média das pontas da corda. A corda tem ±25 mm em u, na mesma altura, ou ±20 mm em z, na mesma estação. Positivo é convexo. A corda inteira, inclusive os pontos intermediários, precisa cair na mesma peça. Assim ficam de fora juntas, bordas dos arcos, lanternas, maçanetas e emendas.
- **Campos:** `convexo` e `concavo` trazem `[desvio, u, z]`. `grupos` junta os pontos acima de 2 mm, com faixa em u e z, número de pontos e pior desvio. No eixo z, só entram concavidades, porque a linha de caráter é uma convexidade esperada.
- **Calibração:**

  | Mestre | u convexo | u côncavo | z côncavo |
  | --- | ---: | ---: | ---: |
  | Revisão 30 | 1,33 | −0,67 | −0,76 |
  | Revisão 35 (em andamento) | 1,35 | −2,75 | −3,23 |
  | Revisão 36 | 7,70 | −8,57 | −8,58 |

  A revisão 36 tem dobras e um sulco visíveis em luz rasante, nos pontos que a seção aponta. Na revisão 35, o −3,23 é o degrau da linha antiga sobre o arco traseiro, que o P-13 substituiu.
- **Relatório:** `comparar.py` lista os grupos em "Lisura da lateral E", logo depois das travas.

## Chaves de `alvos.json`

| Chave | Valor |
| --- | --- |
| `cotas.<nome>` | Cota da medição, por exemplo `cotas.largura_sem_retrovisores`. |
| `simetria` | Maior diferença entre os lados (mm). |
| `cintura_planta_pct` | Queda da silhueta mais estreita das portas (u de 1,40 a 2,80) em relação à mais larga do carro (%). |
| `silhueta\|<u>` | Meia-largura máxima em z na estação u (silhueta em planta). |
| `peca\|<nome>\|<campo>` | Campo da caixa da peça: `centro_u`, `comprimento_u`, `min_u`, `max_u`, `centro_z`, `min_z`, `max_z`, `altura` ou `meia_largura_max`. |
| `junta\|<peça>\|<z>\|<perto>` | u da junta na altura z, no grupo mais perto de `perto` (mm). |
| `perfil\|<u>\|<métrica>` | Forma da `Lateral E` na estação u: `z_linha`, `curvatura_linha`, `queda_40`, `inclinacao_acima`, `inclinacao_minima_acima`, `segunda_convexidade`, `topo_da_peca` e `largura_abaixo`. |
| `arco\|<eixo>\|<ângulo>` | Raio da borda da caixa de roda (`dianteira` ou `traseira`, de −90° a 90°). |
| `fundo\|<x>\|<u>` | Altura do primeiro impacto de baixo para cima. |
| `meia\|<u>\|<z>` | Meia-largura na grade. |
| `janela\|<u>` | Altura em que termina a primeira faixa de pintura do perfil, que é a linha da janela. |
| `carater\|<u>`, `carater_queda\|<u>` | Sonda antiga da linha de caráter. |
| `lisura\|<eixo>\|<lado>` | Maior desvio da seção `lisura`: eixo `u` ou `z`; lado `convexo` (maior positivo) ou `concavo` (mais negativo), em mm. Usado pela T-21. |

Cada alvo tem `chave` ou `serie` (com `{u}`) mais `pontos`, e a faixa em `alvo` ± `tol` ou em `min`/`max`. Também traz `estado`, `pedido` (nos pendentes) e `fonte`.

**Métricas de `perfil`:**

- A meia-largura da `Lateral E` é suavizada com o núcleo [1, 4, 6, 4, 1]/16. Depois vêm as derivadas d1 = dw/dz e d2.
- A linha é o mínimo de d2 entre z 0,74 e 1,06.
- `queda_40` é w(linha − 20 mm) − w(linha + 20 mm).
- `inclinacao_acima` é a média de d1 de +10 a +35 mm.
- `inclinacao_minima_acima` é o maior d1 de +10 mm até 15 mm abaixo do topo da peça.
- `segunda_convexidade` é o maior −d2 de +30 mm até o mesmo limite.

## Tolerâncias e leitura do relatório

- **Regressão:**
  - cotas: 0,5 mm (0,1° nos ângulos);
  - peças, meia-largura, perfil lateral, topo, pontas e fundo: 1 mm;
  - arcos: 2,1 mm;
  - juntas: 2 mm;
  - linha de caráter: 3 mm (queda 1 mm);
  - janelas: 3,5 mm.
- **Saltos:**
  - nos raios de topo, pontas e fundo, uma variação acima de 50 mm quer dizer que o raio trocou de superfície. Isso acontece com raio rasante, ou com uma peça que surgiu ou sumiu. Na linha de caráter, o limite é 40 mm.
  - o relatório mostra `salto` e o ponto onde a geometria mudou, que é o impacto mais perto da origem do raio. Esse ponto é o que precisa estar na zona.
- **Locais:** uma mudança da linha de caráter só fica liberada quando as alturas antiga e nova estão dentro da zona.
- **Cotas de texto:** `peca_mais_larga_sem_retrovisores`, por exemplo, aparece com os dois nomes e `≠`.

## Limitações conhecidas

- O perfil lateral só lê a `Lateral E`. Juntas, maçanetas e frestas cortam a peça. A estação u 2,40 cai na fresta da coluna B, e por isso os alvos da linha usam u 2,50.
- A simetria confere o lado direito numa grade mais grossa: um ponto em cada 4 em y e um em cada 2 em z.
- A linha de caráter vem da maior curvatura. Perto dos arcos, um relevo forte pode tomar o lugar da linha e aparecer como `salto`.
- Os alvos tirados das fotos dependem da câmera reconstruída (`v6/ajuste_silhueta.py`). O topo do modelo fica cerca de 20 mm abaixo da foto na mesma câmera. Os alvos de linha, maçanetas e juntas foram medidos sem desconto, porque a linha da janela confere sem desvio.
- A T-18 vem da revisão 30, que tinha a emenda do para-choque saliente. A trava cobre só a silhueta da lateral; a T-03 cobre os acessórios.
- Em `comparar_fotos.py`, `foto_menos_modelo_mm` é medido no sentido da varredura de cada sonda. Na linha de caráter e nas outras varreduras para baixo, positivo quer dizer foto mais abaixo. Para comparar alturas, use `z` e `z_foto`.
- A T-21 lê só a lateral E, entre u 0,55 e 3,95 e z 0,60 e 1,08. Ela não cobre capô, tampa, para-choques nem a dobra do P-03, que fica além de u 3,94. A dobra de uma junta ou de uma borda de arco também fica fora, porque a corda não pode cruzar outra peça. Uma feição real mais fechada que o limite, sustentada por foto, exige pedido e revisão da trava pelo revisor.
