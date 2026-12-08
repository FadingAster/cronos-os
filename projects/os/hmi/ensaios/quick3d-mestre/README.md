# Ensaio do mestre do Cronos no Qt Quick 3D

## OS-HMI-Q3D-01 · 08/12/2026 · Mestre v5 r38 no Qt Quick 3D 6.4.2

**Evidência:**

- CONFIRMADO, nesta instalação, para a importação, a hierarquia, os pivôs das rodas e o espaço de cor;
- CONFIRMADO, por comparação com o Blender, para a origem das manchas nas portas;
- DESCONHECIDO para o Qt 6.12 do AGL e para o hardware da central.

**Trabalho:** VALIDADO como ensaio em desktop. **Escopo:** ensaio APROVADO pelo proprietário em 08/12/2026, que o escolheu como próximo passo do Cronos OS depois de declarar o mestre v5 r38 oficial. A correção de cor fica SUGERIDO.

**Pergunta.** O GLB oficial do Cronos entra no Qt Quick 3D com materiais, hierarquia e pivôs utilizáveis pela HMI? O que precisa mudar no caminho até a tela?

**Resposta curta.** Entra, com três cuidados:

1. as cores precisam de conversão de linear para sRGB;
2. a câmera precisa de planos de corte em metros;
3. a iluminação define a cor percebida da pintura.

As manchas que aparecem nas portas vêm da superfície do GLB sob essa luz, e não do Qt.

### Ambiente

| Item | Versão |
|---|---|
| Sistema | Windows 11 com WSL 2, Ubuntu 24.04, kernel `6.18.33.2-microsoft-standard-WSL2` |
| Qt | 6.4.2 do apt: `qt6-base-dev`, `qt6-declarative-dev`, `qt6-quick3d-dev`, `qt6-quick3d-dev-tools`, `qt6-quick3d-assetimporters-plugin` e módulos QML. A instalação somou 129 pacotes e 259 MB, autorizada pelo proprietário ao escolher o ensaio. |
| Compilação | CMake 3.28.3 e g++ 13.3.0 |
| Gráficos | Mesa 25.2.8. Por padrão, llvmpipe (CPU). Com `GALLIUM_DRIVER=d3d12`, D3D12 sobre Intel UHD Graphics 630. |
| Comparação | Blender 4.5.17 LTS no Windows, EEVEE, instância separada em segundo plano |

O alvo é diferente. A demo AGL Vimba 22.0.1 do projeto traz Qt 6.12.0 (`qtbase`, `qtdeclarative`, `qtwayland`, `qtsvg`, `qtpositioning`), mas não traz `qtquick3d`. Fonte: [manifesto da demo](../../../../../tools/agl-demo/agl-ivi-demo-flutter-qemux86-64.manifest).

**Entrada:** `tools/blender/cronos-v5-lisura-lateral/revisao/cronos-2024-agl.glb`, fora do Git, SHA-256 `e49019bcb07d65fa5d6dd738f2249cbcb4fb7af6b8d491ea4b582a7e7bb645c1`, igual ao registrado para a r38.

### Método

| Arquivo | Função | SHA-256 |
|---|---|---|
| [inspecionar_glb.py](inspecionar_glb.py) | Inventário do GLB só com a biblioteca padrão: nós, materiais, extensões, triângulos e AABB por malha | `6796ae6e…` |
| [gerar.sh](gerar.sh) | Roda o `balsam` do Qt, confere os ids e expõe carroceria e rodas como `property alias`. Com `--corrigir-cor`, chama [corrigir_cor.py](corrigir_cor.py). | `4520b781…` / `31321222…` |
| [main.cpp](main.cpp) e [CMakeLists.txt](CMakeLists.txt) | Abre a cena, salva uma captura por pose e mede 5 s de giro sem vsync, além do RSS. Recusa o backend de software, que não desenha 3D. | `10fa7639…` / `f85d1db8…` |
| [cena.qml](cena.qml) | Cena de ensaio, que não é a Home aprovada. Fundo `#F8F7FC`, céu procedural, luz direcional com sombra, MSAA alto, tonemap filmic e um piso de teste. | `935bf108…` |
| [cor.qml](cor.qml) | Mesma cor em 2D, em 3D como o balsam gerou e em 3D convertida, sem luz | `3447b027…` |
| [vetores.qml](vetores.qml) e [blender_mesma_luz.py](blender_mesma_luz.py) | Pegam do Qt a direção da luz e a câmera e renderizam o mesmo GLB no Blender com elas | `f058d6d9…` / `73aaa803…` |
| [amostrar_png.py](amostrar_png.py) | Lê pixels de PNG só com a biblioteca padrão | `2891f834…` |
| [ensaiar.sh](ensaiar.sh) | Faz tudo acima, menos o Blender | `01d1a6ee…` |

