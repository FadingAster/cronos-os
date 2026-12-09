# Kronos Project

## Atualização de direção — 07/12/2026

O Cronos OS adota interface própria Qt Quick/QML/Quick 3D, Core Rust separado via D-Bus, AGL/Yocto e MapLibre. A Uconnect original será retirada e guardada, sem reaproveitamento obrigatório. Preservar suas funções essenciais conforme validação. A prioridade de 07/12, planejar as interfaces antes da implementação, foi substituída em 09/12/2026 pelo desenvolvimento funcional por fatias verticais, a começar pelas portas do veículo virtual. Consulte [design e decisões visuais](projects/os/hmi/DESIGN.md), [roadmap vigente](docs/ROADMAP.md) e [arquitetura](docs/ARCHITECTURE.md). O restante do README preserva o estado de pesquisa histórico de 03/12/2026.

## 1. Objetivo e princípios

Desenvolver uma plataforma própria de engenharia reversa, diagnóstico, personalização e gerenciamento automotivo, tendo como veículo inicial um Fiat Cronos 1.3 Firefly 2024 manual.

O projeto investiga a arquitetura eletrônica do veículo, ferramentas de comunicação e programação, funcionalidades de conforto e uma plataforma de infotainment que preserve, tanto quanto tecnicamente possível, a aparência e as funcionalidades originais da Uconnect. A substituição da capacidade de processamento da multimídia por hardware embarcado independente é a abordagem preferencial de pesquisa; não é uma solução já validada.

Princípios: modularidade, documentação viva, reaproveitamento de software e hardware existentes quando vantajoso, preferência por soluções abertas sem excluir ferramentas proprietárias necessárias, segurança, reversibilidade e desenvolvimento orientado por evidências.

Os três projetos principais (ECU, BCM e OS) têm backlogs independentes. Cronos CAN é infraestrutura compartilhada; retrofit é uma modalidade de implementação transversal. Não existe uma sequência global obrigatória entre os projetos. Dependências devem decorrer de necessidades técnicas reais.

## Índice

- [Inventário do veículo](docs/VEHICLE.md)
- [Arquitetura e limites de escopo](docs/ARCHITECTURE.md)
- [Marcos e estado da pesquisa](docs/ROADMAP.md)
- [ECU](projects/ecu/README.md) e [BCM](projects/bcm/README.md)
- [Cronos OS](projects/os/README.md), com hardware, HMI, Core e Mobile
- [CAN compartilhado](shared/can/README.md)
- [Segurança e privacidade](docs/SAFETY.md), [ferramentas](docs/EQUIPMENT.md) e [fontes](docs/SOURCES.md)
- [Histórico das decisões e da organização](docs/DECISIONS.md)

## Estado atual — 03/12/2026

O Kronos Project tem três frentes independentes (ECU, BCM e OS), com CAN compartilhado. Esta pasta reúne o projeto e seu material de pesquisa.

A triagem inicial de OS identificou um ZIP candidato com um pacote interno que declara a versão `00.62.00.23.00` e o formato `VUPFMT02`. A página oficial da Fiat Argentina aponta para uma transferência com o mesmo nome do arquivo local. A equivalência byte a byte com a cópia hospedada e a aplicabilidade ao veículo seguem pendentes. O [relatório de triagem](projects/os/hardware/research/FIRMWARE_TRIAGE.md) registra o inventário, o SHA-256, os testes de ferramentas e as limitações.

| Frente | Próxima tarefa verificável |
|---|---|
| OS / Hardware | Definir a [arquitetura do ecossistema](projects/os/README.md) e o contrato de leitura. Selecionar as interfaces físicas conforme a integração. |
| HMI / Core | Especificar como as fontes entregam dados e como HMI e Mobile os consultam. |
| CAN | Reunir documentação da topologia e identificar pontos de observação da rede. |
| ECU | Identificar a central por etiqueta ou documentação da unidade. |
| BCM | Listar módulos e funções observáveis e vincular cada item à sua fonte. |
| Mobile | Selecionar o primeiro caso de consulta local e os campos necessários. |
