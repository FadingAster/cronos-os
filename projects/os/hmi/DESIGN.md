# Cronos HMI — especificação visual e decisões de produto (atualizado em 08/12/2026)

**Estado:** decisões de planejamento aprovadas pelo proprietário; não equivalem a implementação ou validação técnica. A composição da Home e seus componentes foram aprovados individualmente. A imagem HD da conversa "Gerar interface Cronos OS" é referência conceitual, não aprovação de todos os detalhes. A arquitetura válida é [Qt/Rust/D-Bus sobre AGL](../../../docs/ARCHITECTURE.md). Não reabrir decisões sem solicitação.

## Processo de trabalho

Planejar as telas antes de implementar. Para cada tela, discutir funções e conteúdo, aprovar layout e componentes, produzir prévias, revisar sem introduzir recursos não solicitados. Depois prototipar em Qt com dados simulados explicitamente identificados, definir contratos de dados à medida que os requisitos surgirem e implementar os módulos do Core por necessidade. Não desenvolver todo o Core antecipadamente. Manter referências visuais e decisões versionadas, exclusivamente na branch de desenvolvimento até aprovação explícita de merge.

## Identidade visual

**Orbital Soft / Orbital Violet** é o tema atual. Branco perolado, lavanda, violeta; curvas orgânicas, geometria orbital, profundidade cinematográfica, iluminação suave, tipografia tecnológica legível e ambiente contínuo. A referência conceitual Porsche orienta somente estética e composição espacial, não funções nem marca. Não copiar indicadores ou botões da Porsche. Evitar molduras pesadas, excesso de neon, aparência de jogo e elementos decorativos sem função. Paleta aproximada (não definitiva): fundo #F8F7FC, superfície #FFFFFF, relevo #E7E1F2, ambiente #B49AE4, destaque #7835D5, texto #211933. Orbital Horizon (diurno) e Orbital Sapphire (noturno) foram explorados como variantes da mesma composição. O proprietário rejeitou o dourado excessivamente forte. A última prévia, com azul, lavanda e champanhe discreto, foi apresentada, mas ainda não recebeu aprovação explícita. Paletas finais, alternância automática por nascer/pôr do sol e modos manuais permanecem propostas; contrastes, luminância e tamanhos de toque precisam de validação. Orbital Violet continua como referência aprovada.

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

Posições fixas; proporções finais dependem da tela. Os cinco quadrantes de telemetria são componentes independentes e personalizáveis. Conteúdos padrão abaixo; personalização aprovada: toque prolongado em um dos cinco espaços abre catálogo de instrumentos, substituição individual com adaptação às dimensões, configuração salva automaticamente e opção de restaurar padrão. Personalizar somente com veículo estacionado. Catálogo completo e implementação ainda pendentes. Mapa, cena central, miniplayer e barras fixos inicialmente; alertas prioritários não dependem de widgets escolhidos.