Reprodução no Ubuntu, com o Qt instalado:

```bash
bash ensaiar.sh <cronos-2024-agl.glb> ~/cronos-q3d-repro --corrigir-cor
```

A última execução, feita a partir desta pasta numa pasta de trabalho nova, terminou com código 0 e repetiu os resultados abaixo.

### Resultados observados

**1. O GLB.** 276 nós, 270 malhas, 36 materiais, nenhuma textura, animação, câmera ou esqueleto. São 257.555 triângulos e 151.942 vértices. Gerador Khronos glTF Blender I/O v4.5.51. A única extensão é `KHR_materials_clearcoat`, usada pelos 36 materiais. Três materiais usam `BLEND`: para-brisa, vidros laterais e traseiro, e cobertura dos faróis. A caixa envolvente mede 1,982 × 1,674 × 4,379 m (X, Y, Z) e começa em Y = 0.

**2. Conversão.** O `balsam` levou 0,27 s e gerou 270 arquivos `.mesh`, num total de 7,3 MB. O QML resultante tem 270 `Model` e 37 `PrincipledMaterial`: os 36 do GLB e um `_material` padrão, que nenhuma malha usa.

- **Preservado:**
  - a hierarquia `cronos_2024` → `habit_culo_vis_vel` e quatro nós `roda_*`;
  - as unidades em metros, sem escala;
  - o clearcoat, como `clearcoatAmount` e `clearcoatRoughnessAmount`;
  - a transparência dos vidros (alfa 0,62);
  - o emissivo dos DRL e das guias ópticas.
- **Perdido:** os nomes originais. Os ids perdem acentos e espaços (por exemplo, `Habitáculo visível` vira `habit_culo_vis_vel`), e não há `objectName`. Por isso o gerador expõe os nós por `property alias`.
- **Opções do balsam:**
  - desligar juntas `optimizeGraph` e `preTransformVertices` gerou saída idêntica byte a byte;
  - desligar `fixInfacingNormals` deixou idênticas as malhas em `meshes/`; o QML dessa rodada não foi comparado;
  - desligar `joinIdenticalVertices` alterou 4 malhas;
  - desligar todas alterou 258 malhas, sem diferença visível na captura.

**3. Pivôs das rodas.** Os nós `Roda …` ficam em X = ±0,7315 m na dianteira e ±0,75 m na traseira, Y = 0,3015 m, e Z = −1,339 m (dianteira) e 1,182 m (traseira). Isso corresponde a bitolas de 1.463 e 1.500 mm, entre-eixos de 2.521 mm e raio de 301,5 mm. O centro do pneu coincide com a origem do nó. Na [vista de baixo](capturas/inferior-esterco.png), as rodas dianteiras esterçadas a 25° giram no próprio cubo. Nas coordenadas do Qt, a frente fica em −Z e o lado E em −X.

**4. Espaço de cor.** O glTF guarda `baseColorFactor` em linear. O balsam 6.4.2 grava esse valor direto em hex: a pintura, com fator 0,77/0,751/0,714, vira `#c4c0b6`. O Qt lê o hex como sRGB. Resultado do [ensaio de cor](capturas/ensaio-cor.png):

| Amostra | Cor de entrada | Pixel sem tonemap (saída linear) | Pixel com tonemap linear |
|---|---|---|---|
| Rectangle 2D | `#c4c0b6` | `#c4c0b6` | `#c4c0b6` |
| 3D como o balsam gerou | `#c4c0b6` | `#8d8677` | `#c4c0b6` |
| 3D convertido para sRGB | `#e3e1dc` | `#c4c0b6` | `#e3e1dc` |

A pintura chega ao renderizador com 0,553 linear em vez de 0,77, e o mesmo erro vale para todas as cores. Com `--corrigir-cor`, as 36 `baseColor` são convertidas e o alfa fica igual. Na cena com céu e tonemap filmic, os pixels da pintura sobem de 12 a 14 níveis, por exemplo de `#919c9f` para `#9faaae` no capô. Mesmo assim, a pintura continua azulada pela luz do céu procedural. Compare [antes](capturas/dianteira-34-cor-original.png) e [depois](capturas/dianteira-34.png).

