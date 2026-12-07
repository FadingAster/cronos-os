# Ferramentas e equipamentos

## 7. Ferramentas e equipamentos

Ferramentas de pesquisa candidatas ou previamente mencionadas: Ghidra, REA, Codex, Python, ImHex, Binwalk, 7-Zip, WSL/Linux, SavvyCAN, KiCad e Git. Verificar instalação, versão, arquitetura, caminho e teste de funcionamento; não marcar como disponíveis sem inspeção. Histórico de problemas com Java/JDK e REA/Ghidra é uma pista de pesquisa, não explicação comprovada para a falha do pacote Uconnect.

Equipamentos para avaliação posterior: USB-CAN com isolamento galvânico e suporte adequado à rede, OBD2 Breakout Box, multímetro, analisador lógico, osciloscópio, fonte de bancada com proteção e limitação de corrente, multimídia usada de estudo, ECU reserva, Raspberry Pi/Compute Module. Não comprar antes de identificar a necessidade e compatibilidade. Não energizar módulos sem identificar alimentação, terra e interfaces.

O ZIP do Ghidra permanece em Downloads como ferramenta geral. O estado das verificações está no [relatório de triagem](../projects/os/hardware/research/FIRMWARE_TRIAGE.md).

### Interfaces candidatas para diagnóstico e captura CAN

**EQ-CAN-01 · 05/12/2026 · Cronos 1.3 manual 2024.** Método documental: cruzar a lista de veículos do AlfaOBD com a documentação do leitor, o aviso do fabricante sobre a revisão do OBDLink EX, a documentação da Delphi e as especificações e o manual PEAK. Evidência **CONFIRMADO** para o conteúdo dos fabricantes e do fornecedor de software, **DESCONHECIDO** para o funcionamento na unidade e no notebook do projeto. Trabalho **EM PESQUISA**, candidatos **SUGERIDO**. A próxima verificação deve confirmar a cobertura dos módulos ou o segmento a escutar e o cabo correspondente, conforme o objetivo. A pesquisa foi documental.

| Interface | Aplicação no projeto | Dependências e limites |
|---|---|---|
| OBDLink EX USB + AlfaOBD + adaptador cinza | Diagnóstico no Windows. O AlfaOBD lista Argo/Cronos e indica o adaptador cinza para a segunda rede CAN de alta velocidade. O fabricante do leitor publica os comandos AT/ST para desenvolvimento próprio. | Confirmar a cobertura de ABS, BCM, quadro e PAM na unidade. A OBDLink publicou um aviso sobre falhas de comunicação em algumas unidades da revisão 2.7.1 fabricadas após junho de 2026. A página oficial descreve correção em validação limitada. [Compatibilidade AlfaOBD](https://www.alfaobd.com/supported_cars.html) · [Manual para desenvolvedores](https://www.obdlink.com/developers/) · [Aviso da OBDLink](https://www.obdlink.com/support/ex/obdlink-ex-can-error-7-2-1/) |
| PEAK PCAN-USB FD | Captura de mensagens CAN para desenvolver um adaptador do Core. O fabricante documenta isolamento, modo de escuta passiva e suporte Windows/Linux. | A ligação CAN usa conector D-Sub. Precisa do cabo adequado ao segmento de interesse. A interface registra mensagens. Identificar os campos do Cronos é trabalho de integração próprio. [Produto PEAK](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-fd/?L=1) · [Manual do modo passivo](https://www.peak-system.com/produktcd/Pdf/English/PCAN-USB-FD_UserMan_eng.pdf#page=29) |
| Delphi DS150E | Interface USB/Bluetooth para diagnóstico no ecossistema Delphi DS. É uma identificação possível para o nome ouvido como “DSD”. | A cobertura dos módulos do Cronos 2024 e a integração com o programa próprio seguem pendentes. [Hardware de diagnóstico Delphi DS](https://www.delphiautoparts.com/en-gb/diagnostics-test-equipment/obd-diagnostics/ds-diagnostic-hardware) |