| Componente | Decisão aprovada | Conteúdo e aparência |
|---|---|---|
| Autonomia (direita, topo) | C — Orbital | Distância estimada em destaque; anel circular de combustível com percentual interno; não trocar por barra linear |
| Temperaturas (direita, meio) | A — Órbita dupla | Dois instrumentos semicirculares lado a lado, arrefecimento e óleo do motor, cada qual com seu arco |
| Sistema elétrico (direita, base) | C — Fluxo de energia | Tensão em V e histórico de linha com preenchimento suave; janela ilustrativa de 60 s |
| Consumo (inferior esquerdo) | B — Fluxo de eficiência | Média e instantâneo em km/l, gráfico com preenchimento suave; janela ilustrativa de 5 min |
| Viagem (inferior direito) | B — Linha do percurso | Distância percorrida, duração, linha curvada origem/posição/destino; trecho percorrido violeta e restante lavanda. Sem rota ativa, somente distância e duração |
| Miniplayer (inferior centro) | A modificada — Vinil orbital | Arte do álbum preenche toda a face circular, sem capa quadrada nem disco preto genérico; título, artista, anterior, play/pause, próxima e progresso. Disco gira suavemente durante reprodução; pausado, fica estático com a mesma capa; sem sessão, disco estático neutro nas cores e materiais do tema, sem serpente nem capa fictícia. Troca suave de capas |
| Navegação (esquerda) | B — Cinematográfica | Mapa em perspectiva 3D, edifícios discretos, rota violeta, posição, próxima conversão, distância, tempo restante e previsão de chegada. Sem rota, Modo Exploração aprovado: mapa acompanha posição e orientação em perspectiva 3D, sem instruções de conversão, distância restante ou previsão de chegada. MapLibre aprovado como renderizador; dados cartográficos, busca, rotas e trânsito ainda a escolher |
| Plataforma central | A — Monolítica | Disco circular fino, liso, integrado ao piso, um anel luminoso discreto e símbolo da serpente gravado. Cronos em perspectiva 3/4 como protagonista |
| Indicador central | Estado geral como padrão de direção | Arco único e simples atrás do veículo, sem escala ou instrumento adicional; indica repouso, funcionamento, atenção e falha crítica. Repouso neutro, funcionamento na cor do tema, atenção âmbar, falha crítica vermelha com aviso explícito; geometria fixa, acabamento a validar. Não confundir falta de dados com estado normal |
| Barra superior | A — Horizonte orbital | Contínua, curvas suaves; relógio e temperatura externa à esquerda, marca central, conectividade à direita |
| Barra inferior | A — Horizonte integrado | Contínua; cinco botões apenas: Navegação, Mídia, Serpente/Home, Veículo, Apps. Botão central circular maior. Pressionar e segurar para assistente é proposta não fechada |

Dados de exemplo (não medições): 420 km, 68%, 86 °C, 92 °C, 14,1 V, 12,8 e 15,2 km/l, 42,6 km, 1h24min. Não presumir que o Fiat exponha temperatura de óleo, autonomia, tensão ou outras informações. Tratar indisponível/desconectado/obsoleto explicitamente. Limiares, escalas e períodos de gráficos dependem de validação.

**Restrições da Home atual:** não inserir velocímetro, conta-giros, marcha D, modos esportivos, força G, widget permanente de pressão dos pneus (consulta contextual das rodas é permitida), câmera/radar, ADAS, climatização, segundo carro, botões de telefone/configurações/início duplicados, logotipo Porsche ou widgets extras. Espaço negativo é intencional. Isso não exclui funções futuras em outras telas. Renderizações anteriores que infringiram essas regras foram rejeitadas.

## Referência HD de outra conversa

- Origem: conversa "Gerar interface Cronos OS", 07/12/2026, imagem "Painel Automotivo Cronos OS em Violeta Orbital.png" (15:30:46 UTC).
- PNG original: 1672 × 941, 1.921.252 bytes, SHA-256 `92ec177f6eb822dc7cb4ebee83b9a948cf5d645e763916ad2361d70c2b4970d6`.
- Inspeção visual: reúne navegação em perspectiva, Cronos provisório e plataforma, indicador central abstrato, três widgets à direita, consumo/miniplayer/viagem abaixo, barra superior e exatamente cinco botões no dock. Não contém velocímetro nem pressão de pneus. Os tempos, artes e dados são ilustrativos. A imagem não resolve o significado do indicador central nem prova a fidelidade do Master 3D. Salvar como referência de design, não ativo funcional nem arte definitiva de álbum.
- Destino reservado: `references/home-orbital-violet.png`. O binário original foi recuperado da biblioteca, mas a transferência direta ao GitHub não foi realizada nesta revisão. Não considerar o arquivo presente até verificar o commit correspondente; manter este registro de procedência para conferência.

## Companheiro de bordo e Master 3D

