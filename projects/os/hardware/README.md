# Cronos Hardware

#### 3.4.1. Cronos Hardware

Investigar física e logicamente a Uconnect antes de decidir a estratégia de integração. Inventariar:

- LCD, touchscreen, interface/controladora de vídeo e backlight.
- Amplificador, receptor FM, microfone, antenas, USB e interfaces de áudio.
- Circuitos de alimentação, transceiver CAN, conectores e chicotes.
- Carcaça, moldura, dissipadores, dimensões e espaço disponível.

Analisar o pacote de atualização e, quando disponível, o firmware original para investigar arquitetura, drivers, inicialização do LCD, touch, brilho, áudio, energia, CAN, comandos do volante, configurações, câmera e sensores de estacionamento. Não presumir que um pacote de atualização contém o dump completo ou todos os drivers. Não confundir firmware de referência com código licenciado para redistribuição.

Arquiteturas candidatas:

1. Substituição da placa de processamento por hardware próprio, reaproveitando componentes originais compatíveis.
2. Solução híbrida, conservando circuitos originais quando houver interfaces documentadas ou verificadas.
3. Reaproveitamento da plataforma original, caso sua capacidade e interfaces permitam; alternativa de pesquisa, não obrigação.

Raspberry Pi 4, 5 ou Compute Module são candidatos, não compras aprovadas. Avaliar também outras placas se necessário. Verificar interfaces de tela e touch, áudio, alimentação automotiva, transientes, desligamento, consumo em repouso, temperatura, vibração, tempo de boot, integração mecânica e recuperação. Preferir testes em bancada e alterações reversíveis. AI Box não é a abordagem preferencial registrada no documento original.

[Relatório de triagem da Uconnect](research/FIRMWARE_TRIAGE.md)

### Comportamento com a ignição desligada

**OS-PWR-01 · 05/12/2026 · Ignição e multimídia.** O manual Fiat do Cronos 2023/2024 (impresso 60351682, p. B-9) informa que, nas versões com chave mecânica em STOP, alguns dispositivos ainda podem funcionar, como o rádio e o travamento elétrico. Evidência **CONFIRMADO** para o que o manual descreve e **DESCONHECIDO** para a unidade do projeto. Trabalho **EM PESQUISA** e investigação na unidade **SUGERIDO** quando a integração depender dela. Método de consulta documental: localizar “Comutador de ignição” e ler “Versões com chave mecânica”. A seção consultada não estabelece temporização, consumo nem estado interno da Uconnect. [Cópia do manual Fiat](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024)

**OS-PWR-02 · 05/12/2026 · Cronos Core.** O primeiro campo de `/proc/uptime`, usado pelo protótipo, mede o tempo desde a inicialização do Linux, incluindo suspensão. Evidência **CONFIRMADO** para a semântica documentada no Linux. Trabalho **VALIDADO** para a consulta documental, com aplicação como leitura de diagnóstico **SUGERIDO**. Método: conferir `proc_uptime(5)` e a leitura do primeiro campo em `../core/src/main.rs`. Esse contador não permite inferir a posição da chave, o tempo de funcionamento do motor ou o estado interno da Uconnect. [Manual Linux `proc_uptime(5)`](https://www.kernel.org/pub/linux/docs/man-pages/book/man-pages-6.17.pdf#page=3241)

**OS-PWR-03 · 05/12/2026 · Alimentação e módulos.** O manual Fiat do Cronos 2023/2024 (impresso 60351682) descreve consumo da bateria em espera (p. A-3) e lista circuitos de alimentação do BCM, do rádio e do quadro de instrumentos, com a alimentação deste último descrita como pós-chave (pp. F-17 e F-19). Método documental: consultar “Acessórios comprados pelo cliente” e as tabelas de fusíveis do compartimento do motor e do painel. Evidência **CONFIRMADO** para essas descrições no manual, trabalho **VALIDADO** para a consulta e decisão de escopo **NÃO AVALIADO** para a implementação elétrica do Cronos OS. A distribuição exata e o consumo da unidade do projeto dependem de identificação e verificação próprias. [Cópia do manual Fiat](https://pt.scribd.com/document/736396732/Handbook-Cronos-2023-2024)

Se a integração de energia vier a depender do comportamento da Uconnect original, uma observação possível é registrar o que muda na tela e no áudio ao colocar a chave em STOP, abrir a porta do motorista e trancar o carro pelos controles originais. Isso registra o comportamento visível e audível. Para determinar consumo ou distinguir suspensão de desligamento, será necessária evidência adicional. A etapa atual é de consulta documental.
