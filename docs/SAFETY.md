# Segurança e privacidade

## 8. Segurança, confiabilidade e privacidade

- Preservar comandos físicos, imobilizador, proteções de partida, motor, emissões e iluminação; não interferir em ABS, ESC, airbags, Hill Holder e controle de tração.
- Manter funções essenciais independentes da HMI. Falha ou reinício da multimídia não deve afetar a condução nem transmitir comandos indevidos.
- Iniciar comunicação CAN em modo passivo/listen-only real, quando disponível e verificado. Não confundir leitura diagnóstica ativa com escuta passiva; não enviar comandos durante o primeiro inventário.
- Trabalhar com firmware original intacto e hashes; manter cópias e resultados de extração separados. Validar recuperação em bancada antes de qualquer escrita.
- Sem firmware experimental, comandos de atuação ou calibrações no veículo de uso diário sem avaliação, testes e autorização explícita. Não contornar controles de acesso ou intertravamentos de segurança.
- Planejar alimentação automotiva protegida, desligamento seguro, watchdog, recuperação, atualização reversível e proteção contra descarga da bateria.
- Proteger credenciais, localização, histórico de viagens e dados pessoais. Não expor serviços CAN/diagnóstico diretamente à internet; estabelecer permissões e autenticação.
- Avaliar conformidade legal, emissões, homologação, segurança elétrica e impacto sobre garantia/seguro antes de instalar modificações. Obter validação especializada quando necessário.