O carro é o corpo, a serpente é a consciência, a plataforma é o repouso. Na inicialização, serpente forma a plataforma, deixa o símbolo gravado e o carro/instrumentos aparecem. A formação do disco pela serpente foi explicitamente retirada. A serpente fica reservada à inicialização; na mídia apenas o disco gira durante reprodução. Não é mascote permanente nem robô independente. Durante a manobra de ré, não há serpente animada. Aparência, símbolo, voz, personalidade e animações definitivas pendentes. Alertas não esperam animações. Transições longas apenas em contexto adequado e estacionado.

O Master 3D está em desenvolvimento separado pelo Codex. Ativos Blender/GLB preliminares já existentes devem ser preservados; não reiniciar modelagem. Carro provisório nas prévias. Materiais, pivôs, peças animáveis, fidelidade, iluminação, desempenho e compatibilidade Qt Quick 3D ainda a validar.

**Estado em 08/12/2026.** O mestre oficial é o v5 r38. O ensaio [OS-HMI-Q3D-01](ensaios/quick3d-mestre/README.md) verificou no Qt 6.4.2 a importação, a hierarquia e os pivôs, e encontrou a correção de cor necessária. A iluminação da cena central, o desempenho no alvo e o Qt 6.12 seguem a validar.

## Home — gêmeo digital, ambiente e interações (decisões de 08/12)

O proprietário aprovou um ambiente contextual baseado na geografia real ao redor do veículo (Orbital Environment): contornos discretos, quase transparentes, de edifícios, relevo e outros elementos cartográficos disponíveis; preenchimento mínimo, desvanecimento ao fundo e adaptação ao tema. Não simular obstáculos em tempo real nem apresentar geometria inventada como real. Carro, plataforma e arco continuam protagonistas.

A Home deve ser leve: carroceria básica e consulta rápida, não um painel de diagnóstico. Representar estados físicos confirmados de portas, vidros, porta-malas, capô, iluminação e esterçamento das rodas dianteiras inclusive durante a condução. Não inventar posições nem animar estados indisponíveis.

| Componente | Interação na Home |
|---|---|
| Portas | Estado aberto/fechado; toque duplo para travar/destravar (mapeamento consolidado, sujeito a validação de UX e capacidade física) |
| Vidros | Posição quando disponível; toque duplo para fechar, toque prolongado para abrir (decisão explícita) |
| Porta-malas | Estado aberto/fechado; toque duplo solicita abertura/destravamento, sem presumir elevação física motorizada |
| Rodas dianteiras | Esterçamento proporcional ao sinal validado, inclusive em movimento; sem indicador numérico permanente |
| Rodas (quatro) | Toque prolongado, estacionado, mostra painel contextual pequeno com pressão individual e estado quando houver leitura real; indisponível caso contrário. Temperatura é possibilidade futura, não requisito |
| Capô, faróis, lanternas, freios, setas e luz de ré | Representação passiva, sem comandos na Home |

Toque simples para consultar portas/vidros/mala e rotação manual estacionado são propostas de UX, não decisões explícitas. Durante a condução manter representação passiva, perspectiva estável e restringir interações que distraiam. Marcha à ré prioriza Parking Assist. Comandos reais dependem de capacidade física confirmada, intertravamentos, proteção antiesmagamento quando aplicável, autorização e confirmação de estado. HMI não escreve CAN diretamente. Nenhuma pressão individual deve ser inferida de alerta indireto; TPMS direto e disponibilidade de ângulo de direção/posição dos vidros ainda precisam ser verificados no veículo.

**Aba Veículo:** concentrar detalhamento e controles avançados de carroceria, iluminação, retrovisores, rodas, dinâmica, sistema elétrico, manutenção e diagnóstico. Capô interativo somente nessa aba: abertura virtual e aproximação para visualização do motor e sensores com dados confirmados. Não implica abertura física do capô. Compartimento do motor e recursos gráficos adicionais carregados sob demanda. Lista definitiva de sensores e modelo do motor pendentes.

