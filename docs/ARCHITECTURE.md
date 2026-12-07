# Arquitetura e escopo

## 3. Organização do ecossistema

```text
Cronos Project
├── Cronos ECU                 Motor, firmware e calibração
├── Cronos BCM                 Carroceria, conforto e configuração
├── Cronos OS                  Infotainment e conectividade
│   ├── Cronos Hardware        Pesquisa e integração física da Uconnect
│   ├── Cronos HMI             Interface Flutter
│   ├── Cronos Core            Serviços próprios em Rust
│   └── Cronos Mobile          Aplicativo móvel
└── Cronos CAN                 Infraestrutura compartilhada
```

Cronos Hardware e Cronos Mobile são frentes de trabalho do OS, e não etapas obrigatórias para ECU ou BCM. Retrofits são atribuídos ao projeto responsável, com dependências cruzadas registradas. Cronos HMI e Cronos Core são nomes organizacionais propostos nesta revisão. O nome Cronos Studio é reservado para eventual ferramenta de pesquisa/diagnóstico no computador; seu escopo ainda não está definido.

## 4. Retrofits e limites de escopo

O inventário de possibilidades do documento original será preservado; presença na tabela não implica aprovação de compra ou implementação.

| Projeto responsável | Possibilidades |
|---|---|
| OS | Câmera de ré, sensores dianteiros (com BCM quando necessário), visão 360°, painel digital (projeto de alta complexidade) |
| BCM | Retrovisores elétricos, Tilt Down, rebatimento, eletrocrômico, neblina, sensor de chuva, Keyless Entry, partida por botão, ventilação traseira, climatização digital (com OS) |
| ECU + BCM | Piloto automático compatível, modos de condução e respectivas interfaces |

Veículos de referência, sem garantia de equivalência: Cronos Drive Plus, Cronos Precision, Fiat Argo, Fiat Pulse 1.3 manual, Fiat Fastback Impetus e Fastback Abarth. Confirmar existência das versões, ano-modelo, códigos de peças, chicotes, arquitetura e homologação antes de qualquer compra.

Itens originalmente registrados como não prioritários: iluminação ambiente RGB, carregador por indução, bancos elétricos e alerta de ponto cego. Manter como não prioritários até confirmação do proprietário. Sistemas artesanais de frenagem automática ficam fora do escopo de implementação. Partida remota não deve ser classificada como descartada sem reconfirmação (ver BCM).

Visão 360°, ventilação traseira, painel digital, retrovisor eletrocrômico, climatização digital, alertas de manutenção e monitoramento remoto de bateria são ideias preservadas, não requisitos de entrega confirmados. O agente não deve promover sugestões a requisitos por conta própria.