**5. Manchas nas portas.** Em ¾ dianteira e no perfil aparecem faixas escuras nas portas e no para-lama dianteiro. Diagnóstico:

| Variante | Manchas |
|---|---|
| Cena completa | presentes |
| Sem sombra | presentes. Não é *shadow acne*. |
| Sem sombra e sem céu, só a luz direcional | presentes |
| Balsam com todos os passos opcionais desligados | presentes |
| Blender 4.5.17, mesmo GLB, mesma câmera e mesma luz, sem sombra e sem ambiente | presentes, no mesmo lugar |

[Qt](capturas/sem-ambiente-qt.png) · [Blender](capturas/sem-ambiente-blender.png)

Interpretação: o sombreamento vem da superfície e das normais do GLB sob uma luz que vem de cima, da esquerda e de trás. A importação do Qt não é a causa. O ensaio **não** avalia se é o vinco lateral do desenho do Cronos ou um defeito. Na conferência da r38 (OS-HMI-3D-39, com luz rasante e zebra no Blender), a T-21 passou com até 1,45 mm. Essa conferência usou outra iluminação.

**6. Câmera.** A `PerspectiveCamera` usa por padrão `clipNear` 10 e `clipFar` 10.000, valores que supõem centímetros. Com o carro em metros, a cena usa 0,1 e 100.

**7. Custo, só indicativo.** Janela de 1280 × 720, 5 s de giro sem vsync:

| Caminho gráfico | Mediana por quadro | p95 | Primeiro quadro | RSS final |
|---|---|---|---|---|
| llvmpipe (CPU) | 171 a 185 ms em 4 execuções | 189 a 205 ms | 9,3 a 11,3 s | 498 a 519 MiB |
| D3D12 sobre Intel UHD 630 | 23,4 / 25,4 / 29,7 / 40,2 ms em 4 execuções | 28 a 55 ms | 3,0 a 3,4 s | 279 a 312 MiB |

O carregamento do QML (`setSource`) levou de 93 a 119 ms. A variação entre execuções no D3D12 é grande. A GPU integrada é compartilhada com o Windows e passa por tradução D3D12. **Esses números não representam a central nem o Qt 6.12.**

### Implicações para a HMI

- O GLB pode alimentar a cena central da Home sem retrabalho no mestre. O componente gerado expõe rodas e carroceria para animação, e os pivôs estão certos.
- O caminho GLB → QML precisa de uma etapa de cor enquanto o balsam se comportar como no 6.4.2.
- A cor percebida do "branco perolado" depende do ambiente de luz da Home, que ainda é uma decisão de design. O céu procedural padrão deixa o branco azulado.
- A imagem AGL do Cronos precisará incluir `qtquick3d`, que não está na demo Flutter. A licença do Qt Quick 3D já consta das decisões pendentes da [arquitetura](../../../../../docs/ARCHITECTURE.md#decisões-pendentes).

### Limitações

- Qt 6.4.2 do Ubuntu, e não o 6.12 do AGL. O balsam, o renderizador e o suporte a materiais podem ter mudado.
- Não testado: o `RuntimeLoader` (importação em tempo de execução), a VM AGL e o hardware da central.
- A cena é de ensaio. Luz, céu, tonemap e piso não são o design aprovado da Home.
- A tela do alvo e a resolução da área 3D da Home ainda não foram definidas.

### Pendências e retomada

1. **Decisão do proprietário: tratamento da cor.** Alternativas:
   - (a) manter `--corrigir-cor` no gerador;
   - (b) primeiro verificar o balsam do Qt 6.12 e só corrigir se o erro continuar;
   - (c) ajustar as cores à mão nos materiais da HMI.

   Recomendação: (b), usando o mesmo `cor.qml`. Até lá, usar (a) nos protótipos.
2. **Revisor e executor do mestre:** conferir as faixas das portas contra fotos com luz parecida, de cima, da esquerda e de trás, para saber se correspondem ao vinco lateral. Use as duas capturas sem ambiente.
3. **Promoção da r38** para `assets/cronos-2024/` continua com o Codex, como registrado na decisão do mestre oficial.
4. **Próximo ensaio técnico sugerido:** repetir este ensaio com Qt 6.12. O caminho viável será identificado (SDK do Qt, contêiner ou imagem AGL com `qtquick3d`) antes de instalar qualquer coisa.

**Ponto de retomada:** rodar `ensaiar.sh` com outra versão do Qt e comparar o ensaio de cor e as capturas com as desta pasta.
