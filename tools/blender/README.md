# Blender para o Cronos OS

Abra `blender-4.5.17-windows-x64\blender.exe` nesta pasta. O complemento inicia a ponte local automaticamente na cena padrão. Na janela 3D, pressione `N` e abra **MCP for Blender** para ver o estado ou iniciar a ponte manualmente. Reinicie a extensão do Codex para carregar a entrada `blender`. [Documentação do MCP no Codex](https://developers.openai.com/codex/mcp) · [Documentação do complemento](https://github.com/ahujasid/mcp-for-blender#installing-the-blender-addon)

## OS-HMI-3D-01 · 07/12/2026 · Blender portátil no Windows x64

**Evidência CONFIRMADO. Trabalho VALIDADO. Escopo APROVADO para a preparação do modelo no computador de desenvolvimento.**

O ZIP oficial do Blender 4.5.17 LTS foi baixado, conferido com o manifesto de hashes e extraído. `blender.exe --version` retornou a compilação `2f5ec98689b8`. As preferências e o complemento ficam no diretório `portable` ao lado do executável. A licença GPL e os avisos do pacote estão em `copyright.txt` e `license/`. [Arquivo oficial do Blender](https://download.blender.org/release/Blender4.5/blender-4.5.17-windows-x64.zip) · [Manifesto SHA-256](https://download.blender.org/release/Blender4.5/blender-4.5.17.sha256) · [Manual de instalação portátil](https://docs.blender.org/manual/en/4.5/advanced/blender_directory_layout.html)

SHA-256 do ZIP `282b9bfc14065d6341c0d70d83992f80bde09d99e0099bff260c94bbec93803d`.

## OS-HMI-3D-02 · 07/12/2026 · Controle local por MCP

**Evidência CONFIRMADO. Trabalho VALIDADO no teste de integração. Escopo APROVADO para modelagem local.**

O servidor MCP for Blender 2.5.0 (GPL-3.0-or-later) usa o Python 3.11.15 incluído no Blender. O complemento incluído no wheel declara versão 2.2 e protocolo 18. As dependências foram instaladas em `mcp-packages` a partir de wheels do PyPI. O relatório local `pip-install-report.json` registra versões, URLs e hashes dos wheels resolvidos. Os arquivos `METADATA` e as licenças das respectivas pastas `.dist-info` foram conferidos na instalação. [Distribuição no PyPI](https://pypi.org/project/mcp-for-blender/2.5.0/)

| Arquivo | SHA-256 |
| --- | --- |
| `mcp_for_blender-2.5.0-py3-none-any.whl` | `920a31d3b734cd33bfe61c2c69a1b9e608e7722099af7840ad4c6d3de25dd757` |
| `portable/scripts/addons/blender_mcp.py` | `9616dac86ce375a72289ba61c58a5a44288ca9b86b2be82728de97ff55ed3f6a` |
| `pip-install-report.json` | `4e967d214da3ec94274e74b000778740fd84ecba62d814d4260a2dfc8c5878dc` |
| `smoke-test.py` | `889990fd9077dd65107e8fd5853e7749e2c25a430c498c702ca7ff7a8caa1cbe` |

O Codex não carregou a configuração de projeto durante a tentativa com `codex mcp get blender`. A entrada foi então registrada em `C:\Users\Lenovo\.codex\config.toml` com `codex mcp add`. `codex mcp list` mostrou `blender` habilitado via STDIO. O complemento escuta em `127.0.0.1:9876` e a configuração do servidor usa `DISABLE_TELEMETRY=true`.

Para reproduzir, abra a cena padrão com `blender.exe --offline-mode` e rode o comando abaixo a partir desta pasta. O teste usa a entrada real do Codex para iniciar o servidor, negociar o protocolo, ler a cena e criar e remover uma malha temporária.

```powershell
& .\blender-4.5.17-windows-x64\4.5\python\bin\python.exe -I -B .\smoke-test.py 'C:\Users\Lenovo\.codex\config.toml'
```

O cliente de teste recebeu 12 ferramentas, encontrou câmera, luz e cubo e verificou a criação e a remoção de uma malha de oito vértices. O log `mcp-smoke-server.log` registrou o protocolo 18, a conexão local e a telemetria desativada. O sandbox do teste impediu a escrita do índice de recursos em `AppData`. A leitura e a edição da cena concluíram com código 0. A conversa ativa precisa recarregar as ferramentas do Codex.

Em 07/12/2026, registrei o mesmo servidor no Claude Code com escopo `local`. Usei o CLI incluído na extensão do VS Code 2.1.337, porque `claude` não está no `PATH`. O comando `claude mcp add blender --scope local` usou o mesmo executável, os mesmos argumentos e as mesmas variáveis de ambiente da entrada do Codex. A entrada ficou em `C:\Users\Lenovo\.claude.json`, no projeto `Cronos-Project`. Em seguida, `claude mcp get blender` retornou `Connected`. A extensão do VS Code registra o projeto como `c:/Users/...`, com a letra da unidade minúscula, e o CLI gravou a entrada em `C:/Users/...`. Por isso, a sessão aberta depois de reiniciar o VS Code não carregou o servidor. Copiei a entrada `blender` para a chave minúscula do mesmo arquivo e guardei uma cópia de segurança do arquivo anterior. Com o `cronos-2024.blend` aberto no Blender, a porta `127.0.0.1:9876` respondeu. As ferramentas aparecem só em uma sessão nova do Claude Code. Na sessão seguinte, `get_addon_status` informou o Blender 4.5.17 LTS, o protocolo 18 e a telemetria desativada. `execute_blender_code` e `look` funcionaram na revisão [OS-HMI-3D-09](../../projects/os/hmi/assets/cronos-2024/README.md#os-hmi-3d-09--07122026--acervo-por-ângulo-colunas-e-vidros). Executar o `build()` do `modelar.py` dentro do Blender conectado chama `read_factory_settings`, que derruba a ponte do MCP. Gere o modelo em segundo plano e abra o `.blend` resultante pelo MCP. Abrir um arquivo com `wm.open_mainfile`, agendado por `bpy.app.timers`, preservou a ponte. Para remover a entrada, use `claude mcp remove blender -s local`.

## Próxima tarefa no AGL

O [modelo exterior do Cronos 2024](../../projects/os/hmi/assets/cronos-2024/README.md) está disponível em `.blend` e `.glb`. A próxima tarefa é testar o GLB na HMI Flutter da VM AGL Vimba 22.0.1. [Inventário do veículo](../../docs/VEHICLE.md) · [Demo AGL](../agl-demo/README.md)
