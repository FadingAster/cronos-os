# Cronos HMI — especificação visual e decisões de produto (07/12/2026)

**Estado:** decisões de planejamento aprovadas pelo proprietário; não equivalem a implementação ou validação técnica. A composição da Home e seus componentes foram aprovados individualmente. A imagem HD da conversa "Gerar interface Cronos OS" é referência conceitual, não aprovação de todos os detalhes. A arquitetura válida é [Qt/Rust/D-Bus sobre AGL](../../../docs/ARCHITECTURE.md). Não reabrir decisões sem solicitação.

## Processo de trabalho

Planejar as telas antes de implementar. Para cada tela, discutir funções e conteúdo, aprovar layout e componentes, produzir prévias, revisar sem introduzir recursos não solicitados. Depois prototipar em Qt com dados simulados explicitamente identificados, definir contratos de dados à medida que os requisitos surgirem e implementar os módulos do Core por necessidade. Não desenvolver todo o Core antecipadamente. Manter referências visuais e decisões versionadas, exclusivamente na branch de desenvolvimento até aprovação explícita de merge.

## Identidade visual

**Orbital Soft / Orbital Violet** é o tema atual. Branco perolado, lavanda, violeta; curvas orgânicas, geometria orbital, profundidade cinematográfica, iluminação suave, tipografia tecnológica legível e ambiente contínuo. A referência conceitual Porsche orienta somente estética e composição espacial, não funções nem marca. Não copiar indicadores ou botões da Porsche. Evitar molduras pesadas, excesso de neon, aparência de jogo e elementos decorativos sem função. Paleta aproximada (não definitiva): fundo #F8F7FC, superfície #FFFFFF, relevo #E7E1F2, ambiente #B49AE4, destaque #7835D5, texto #211933. Outros temas e acabamento noturno ficam para depois; contrastes e tamanhos de toque precisam de validação.

## Home — composição aprovada

```text
┌──────────────────────────────────────────────────────┐
│                    BARRA SUPERIOR                    │
├──────────────┬─────────────────────┬─────────────────┤
│              │                     │ AUTONOMIA       │
│ NAVEGAÇÃO    │ ESTADO GERAL        ├─────────────────┤
│ CINEMÁTICA   │ CRONOS 3D           │ TEMPERATURAS    │
│              │ PLATAFORMA          ├─────────────────┤
│              │ MONOLÍTICA          │ SISTEMA ELÉTRICO│
├──────────────┼─────────────────────┼─────────────────┤
│ CONSUMO      │ MINIPLAYER          │ VIAGEM          │
├──────────────┴─────────────────────┴─────────────────┤
│ NAVEGAÇÃO     MÍDIA    SERPENTE    VEÍCULO     APPS  │
└──────────────────────────────────────────────────────┘
```

Posições fixas; proporções finais dependem da tela. Os cinco quadrantes de telemetria são componentes independentes e personalizáveis. Conteúdos padrão abaixo; catálogo de widgets, mecanismo de escolha e persistência a detalhar. Personalizar com veículo estacionado. Mapa, cena central, miniplayer e barras fixos inicialmente; alertas prioritários não dependem de widgets escolhidos.

| Componente | Decisão aprovada | Conteúdo e aparência |
|---|---|---|
| Autonomia (direita, topo) | C — Orbital | Distância estimada em destaque; anel circular de combustível com percentual interno; não trocar por barra linear |
| Temperaturas (direita, meio) | A — Órbita dupla | Dois instrumentos semicirculares lado a lado, arrefecimento e óleo do motor, cada qual com seu arco |
| Sistema elétrico (direita, base) | C — Fluxo de energia | Tensão em V e histórico de linha com preenchimento suave; janela ilustrativa de 60 s |
| Consumo (inferior esquerdo) | B — Fluxo de eficiência | Média e instantâneo em km/l, gráfico com preenchimento suave; janela ilustrativa de 5 min |
| Viagem (inferior direito) | B — Linha do percurso | Distância percorrida, duração, linha curvada origem/posição/destino; trecho percorrido violeta e restante lavanda. Sem rota ativa, somente distância e duração |
| Miniplayer (inferior centro) | A modificada — Vinil orbital | Arte do álbum preenche toda a face circular, sem capa quadrada nem disco preto genérico; título, artista, anterior, play/pause, próxima e progresso |
| Navegação (esquerda) | B — Cinematográfica | Mapa em perspectiva 3D, edifícios discretos, rota violeta, posição, próxima conversão, distância, tempo restante e previsão de chegada. MapLibre aprovado como renderizador; dados cartográficos, busca, rotas e trânsito ainda a escolher |
| Plataforma central | A — Monolítica | Disco circular fino, liso, integrado ao piso, um anel luminoso discreto e símbolo da serpente gravado. Cronos em perspectiva 3/4 como protagonista |
| Indicador central | Estado geral como padrão de direção | Elemento circular abstrato atrás do veículo; significado exato, personalização e acabamento ainda pendentes; não confundir falta de dados com estado normal |
| Barra superior | A — Horizonte orbital | Contínua, curvas suaves; relógio e temperatura externa à esquerda, marca central, conectividade à direita |
| Barra inferior | A — Horizonte integrado | Contínua; cinco botões apenas: Navegação, Mídia, Serpente/Home, Veículo, Apps. Botão central circular maior. Pressionar e segurar para assistente é proposta não fechada |

