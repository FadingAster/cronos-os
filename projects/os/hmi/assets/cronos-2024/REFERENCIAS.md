# Acervo de referências do Fiat Cronos

Fotos e desenhos usados para conferir o [modelo 3D](README.md). Os arquivos ficam na pasta local `referencias/`, fora do controle de versão, porque pertencem à Fiat, à Stellantis ou a terceiros. Este catálogo e os [hashes SHA-256](SHA256SUMS.txt) ficam no repositório. Os arquivos servem só como referência visual. O modelo usa geometria e materiais próprios.

Montei o acervo em 07/12/2026. As fotos oficiais vêm primeiro. Usei fotos de anúncios para cobrir os ângulos que a Fiat não publica de forma acessível.

## Atenção à geração do carro

A frente mudou no **MY2026**: a grade passou a ter barras verticais e letreiro FIAT, o para-choque ganhou entradas verticais e as rodas mudaram. O carro do projeto é **MY2024** e tem a frente do facelift MY2023, igual nas linhas 2023, 2024 e 2025. Use as imagens MY2026 só para perfil, vidros, colunas e, com cuidado, traseira. Na comparação visual, as lanternas e a tampa do porta-malas parecem iguais. Não confirmei se o para-choque traseiro mudou.

## Fontes

| Pasta ou prefixo | Origem | Evidência |
| --- | --- | --- |
| `oficial/stellantis-my23-*` | Imagens do release do facelift MY2023 no servidor de mídia da Stellantis (`stellantis3.dam-broadcast.com`). Os URLs vieram da cópia local da página do release. | Oficial |
| `oficial/fiat-br-<ano>-<código>-*` | Servidor do site Fiat Brasil, em `www.fiat.com.br/content/dam/fiat/products/359/<código>/1/<ano>/page/`. `hero` é a cor padrão. `cor-249` é a mesma vista na cor 249, branca. `profile` é uma miniatura da mesma vista, não um perfil lateral. | Oficial. A relação entre código e versão não aparece no URL e está **DESCONHECIDA**. |
| `oficial/fiat-site-my26-*` | Galeria do site atual em `cronos.fiat.com.br/asset/`, MY2026, imagens de 5761 × 3240 | Oficial, **outra frente** |
| `fiat-*` e `ft-*` na raiz de `referencias/` | Capa MY2024, imagens MY23 e fichas técnicas, conforme o [README](README.md#os-hmi-3d-04--07122026--referências-visuais) | Oficial |
| `viasul-perfil.webp` e `viasul-traseira-34.webp` | Fotos de estúdio republicadas pela concessionária Viasul Fiat | **PROVÁVEL** oficial, porque têm fundo e iluminação de estúdio da Fiat. A origem não foi confirmada. |
| `terceiros/uf-<anúncio>-NN.jpg` | Anúncios do Usado Fácil (`usadofacil.com.br/fotoscarrosano/...`) | Terceiros |
| `blueprints/tb-*` | Prévias públicas, com marca d'água, de desenhos vetoriais do the-blueprints.com, baixadas em 08/12/2026: "Fiat Cronos Drive Plus" 2023 em diante (desenho 28390; `-wm` com 1280 × 906 px e `-mid`) e "Fiat Cronos" 2018 em diante (desenho 19286, anterior ao facelift e não usado). Os vetoriais pagos não foram comprados. Usado no [experimento v7](v7-blueprint/README.md). | Terceiros. O desenho de 2023 não tem escala única e põe os centros dos pneus a 2.547 mm, apesar da cota de 2.521 mm. Detalhes em [V7-01 e V7-02](v7-blueprint/README.md). |
| Demais arquivos na raiz de `referencias/` | Anúncios e concessionárias, conforme o README | Terceiros |

Anúncios de terceiros usados:

| Anúncio | Carro | Loja |
| --- | --- | --- |
| 1397746 (BELKLJM) | Drive 1.3 2024/2024, branco | Invictus Car |
| 1390136 (BELDFIM) | Drive 1.0 2024/2025, branco | Rick Cars |
| 1366310 (BEIJHGG) | Drive 1.0 2024/2025, cinza | não identificada |
| 1385332 (BEKIHII) | Drive 1.3 MT 2024/2024, cinza | City Veículos |

## Cobertura por ângulo

Os lados seguem o carro: o lado esquerdo é o do motorista, e a tampa do tanque fica no lado direito. Classifiquei os lados visualmente, pela direção da frente e pela tampa do tanque quando ela aparece.

| Ângulo | Oficial MY23–MY25 | Terceiros MY24–MY25 | Observação |
| --- | --- | --- | --- |
| Frente reta | `fiat-br-2023-*-hero`, quase reta, levemente pela esquerda | `uf-1397746-08`, `uf-1390136-02`, `jotta-drive10-frontal`, `drive13-mt-1385332-2` | O 1397746 é um Drive 1.3 branco com tampões no lugar do farol de neblina, como o carro do projeto. |
| Frente ¾ esquerda | `stellantis-my23-826318`, `fiat-br-2024-afr-*`, `fiat-br-2025-*`, `fiat-my2024-capa`, `fiat-my23-drive13-sdesign-a` | `uf-1397746-01/06`, `uf-1390136-01`, `uf-1366310-01`, `drive13-mt-1385332` | |
| Frente ¾ direita | `stellantis-my23-826198` (Precision branco) | `uf-1397746-02/07`, `uf-1390136-03`, `uf-1366310-02`, `drive13-mt-1385332-3` | |
| Perfil esquerdo | `stellantis-my23-826312` (Drive 1.0), `fiat-my23-drive10`, `viasul-perfil` | `uf-1390136-10` | Usado para medir janelas e colunas |
| Perfil direito | nenhum | `uf-1397746-05`, `uf-1390136-09` | A tampa do tanque aparece à direita. |
| Traseira ¾ esquerda | `viasul-traseira-34` (provável oficial) | `uf-1397746-03`, `uf-1390136-04`, `uf-1366310-03`, `drive13-mt-1385332-4` | Na imagem Viasul, a dianteira aparece à esquerda e o emblema traseiro está na orientação normal. |
| Traseira ¾ direita | nenhum | `uf-1397746-04/09`, `uf-1390136-06`, `uf-1366310-04`, `drive13-mt-1385332-6` | |
| Traseira reta | nenhum | `uf-1397746-10`, `uf-1390136-05`, `like-traseira`, `drive13-mt-1385332-5` | |
| Vista superior | Desenho cotado `fiat-cvt-cotas-p21` (ficha FCA do CVT) | `blueprints/tb-cronos-drive-plus-2023-wm` (desenho de terceiro, com cerca de 5,8 mm/px) | **Falta foto.** A vista de cima fica só nos desenhos. |
| Lanternas, de perto | nenhum | `uf-1390136-07/08`, `uf-1366310-05` | |
| Faróis, de perto | `fiat-site-my26-fiat-cronos-farol` (MY26, outro farol) | `viasul-297` | |
| Rodas | nenhum para o MY24 | `uf-1366310-06` (liga leve do Drive 1.0) | O modelo usa calotas de 15 polegadas como escolha de apresentação. |
| Porta-malas e capô abertos | nenhum | `uf-1397746-11/12/13` | |
| Interior | `stellantis-my23-826297`, `fiat-my23-drive13-sdesign-b` | `uf-1397746-16`, `uf-1390136-11/21`, `uf-1385332-09…13` | Inclui painel, console manual e bancos. |
| Perfil e traseira MY26 | `fiat-site-my26-fiat-cronos-lateral` e `fiat-site-my26-fiat-cronos-traseira` | — | Usar só para comparar carroceria e lanternas |

Não inspecionei visualmente `fiat-site-my26-design_*.webp` e `fiat-site-my26-hero-cronos.webp`.

## Pendências e limitações

- A galeria de imprensa da Stellantis (`media.stellantis.com`) e o download em lote dos releases recusam acesso automatizado: HTTP 403 do Akamai. Não tentei contornar esse bloqueio. Fotos oficiais da traseira MY23–MY25 podem ser baixadas manualmente pelo navegador e colocadas em `referencias/oficial/`.
- Os buscadores DuckDuckGo e Bing e os sites Motor1 e Autoesporte também bloquearam o acesso automatizado.
- Falta uma foto real de cima. A melhor opção seria fotografar o próprio carro de um ponto alto, de frente, de trás e dos lados, o que também confirmaria acabamento, rodas e cor.
- Fotos de celular têm distorção de perspectiva. Medidas tiradas delas são aproximadas. As cotas vêm da [ficha do Drive 1.3 MT](referencias/ft-cronos-drive-13-mt.pdf).
