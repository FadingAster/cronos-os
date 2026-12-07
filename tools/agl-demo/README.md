# Automotive Grade Linux em máquina virtual

Abra `Iniciar-AGL.cmd` no Explorador de Arquivos para iniciar a demo IVI Flutter no Windows com Ubuntu 24.04 e WSL 2. A interface abre no navegador em `http://127.0.0.1:6080/vnc.html?autoconnect=true&resize=scale`. Pressione Ctrl+C no terminal do atalho para encerrar a VM. A VM usa um snapshot temporário e roda sem rede. Alterações feitas na sessão são descartadas ao encerrar.

O visualizador noVNC ajusta a tela em retrato ao espaço disponível. O áudio do convidado não é transportado pelo visualizador VNC.

## AGL-DEMO-001 · 03/12/2026 · Cronos OS / HMI

- **Evidência:** CONFIRMADO para a publicação e o conteúdo do manifesto da imagem especificada abaixo.
- **Estado de trabalho:** VALIDADO para inicialização até a tela de boas-vindas.
- **Decisão de escopo:** APROVADO para avaliação local.

A imagem `agl-ivi-demo-flutter-qemux86-64-20261028160221.ext4.xz` é a demo de infotainment Flutter do AGL Vimba 22.0.1 para x86-64. O manifesto lista `flutter-ics-homescreen`, Flutter Engine 3.38.3, AGL Compositor, KUKSA Databroker 0.7.1 e serviços de áudio, rádio e climatização. A variante Flutter foi escolhida pela direção da HMI do Cronos OS e por reunir a interface de demonstração com serviços na mesma VM. As variantes de feira contam com componentes adicionais de bancada. [Catálogo dos arquivos da versão](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/qemux86-64/deploy/images/qemux86-64/) · [Perfis oficiais de demonstração](https://docs.automotivelinux.org/en/vimba/01_Getting_Started/02_Building_AGL_Image/07_Available_Demo_Images/)

| Arquivo | SHA-256 observado localmente |
|---|---|
| `agl-ivi-demo-flutter-qemux86-64-20261028160221.ext4.xz` | `22173e78f200e66b7eeeca97ec36d6585f78c804f0b47b0ee119bfe5c48cb168` |
| `bzImage` | `1826777cb5c1f44bada769931ffeff266eb243e107829a993a4a8d46c9402753` |
| `agl-ivi-demo-flutter-qemux86-64.qemuboot.conf` | `0b443adda97231743528b498432ea6dd77981d8e8ccfe862fa2ed1dc567aa19e` |
| `agl-ivi-demo-flutter-qemux86-64.manifest` | `646c6c3b8bf0b6a57bb9c7a16e72ad5d39b82b61163d7a7d9d7551c6b12d3271` |

Os arquivos vieram do servidor oficial por HTTPS usando `curl.exe`. Os hashes identificam as cópias locais e foram calculados com `Get-FileHash`. A imagem tem múltiplas licenças por pacote, documentadas no inventário SPDX da versão. O QEMU 8.2.2 (`1:8.2.2+ds-0ubuntu1.18`, GPL v2 com termos por arquivo) e o suporte gráfico vieram dos repositórios do Ubuntu via `apt-get install -y --no-install-recommends qemu-system-x86 qemu-system-gui`. O pacote registra os termos em `/usr/share/doc/qemu-system-x86/copyright`. [Inventário SPDX publicado pelo AGL](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/qemux86-64/deploy/images/qemux86-64/agl-ivi-demo-flutter-qemux86-64.spdx.json)

A sequência reproduzível começa com `xz -dk agl-ivi-demo-flutter-qemux86-64-20261028160221.ext4.xz` no Ubuntu. A imagem descompactada antes do ajuste de vídeo tinha 6.197.527.552 bytes e SHA-256 `fe60f505b6a51ecedea93a025fba346ea27c9cff7cab8f10a02e6f2d7ffb3756`.

O primeiro boot via `Iniciar-AGL.cmd` montou o disco VirtIO, iniciou o compositor e o Flutter e exibiu o aviso de boas-vindas. O monitor QEMU confirmou KVM ativo. A primeira tela apareceu de lado, coerente com `transform=rotate-90` na saída virtual da configuração oficial. Na cópia descompactada, foi substituído `/etc/xdg/weston/weston.ini.flutter` pelo arquivo `weston-portrait.ini` por meio dos comandos `rm` e `write` do `debugfs -w`, com a VM desligada. `weston-original.txt` guarda o conteúdo anterior. O arquivo `.ext4.xz` preserva a imagem original.

O segundo boot com o atalho confirmou a tela em retrato de 1080 × 1920 com o botão **Continue**, registrada com `screendump tela-agl.png -f png` no monitor do QEMU. `Iniciar-AGL.cmd` usa o kernel e a imagem locais e grava o console serial em `boot.log`. O teste é de emulação x86-64 com WSLg, sem interface CAN, periféricos veiculares ou conexão com o Cronos. A próxima avaliação é abrir os aplicativos da tela inicial e exercitar os controles locais de mídia e climatização com dados de demonstração.

O lançamento interativo foi repetido em um processo do Windows independente do terminal de diagnóstico, com o monitor QEMU desativado no atalho. O Windows registrou a janela do QEMU na sessão interativa, e ela foi ativada pelo título.

O perfil de CPU do atalho desabilita `svm`, recurso de virtualização AMD que o host WSL não expôs. A inicialização isolada do QEMU com `-S` e sem disco confirmou que o aviso de CPUID desapareceu. A sessão gráfica já aberta foi preservada para teste.

Na sessão de diagnóstico seguinte, a janela WSLg aparecia ativa, mas seu conteúdo não estava visível no Windows. O atalho passou a usar QEMU VNC em `127.0.0.1:5909` e noVNC via websockify em `127.0.0.1:6080`, ambos no Ubuntu local. Os pacotes vieram de `apt-get install -y --no-install-recommends novnc`. `dpkg-query` identificou noVNC `1:1.3.0-2` e websockify `0.10.0+dfsg1-5build2`. O cliente Windows recebeu HTTP 200 e a saudação `RFB 003.008` pelo WebSocket.

O Brave exibiu o título da sessão QEMU no noVNC, e o log serial confirmou a inicialização do AGL no novo modo. Os termos dos pacotes constam em `/usr/share/doc/novnc/copyright` (principalmente MPL-2.0) e `/usr/share/doc/websockify/copyright` (principalmente LGPL-3).

## AGL-DEMO-002 · 05/12/2026 · Áudio e Bluetooth na VM

Ensaio autorizado na demo AGL Vimba 22.0.1 `qemux86-64`, com QEMU 8.2.2 no Ubuntu 24.04 via WSL 2. O script usa a imagem existente em snapshot, console serial, áudio HDA emulado e captura WAV. A reprodução usa um tom de 440 Hz gerado no convidado e a saída ALSA selecionada pelo PipeWire. A captura temporária é medida pelo script. [Script do ensaio](testar-multimidia.py) · [Backend WAV do QEMU](https://www.qemu.org/docs/master/system/invocation.html)

No Ubuntu, a partir desta pasta, executar `python3 testar-multimidia.py`. A versão do script usada no ensaio teve SHA-256 `023d90773567e203c6f52dcb3f2099caa152ce45bc2fbf1cea2840de53fb75d7`. A execução final terminou com código 0. Uma tentativa inicial expirou na entrada do console serial. O envio de `CR` concluiu o login. Uma segunda execução confirmou o áudio e a última repetiu as medições com saída resumida.

| Componente | Evidência | Estado de trabalho | Decisão de escopo | Resultado e próxima ação |
|---|---|---|---|---|
| Áudio emulado | CONFIRMADO para esta VM | VALIDADO | APROVADO para avaliação local | PipeWire e `wireplumber@audio.service` ativos. ALSA listou `HDA Intel` e o PipeWire selecionou a saída analógica estéreo. `pw-play` terminou com código 0 nos volumes `0.25` e `0.75`. O pico RMS por trecho, calculado em blocos de 100 ms de PCM de 16 bits, passou de `3603.6` para `6021.7`. A evidência se refere à saída capturada pelo QEMU. A interface do aplicativo de mídia, os alto-falantes físicos e o microfone pedem testes próprios. |
| Bluetooth | CONFIRMADO para a enumeração nesta VM | BLOQUEADO para pareamento | APROVADO para avaliação local | `bluetooth.service` e `wireplumber@bluetooth.service` ativos. `bluetoothctl list` e a enumeração em `/sys/class/bluetooth` indicaram zero controladores. Para testar pareamento e reprodução, retomar em uma VM com um controlador Bluetooth disponível ou em bancada com o hardware escolhido. |

## AGL-DEMO-003 · 05/12/2026 · Repasse do Bluetooth interno

**Evidência CONFIRMADA para o inventário. Estado de trabalho BLOQUEADO para repasse. Escopo APROVADO para investigação local.**

- `pnputil /enum-devices /connected /bus USB /class Bluetooth` encontrou `Intel(R) Wireless Bluetooth(R)` ativo no Windows, com identificador USB `8087:0029`. `Get-Command`, a consulta do serviço e os caminhos padrão de instalação consultados não encontraram `usbipd-win`.
- No Ubuntu 24.04 x86-64, `/proc/config.gz` do kernel WSL `6.18.33.2-microsoft-standard-WSL2` declara `CONFIG_USBIP_CORE=m` e `CONFIG_USBIP_VHCI_HCD=m`. `find` confirmou `vhci-hcd.ko` na árvore de módulos desse kernel. QEMU 8.2.2 reconheceu `-device usb-host,help`. O repasse em execução segue por testar.
- O manifesto de Vimba 22.0.1 inclui `btusb` e `btintel`. `debugfs -R 'ls -p /usr/lib/firmware/intel'` listou os arquivos `ibt-hw-37.8*.bseq` e o subdiretório `iwlwifi` na cópia local da imagem. O firmware efetivamente solicitado por este controlador precisa ser identificado pelo log do AGL quando o dispositivo for exposto. [Manifesto e hashes da demo](README.md#agl-demo-001--03122026--cronos-os--hmi)

O plano de repasse foi executar `usbipd-win` no Windows e encaminhar somente o adaptador Intel ao QEMU. O Bluetooth interno fica indisponível no Windows enquanto estiver anexado ao WSL. A execução autorizada está registrada no ensaio seguinte. [Instalação e repasse USB no WSL](https://learn.microsoft.com/en-us/windows/wsl/connect-usb)

## AGL-DEMO-004 · 05/12/2026 · Ativação do Bluetooth interno na VM

**Evidência CONFIRMADA para o controlador `8087:0029` nesta VM. Estado de trabalho VALIDADO para repasse e ativação. Escopo APROVADO para avaliação local.**

- Instalação autorizada de `usbipd-win` 5.3.0 x64, de licença GPL-3.0. O MSI apresentou assinatura Authenticode válida e o SHA-256 publicado `1c984914aec944de19b64eff232421439629699f8138e3ddc29301175bc6d938`. O serviço `usbipd` ficou em execução. [Versão e hash do instalador](https://github.com/dorssel/usbipd-win/releases/expanded_assets/v5.3.0) · [Licença do projeto](https://github.com/dorssel/usbipd-win)
- Com `usbipd list`, confirmar o barramento pelo VID/PID `8087:0029`. Neste teste era `1-14`. Usar `usbipd bind --busid 1-14` e `usbipd attach --wsl --busid 1-14` para o dispositivo confirmado, depois executar `python3 testar-multimidia.py --intel-bluetooth` na pasta da demo no Ubuntu. O teste usou QEMU 8.2.2, VM sem rede e AGL Vimba 22.0.1 x86-64 em snapshot. O script usado no ensaio final tem SHA-256 `da68f44585b6a6d9784ec3b1e72fa6498aba3dc78cf847637cd7aefe1b894696`. [Script do ensaio](testar-multimidia.py) · [Repasse USB no QEMU](https://www.qemu.org/docs/master/system/devices/usb.html)
- `bluetoothctl list` e sysfs passaram de zero para um controlador quando o USB foi encaminhado. A primeira tentativa de ligar retornou `org.bluez.Error.Failed`. `rfkill` mostrou bloqueio por software `1` e bloqueio físico `0` dentro do AGL. A liberação por software seguida de ativação imediata retornou `org.bluez.Error.Busy`. Ao liberar e aguardar a inicialização, o BlueZ reportou `Powered: yes` e `Pairable: yes`. O script terminou com código 0, incluindo a repetição do teste de áudio virtual.
- `usbipd detach` e `usbipd unbind` retornaram 0. `usbipd list` reportou `Not shared` e `pnputil` confirmou o adaptador iniciado no Windows. O próximo teste requer uma sessão interativa da VM e o celular para confirmar o pareamento e a reprodução Bluetooth. A ativação do controlador é a evidência disponível para esta etapa.

## AGL-DEMO-005 · 05/12/2026 · Janela de pareamento do celular

**Evidência CONFIRMADA para o modo visível no BlueZ. Estado de trabalho BLOQUEADO para pareamento. Escopo APROVADO para avaliação local.**

No mesmo ambiente do AGL-DEMO-004, `python3 testar-multimidia.py --parear-celular` registrou um agente `DisplayYesNo` e entrou em modo visível por 90 segundos com o nome `Cronos AGL`. O SHA-256 do script era `b65b44e123d10eca3c64568b8796f2c1af1795c89fb655393befb28cc15f044f`. O console do BlueZ não apresentou uma solicitação de confirmação de código no prazo. O script terminou com código 1 por tempo esgotado. A visibilidade foi verificada pelo estado do BlueZ. A detecção pelo celular e a reprodução Bluetooth seguem por verificar. [Script do ensaio](testar-multimidia.py) · [Documentação do bluetoothctl](https://manpages.debian.org/trixie/bluez/bluetoothctl.1.en.html)

O encerramento devolveu o adaptador ao Windows. `usbipd detach` e `usbipd unbind` retornaram 0 e `usbipd list` reportou `Not shared`. Repetir com o celular na tela de Bluetooth e comparar os códigos quando a solicitação aparecer.

## AGL-DEMO-006 · 05/12/2026 · Tentativas do celular e falha de autenticação

**Evidência CONFIRMADA para a falha de autenticação no AGL. Estado de trabalho EM PESQUISA. Escopo APROVADO para avaliação local.**

O proprietário identificou **Rafael** como o nome Bluetooth do notebook no Windows. Relatou que o celular encontrou **Cronos AGL**, mostrou “PIN ou senha incorreto” em uma tentativa e apresentou um código de confirmação em outra. No mesmo ambiente do AGL-DEMO-004, `python3 testar-multimidia.py --parear-celular` abriu a janela de 90 segundos. O `btmon` do convidado registrou dois eventos `Connect Request` com `Authentication Failure (0x05)` e desconexão. O console do agente não apresentou o código à automação, que terminou com código 1 por tempo esgotado. O compartilhamento USB foi encerrado com `detach` e `unbind` de código 0.

A causa exata segue em pesquisa. Um vínculo salvo para o adaptador no Windows é uma hipótese, porque trocar o nome divulgado pelo BlueZ preserva o endereço Bluetooth do adaptador. A próxima tentativa deve confirmar o estado da lista de dispositivos pareados no celular e registrar eventos de confirmação e de chave no AGL. [Propriedades de endereço e nome do adaptador no BlueZ](https://manpages.debian.org/trixie/bluez/org.bluez.Adapter.5.en.html)

## AGL-DEMO-007 · 05/12/2026 · Confirmação numérica e tentativa iniciada pelo AGL

**Evidência CONFIRMADA para a tentativa de autenticação nesta VM. Estado de trabalho EM PESQUISA. Escopo APROVADO para avaliação local.**

O proprietário informou que as entradas **Rafael** apareciam apenas na busca, fora da lista de dispositivos já pareados. Os dois lados anunciaram `DisplayYesNo`. O `btmon` registrou `User Confirmation Request` e `Simple Pairing Complete` com `Authentication Failure (0x05)`. Habilitar o eco e definir as dimensões do terminal serial permitiu ao script ler um código novo do BlueZ. Na janela curta com `--confirmar-automaticamente`, opcional e autorizada pelo proprietário para aquele teste, o script enviou `yes` ao receber o primeiro código. Aguardou a transição do BlueZ para pareado, que não apareceu. O proprietário relatou que a confirmação do celular fechou antes de tocar no botão.

Em `python3 testar-multimidia.py --confirmar-automaticamente --celular 'motorola edge 70 fusion'`, o AGL localizou pelo nome o aparelho indicado e iniciou a tentativa. O script usado nesse teste tem SHA-256 `b7f655504ab67d0cb123919083f884320cbee341d840d4b577bcdefe8ee09ffe`. O `btmon` registrou `Connect Complete`, `Link Key Request Negative Reply` e `IO Capability Request Reply` no controlador Intel do mesmo ambiente do AGL-DEMO-004. O agente não apresentou um código no prazo e o proprietário relatou que o celular não mostrou o pedido. O USB foi devolvido ao Windows e o compartilhamento foi encerrado em ambas as execuções. [Script do ensaio](testar-multimidia.py) · [Confirmação numérica no código do BlueZ 5.86](https://raw.githubusercontent.com/bluez/bluez/5.86/client/agent.c)

## AGL-DEMO-008 · 05/12/2026 · Pareamento confirmado na VM

**Evidência CONFIRMADA para um pareamento entre o Motorola do proprietário e esta VM. Estado de trabalho VALIDADO para essa sessão e EM PESQUISA para reprodução Bluetooth. Escopo APROVADO para avaliação local.**

O proprietário desligou e religou o Bluetooth do celular, abriu **Parear novo dispositivo** e selecionou **Cronos AGL**. A VM usou `python3 testar-multimidia.py --confirmar-automaticamente`, revisão de SHA-256 `b7f655504ab67d0cb123919083f884320cbee341d840d4b577bcdefe8ee09ffe`, no ambiente AGL-DEMO-004. O BlueZ reportou o estado de pareamento e o proprietário informou que conectou. Os 25 segundos de captura seguintes ficaram sem trechos de áudio acima do limiar de medição. O proprietário informou que a conversa foi interrompida pelo limite de uso. O snapshot foi encerrado e suas chaves temporárias foram descartadas. `usbipd list` confirmou o controlador de volta ao Windows, em `Not shared`. Falta verificar música A2DP com o pareamento ativo na mesma sessão.

## AGL-DEMO-009 · 05/12/2026 · Repetição e agente D-Bus

**Evidência CONFIRMADA para os eventos observados nesta VM. Estado de trabalho EM PESQUISA. Escopo APROVADO para avaliação local.**

Em nova execução do modo automático, o proprietário voltou a observar o aviso de PIN incorreto. O `btmon` mostrou `User Confirmation Request` e `Authentication Failure (0x05)` sem confirmação positiva observada no controlador. Para avaliar o caminho pelo console, foi criado um agente opcional `DisplayYesNo` que usa o D-Bus e restringe a confirmação ao aparelho encontrado pelo nome informado pelo proprietário. O comando `python3 testar-multimidia.py --agente-dbus --celular 'motorola edge 70 fusion'` localizou o telefone, iniciou o agente e tornou o AGL visível. O celular relatou que não foi possível se comunicar e o `btmon` não registrou `Connect Request` nessa janela. A execução não chegou à fase que permitiria avaliar a resposta do agente. [Agente do teste](agente-pareamento.py) · [API do agente no BlueZ](https://bluez.readthedocs.io/en/latest/agent-api/)

Uma janela com o nome `Cronos Audio` tornou o AGL visível de novo. O script leu um código e enviou a confirmação ao console. O proprietário relatou o mesmo aviso de PIN incorreto. O script não observou o estado de pareado e expirou também ao tentar coletar o diagnóstico pelo console. Nas duas execuções, o Windows recuperou o adaptador e `usbipd list` registrou `Not shared`. A causa da falha permanece desconhecida.

## AGL-DEMO-010 · 05/12/2026 · Referência no Windows e controle no WSL

- **Windows · Evidência CONFIRMADA como relato do proprietário.** O proprietário informou que o mesmo Motorola já conectou com sucesso ao notebook pelo Bluetooth do Windows, anunciado como **Rafael**. Data e logs do pareamento anterior não foram fornecidos. O relato serve como referência de funcionamento daquele conjunto.
- **WSL · Evidência CONFIRMADA para o inventário, estado de trabalho BLOQUEADO para o pareamento direto, escopo SUGERIDO.** `uname -r` identificou o kernel `6.18.33.2-microsoft-standard-WSL2`. `zcat /proc/config.gz` confirmou `CONFIG_BT=m`, `CONFIG_BT_BREDR=y`, `CONFIG_BT_INTEL=m` e `CONFIG_BT_HCIBTUSB=m`. `find` confirmou `btusb.ko`. `dpkg-query -W bluez` não encontrou pacote e a checagem dos executáveis confirmou a ausência de `bluetoothctl` e `bluetoothd` nos caminhos consultados.
- **Próximo controle.** Parear no BlueZ do WSL com o mesmo adaptador repassado via USB/IP. Esse teste retira o QEMU e a configuração do AGL do caminho. A simulação `apt-get -s --no-install-recommends install bluez` indicou somente `bluez` `5.72-0ubuntu5.8`, sem atualizar outros pacotes, com os índices locais do Ubuntu 24.04. A instalação depende de autorização. A inspeção atual não transferiu o adaptador nem executou pareamento. O firmware do controlador deve ser verificado quando o driver carregar.

## AGL-DEMO-011 · 05/12/2026 · Controle direto no WSL validado

**Evidência CONFIRMADA para pareamento iniciado pelo BlueZ do WSL. Estado de trabalho VALIDADO para essa sessão. Escopo APROVADO para avaliação local.**

O proprietário autorizou instalar `bluez` no Ubuntu 24.04. `apt-get install --no-install-recommends bluez=5.72-0ubuntu5.8` instalou somente esse pacote, sem atualizações, e `systemctl` confirmou D-Bus e Bluetooth ativos. O aviso de licença do pacote lista GPL-2+ e componentes LGPL-2.1+. `usbipd` 5.3.0 repassou o controlador Intel `8087:0029` diretamente ao kernel WSL `6.18.33.2-microsoft-standard-WSL2`. O BlueZ enumerou `hci0`.

O teste com o telefone iniciando pelo nome `Cronos WSL` não concluiu. Após ajustar a espera para considerar a publicação do adaptador no D-Bus além de sysfs, `python3 testar-bluetooth-wsl.py 'motorola edge 70 fusion' --iniciar` encontrou o telefone, iniciou `Device1.Pair()` e confirmou `RequestConfirmation`. O `btmon` registrou a resposta positiva HCI, notificou uma chave de enlace e mostrou `Auth Complete`. O serviço BlueZ reportou `Paired` e o programa saiu com código 0. SHA-256 do script desse ensaio: `867fd60d4bc388492914199a07cf079a341adc6b7c68c96e2fb75528ed87b905`. O vínculo de teste no Ubuntu foi removido e o adaptador voltou ao Windows em `Not shared`. [Script de controle](testar-bluetooth-wsl.py)

O ensaio confirma o funcionamento do Motorola com esse Intel por USB/IP neste fluxo. O QEMU e o AGL ficaram fora do controle. Os ambientes também usam versões diferentes do BlueZ, portanto a causa da instabilidade na VM segue indeterminada. O próximo ensaio é iniciar pelo agente D-Bus dentro do AGL e verificar A2DP com a mesma sessão ativa.

## AGL-DEMO-012 · 05/12/2026 · Análise das versões e das falhas

**Evidência CONFIRMADA para o inventário e os resultados registrados. Estado de trabalho EM PESQUISA para a causa da falha. Escopo APROVADO para análise local.**

| Camada | Versões verificadas | Resultado e limite |
|---|---|---|
| Windows e repasse USB | Windows `26H2` build `26300.10075`, driver Intel `23.60.0.1`, usbipd-win `5.3.0`, dispositivo `8087:0029` | O proprietário relata conexão anterior no Windows. O controle no WSL confirmou que o repasse permite autenticar e parear esse Motorola. O usbipd e o kernel atendem aos requisitos publicados para WSL 2. [Requisitos Microsoft](https://learn.microsoft.com/en-us/windows/wsl/connect-usb) |
| Ubuntu direto no WSL | WSL `2.7.12.0`, Ubuntu 24.04, kernel `6.18.33.2-microsoft-standard-WSL2`, BlueZ `5.72-0ubuntu5.8` | O ensaio iniciado pelo BlueZ do WSL obteve resposta positiva HCI, chave de enlace, `Auth Complete` e `Paired`. O ensaio iniciado pelo telefone nessa camada expirou. |
| QEMU e AGL | QEMU `8.2.2` (`1:8.2.2+ds-0ubuntu1.18`), libusb `1.0.27`, AGL Vimba `22.0.1` `qemux86-64`, kernel convidado `6.18.52-yocto-standard`, BlueZ `5.86` | O Intel aparece em `btusb` no Linux da série 6.18 e a demo inclui `btusb` e `btintel`. Houve um pareamento confirmado na VM e falhas em outras sessões. QEMU, kernel, versão e configuração do BlueZ e método de confirmação variaram em relação ao controle no WSL. O BlueZ 5.86 documenta uma correção na contagem de novas tentativas após falhas de autenticação. O histórico de versões não vincula essa mudança aos sintomas deste Motorola. [Driver Linux v6.18](https://raw.githubusercontent.com/torvalds/linux/v6.18/drivers/bluetooth/btusb.c) · [Repasse USB no QEMU](https://www.qemu.org/docs/master/system/devices/usb.html) · [Histórico do BlueZ 5.86](https://raw.githubusercontent.com/bluez/bluez/5.86/ChangeLog) |
| Áudio | PipeWire `1.6.8`, WirePlumber `0.5.14`, ALSA `1.2.15.2` | O ensaio confirmou saída HDA virtual e variação de volume. O log mostrou registro de endpoints A2DP no BlueZ. Ainda falta evidência de transporte A2DP ativo e áudio do celular capturado na mesma sessão. [Integração Bluetooth do WirePlumber](https://pipewire.pages.freedesktop.org/wireplumber/daemon/configuration/bluetooth.html) · [Estado do transporte BlueZ 5.86](https://raw.githubusercontent.com/bluez/bluez/5.86/doc/org.bluez.MediaTransport.rst) |
| Telefone | Motorola Edge 70 Fusion identificado pelo proprietário. Versão de Android e build da unidade ainda desconhecidos. | Os dois lados anunciaram `DisplayYesNo` no teste de comparação numérica. O controle direto no WSL demonstrou interoperabilidade de pareamento clássico com a unidade usada. |

### Leitura das falhas registradas

- **Bloqueio do rádio · confirmado e reproduzido.** `rfkill` indicou bloqueio por software `1` e físico `0` no convidado. Ao liberar e esperar a inicialização, o BlueZ chegou a `Powered: yes`. A tentativa imediata retornou `Busy`. Esse erro ocorre antes da etapa de autenticação.
- **Autenticação · falha confirmada, origem em pesquisa.** As tentativas chegaram a `User Confirmation Request`, seguidas de `Simple Pairing Complete` com `Authentication Failure (0x05)`. Nas tentativas registradas, o pedido podia fechar cerca de dois segundos após a confirmação ser solicitada, dentro do período de anúncio de 40 ou 90 segundos. `0x05` é o resultado da autenticação. A especificação registra PIN incorreto e chave incorreta como possibilidades. Nas falhas analisadas, a linha do script sobre confirmação indicava envio de `yes` ao console. O traço HCI bem-sucedido do WSL, por sua vez, registrou `User Confirmation Request Reply`, `Link Key Notification` e `Auth Complete`. [Códigos de erro da especificação Bluetooth](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/architecture%2C-mixing%2C-and-conventions/controller-error-codes.html) · [Confirmação no BlueZ 5.86](https://raw.githubusercontent.com/bluez/bluez/5.86/client/agent.c)
- **Chaves e snapshot · condição confirmada, efeito ainda hipotético.** O encerramento com `-snapshot` descarta as chaves do convidado. Se o telefone guardar o vínculo, a próxima sessão começa com estados diferentes nos dois lados. Trocar o nome divulgado de `Rafael` para `Cronos AGL` ou `Cronos Audio` preserva o endereço do rádio físico. Também houve falhas quando o proprietário relatou que as entradas estavam apenas na busca. O `Link Key Request Negative Reply` ocorreu tanto no controle bem-sucedido quanto em uma tentativa malsucedida. [Propriedades do adaptador BlueZ](https://manpages.debian.org/trixie/bluez/org.bluez.Adapter.5.en.html) · [Snapshot no QEMU](https://www.qemu.org/docs/master/system/invocation.html)
- **Repasse e firmware · hipóteses abertas.** O QEMU 8.2.2 pode desanexar o driver USB do host ao reivindicar a interface e permite um reset inicial pelo convidado na configuração padrão. O histórico do WSL tem timeouts HCI e resets de USB em sessões de repasse, sem relação temporal demonstrada com o erro de PIN. O convidado tem um conjunto limitado de arquivos de firmware Intel. Falta registrar a revisão efetivamente em execução, a transição de propriedade do USB e eventuais resets nas duas pontas de um mesmo ensaio. O aviso sobre LE Coded PHY descreve uma capacidade LE. A falha observada ocorreu no pareamento clássico. [Implementação do repasse no QEMU 8.2.2](https://raw.githubusercontent.com/qemu/qemu/v8.2.2/hw/usb/host-libusb.c)
- **Diagnóstico e critério do script · lacunas confirmadas.** A coleta posterior pode expirar no console e ocultar o erro anterior. O caminho interativo imprime o resultado de RMS e termina normalmente mesmo com a lista vazia. O código 0 da sessão pareada só confirma a conclusão do caminho automatizado. Para validar música, exigir transporte A2DP ativo no BlueZ, entrada Bluetooth roteada no PipeWire e sinal PCM durante o trecho tocado no telefone. [Script da VM](testar-multimidia.py) · [API MediaTransport do BlueZ](https://raw.githubusercontent.com/bluez/bluez/5.86/doc/org.bluez.MediaTransport.rst)

### Próximo ensaio proposto

Manter as versões atuais e fazer uma rodada com `python3 testar-multimidia.py --agente-dbus --celular 'motorola edge 70 fusion' --iniciar` no AGL, usando o mesmo fluxo e o mesmo Motorola do controle no WSL. Registrar em sequência o pedido D-Bus, a resposta HCI do controlador e o resultado da autenticação. Se parear, manter a VM e o vínculo ativos enquanto o telefone toca música para verificar transporte, roteamento e PCM. Se a resposta HCI faltar, comparar os eventos do BlueZ e do kernel convidado. Se o controlador responder e a autenticação ainda falhar, comparar os tempos e eventos USB do QEMU com o HCI e o estado do vínculo no telefone. A rodada depende da decisão do proprietário e da disponibilidade do celular.

Foram consultados `wsl --version`, `uname -r`, `dpkg-query -W`, `usbipd --version`, `pnputil` e o manifesto da imagem. `python3 -m ast` verificou a sintaxe dos três scripts. `qemu-system-x86_64 -trace help` confirmou a disponibilidade de `usb_host_reset`, `usb_host_detach_kernel`, `usb_host_claim_interface` e `usb_host_req_complete`. O SHA-256 do manifesto conferiu com `646c6c3b8bf0b6a57bb9c7a16e72ad5d39b82b61163d7a7d9d7551c6b12d3271`. A revisão foi documental e estática, sem nova sessão de pareamento ou áudio.