Dados de exemplo (não medições): 420 km, 68%, 86 °C, 92 °C, 14,1 V, 12,8 e 15,2 km/l, 42,6 km, 1h24min. Não presumir que o Fiat exponha temperatura de óleo, autonomia, tensão ou outras informações. Tratar indisponível/desconectado/obsoleto explicitamente. Limiares, escalas e períodos de gráficos dependem de validação.

**Restrições da Home atual:** não inserir velocímetro, conta-giros, marcha D, modos esportivos, força G, pressão dos pneus, câmera/radar, ADAS, climatização, segundo carro, botões de telefone/configurações/início duplicados, logotipo Porsche ou widgets extras. Espaço negativo é intencional. Isso não exclui funções futuras em outras telas. Renderizações anteriores que infringiram essas regras foram rejeitadas.

## Referência HD de outra conversa

- Origem: conversa "Gerar interface Cronos OS", 07/12/2026, imagem "Painel Automotivo Cronos OS em Violeta Orbital.png" (15:30:46 UTC).
- PNG original: 1672 × 941, 1.921.252 bytes, SHA-256 `92ec177f6eb822dc7cb4ebee83b9a948cf5d645e763916ad2361d70c2b4970d6`.
- Inspeção visual: reúne navegação em perspectiva, Cronos provisório e plataforma, indicador central abstrato, três widgets à direita, consumo/miniplayer/viagem abaixo, barra superior e exatamente cinco botões no dock. Não contém velocímetro nem pressão de pneus. Os tempos, artes e dados são ilustrativos. A imagem não resolve o significado do indicador central nem prova a fidelidade do Master 3D. Salvar como referência de design, não ativo funcional nem arte definitiva de álbum.
- Destino reservado: `references/home-orbital-violet.png`. O binário original foi recuperado da biblioteca, mas a transferência direta ao GitHub não foi realizada nesta revisão. Não considerar o arquivo presente até verificar o commit correspondente; manter este registro de procedência para conferência.

## Companheiro de bordo e Master 3D

O carro é o corpo, a serpente é a consciência, a plataforma é o repouso. Na inicialização, serpente forma a plataforma, deixa o símbolo gravado e o carro/instrumentos aparecem. Na mídia, forma o disco cuja face vira a arte do álbum e desaparece. Não é mascote permanente nem robô independente. Durante a manobra de ré, não há serpente animada. Aparência, símbolo, voz, personalidade e animações definitivas pendentes. Alertas não esperam animações. Transições longas apenas em contexto adequado e estacionado.

O Master 3D está em desenvolvimento separado pelo Codex. Ativos Blender/GLB preliminares já existentes devem ser preservados; não reiniciar modelagem. Carro provisório nas prévias. Materiais, pivôs, peças animáveis, fidelidade, iluminação, desempenho e compatibilidade Qt Quick 3D ainda a validar.

**Estado em 08/12/2026.** O mestre oficial é o v5 r38. O ensaio [OS-HMI-Q3D-01](ensaios/quick3d-mestre/README.md) verificou no Qt 6.4.2 a importação, a hierarquia e os pivôs, e encontrou a correção de cor necessária. A iluminação da cena central, o desempenho no alvo e o Qt 6.12 seguem a validar.

## Parking Assist — design aprovado anteriormente

Carro em vista superior fixa durante a manobra, seis faixas curvas contínuas em leque atrás do veículo, quatro sensores físicos (lateral E/D e central E/D). Sem quatro cartões nem cenários/obstáculos inventados. Cor/intensidade localizada por leitura; seis níveis (1 distante, 6 próximo), mais ausência de detecção; mapeamento real não validado. Política de alertas adicionais laterais nos níveis 5–6 e centrais em 1–6 é proposta sujeita a teste, não altera a geometria nem suprime avisos originais. Sem câmera falsa: veículo não possui câmera de ré conforme proprietário. Abrir ao engatar ré sem esperar animação, retornar à tela anterior ao desengatar. Falha/timeout explicitamente diferente de ausência de obstáculo. Distâncias em cm somente com fonte validada; preservar avisos originais e independência. Linhas dinâmicas e câmera futura condicionadas a hardware, sinais e calibração. Não atuar na rede CAN durante prototipagem.

## Backlog visual

| Tela/domínio | Situação |
|---|---|
| Home | Layout e escolhas individuais aprovados; referência HD localizada; acabamento, indicador central e validação pendentes |
| Parking Assist | Design aprovado; implementação e integração pendentes |
| Inicialização / assistente | Conceito aprovado; aparência e animações pendentes |
| Navegação completa | Próxima tela sugerida; planejar conteúdo antes de desenhar |
| Player completo / rádio e fontes | Pendente; transição do player aprovada |
| Equalizador / palco sonoro | Pendente; Sound Studio Pro como proposta futura |
| Veículo / carroceria / iluminação / telemetria / consumo e viagens | Planejar por domínio; funções dependem de sinais e segurança |
| Diagnóstico / configurações / apps / conectividade / notificações | Pendente |
| Climatização | Avaliar compatibilidade |
| ADAS / Cronos Drive / Mobile | Futuro; não requisito da primeira entrega |

Próximo passo: revisar a referência HD sem rediscutir os componentes aprovados, fechar somente detalhes faltantes da Home e seguir para planejamento da navegação completa. Nenhum código ou integração física nesta revisão.