**Escopo da etapa:** planejar funções e interações, prototipar separadamente em QML e Core Rust com adaptadores simulados. Preservar integralmente o Master v5 r38; não adicionar peças ou animações ao Master nesta etapa. Não presumir acesso físico aos módulos nem implementar comandos reais nesta revisão.

## Transições e estados da mídia

Inicialização cinematográfica com serpente formando a plataforma; aparência e animação final ainda a desenvolver. Mídia: disco girando apenas durante reprodução, estático durante pausa ou sem sessão. Sem formação do disco pela serpente. Troca de capa, tela e tema com transições curtas/suaves; sem bloquear interação. Parking Assist e alertas críticos imediatos, sem aguardar animações; ao sair da ré retornar à tela anterior. Efeitos cinematográficos longos restritos a contexto apropriado e estacionado.

## Iluminação personalizada — backlog futuro

O proprietário deseja sequências físicas decorativas, incluindo acendimento progressivo das partes dos faróis do centro para as extremidades e um modo de piscar as luzes. Conceito proposto: Light Studio / Show Mode em Veículo > Iluminação, com prévia virtual; possíveis efeitos Orbital, Pulse, Wave, Welcome, Farewell e Custom. Não constitui aprovação de todos os presets. Efeitos físicos decorativos somente estacionado em ambiente privado/controlado, sem uso em via pública, sem interferir na sinalização obrigatória, com proteções e retorno ao estado original. A capacidade de endereçar lâmpadas/segmentos independentemente pelo BCM não foi confirmada; acesso CAN não garante controle por segmento. Dependência futura de Cronos BCM + OS, não implementar agora.

## Parking Assist — design aprovado anteriormente

Carro em vista superior fixa durante a manobra, seis faixas curvas contínuas em leque atrás do veículo, quatro sensores físicos (lateral E/D e central E/D). Sem quatro cartões nem cenários/obstáculos inventados. Cor/intensidade localizada por leitura; seis níveis (1 distante, 6 próximo), mais ausência de detecção; mapeamento real não validado. Política de alertas adicionais laterais nos níveis 5–6 e centrais em 1–6 é proposta sujeita a teste, não altera a geometria nem suprime avisos originais. Sem câmera falsa: veículo não possui câmera de ré conforme proprietário. Abrir ao engatar ré sem esperar animação, retornar à tela anterior ao desengatar. Falha/timeout explicitamente diferente de ausência de obstáculo. Distâncias em cm somente com fonte validada; preservar avisos originais e independência. Linhas dinâmicas e câmera futura condicionadas a hardware, sinais e calibração. Não atuar na rede CAN durante prototipagem.

## Backlog visual

| Tela/domínio | Situação |
|---|---|
| Home | Layout, widgets personalizáveis, indicador central, ambiente, interações básicas, exploração, mídia e diretrizes de animação definidos; acabamento dos temas e validações técnicas pendentes |
| Parking Assist | Design aprovado; implementação e integração pendentes |
| Inicialização / assistente | Conceito aprovado; aparência e animações pendentes |
| Navegação completa | Próxima tela sugerida; planejar conteúdo antes de desenhar |
| Player completo / rádio e fontes | Pendente; estados e comportamento do disco da Home aprovados |
| Equalizador / palco sonoro | Pendente; Sound Studio Pro como proposta futura |
| Veículo / carroceria / iluminação / telemetria / consumo e viagens | Planejar por domínio; funções dependem de sinais e segurança |
| Diagnóstico / configurações / apps / conectividade / notificações | Pendente |
| Climatização | Avaliar compatibilidade |
| ADAS / Cronos Drive / Mobile | Futuro; não requisito da primeira entrega |

Próximo passo: quando o proprietário retomar, fechar acabamento dos temas sem rediscutir decisões aprovadas e seguir para planejamento da próxima tela. Nenhum código, ativo 3D ou integração física alterado nesta revisão.
