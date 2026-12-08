<#
.SYNOPSIS
    Conferência completa de um mestre do Cronos: medição, travas, regressão por zona, fotos e painel.

.DESCRIPTION
    1. medir.py mede o mestre e grava <Saida>/medicao.json.
    2. comparar.py confere travas e alvos (alvos.json) e, com -Base, a regressão por zona dos
       pedidos declarados (zonas.json). O relatório vai para <Saida>/conferencia.md.
    3. fotos.ps1 renderiza o conjunto de fotos em <Saida>/fotos e, se houver fotos da base,
       monta o painel de antes e depois em <Saida>/fotos/painel.

    Nada disso altera ou salva o .blend. O código de saída é o de comparar.py: 0 passou,
    1 falhou, 2 erro de uso.

.PARAMETER Mestre
    Arquivo .blend a conferir.

.PARAMETER Saida
    Pasta da conferência, por exemplo tools/blender/<frente>/conferencia.

.PARAMETER Base
    medicao.json do mestre de partida. Sem ela, só as travas e os alvos são conferidos.

.PARAMETER Pedidos
    Pedidos que a revisão declara ter feito, por exemplo P-12,P-13. Liberam as zonas de zonas.json
    e tornam obrigatórios os alvos desses pedidos em alvos.json.

.PARAMETER FotosAntes
    Pasta de fotos da base. Se omitida, usa a pasta fotos ao lado da medicao.json da base, se existir.

.PARAMETER SemFotos
    Só mede e compara.

.EXAMPLE
    # Maçanetas e juntas (P-14 e P-15), partindo da conferência do revisor da revisão 38
    powershell -ExecutionPolicy Bypass -File .\projects\os\hmi\assets\cronos-2024\conferencia\conferir.ps1 `
        -Mestre tools\blender\<frente-nova>\revisao\cronos-2024.blend `
        -Saida tools\blender\<frente-nova>\conferencia `
        -Base tools\blender\cronos-v5-lisura-lateral\revisor\medicao.json `
        -Pedidos P-14,P-15 -Rapido
#>
param(
    [Parameter(Mandatory = $true)][string] $Mestre,
    [Parameter(Mandatory = $true)][string] $Saida,
    [string] $Base = '',
    [string] $Pedidos = '',
    [string] $FotosAntes = '',
    [string] $Vistas = 'conferencia',
    [string] $Modo = 'estudio,rasante',
    [string] $Fotos = '826312,viasul,my26',
    [switch] $Rapido,
    [switch] $SemFotos,
    [int] $Limite = 12
)

$ErrorActionPreference = 'Stop'
$raiz = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..\..\..')).Path
$blender = Join-Path $raiz 'tools\blender\blender-4.5.17-windows-x64\blender.exe'
$python = Join-Path $raiz 'tools\blender\blender-4.5.17-windows-x64\4.5\python\bin\python.exe'
foreach ($exe in @($blender, $python)) { if (-not (Test-Path $exe)) { throw "Não encontrado: $exe" } }

function Get-CaminhoAbsoluto([string] $caminho) {
    if ([IO.Path]::IsPathRooted($caminho)) { return [IO.Path]::GetFullPath($caminho) }
    return [IO.Path]::GetFullPath((Join-Path (Get-Location).Path $caminho))
}

function Invoke-Registrado([string] $exe, [string[]] $argumentos, [string] $registro, [string] $padrao) {
    $eap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $codificacao = $null
    try { $codificacao = [Console]::OutputEncoding; [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
    try {
        & $exe @argumentos 2>&1 | ForEach-Object { "$_" } | Out-File -FilePath $registro -Encoding utf8
        $codigo = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $eap
        if ($codificacao) { try { [Console]::OutputEncoding = $codificacao } catch {} }
    }
    if ($padrao) {
        Select-String -Path $registro -Pattern $padrao | ForEach-Object { Write-Host ('  ' + $_.Line) }
    }
    return $codigo
}

$Mestre = Get-CaminhoAbsoluto $Mestre
if (-not (Test-Path $Mestre)) { throw "Mestre não encontrado: $Mestre" }
$Saida = Get-CaminhoAbsoluto $Saida
New-Item -ItemType Directory -Force -Path $Saida | Out-Null
$sha = (Get-FileHash -Algorithm SHA256 -Path $Mestre).Hash.ToLower()
Write-Host "Mestre: $Mestre"
Write-Host "SHA-256: $sha"

# 1. Medição
$medicao = Join-Path $Saida 'medicao.json'
Write-Host 'Medindo ...'
$codigo = Invoke-Registrado $blender @('-b', '--factory-startup', $Mestre, '--python-exit-code', '1',
    '--python', (Join-Path $PSScriptRoot 'medir.py'), '--', $medicao) (Join-Path $Saida 'medir.log') 'MEDIR_OK|Traceback|Error'
if ($codigo -ne 0 -or -not (Test-Path $medicao)) { throw "medir.py falhou (código $codigo). Veja $(Join-Path $Saida 'medir.log')" }

# 2. Travas, alvos e regressão
$relatorio = Join-Path $Saida 'conferencia.md'
$argumentos = @((Join-Path $PSScriptRoot 'comparar.py'), '--novo', $medicao, '--relatorio', $relatorio,
                '--limite', "$Limite")
if ($Base) {
    $Base = Get-CaminhoAbsoluto $Base
    if (-not (Test-Path $Base)) { throw "Base não encontrada: $Base" }
    $argumentos += @('--base', $Base)
}
if ($Pedidos) { $argumentos += @('--pedidos', $Pedidos) }
Write-Host 'Comparando ...'
$resultado = Invoke-Registrado $python $argumentos (Join-Path $Saida 'comparar.log') '\*\*FALHA\*\*|^PASSOU|^FALHOU|Pedidos sem zona'
if ($resultado -eq 2) { throw "comparar.py recusou os argumentos. Veja $(Join-Path $Saida 'comparar.log')" }
Write-Host "Relatório: $relatorio"

# 3. Fotos e painel
if (-not $SemFotos) {
    if (-not $FotosAntes -and $Base) {
        $candidata = Join-Path (Split-Path -Parent $Base) 'fotos'
        if (Test-Path (Join-Path $candidata 'fotos.json')) { $FotosAntes = $candidata }
    }
    $parametros = @{ Mestre = $Mestre; Saida = (Join-Path $Saida 'fotos'); Vistas = $Vistas; Modo = $Modo;
                     Fotos = $Fotos; Rapido = [bool]$Rapido }
    if ($FotosAntes) { $parametros['Antes'] = $FotosAntes } else { Write-Host 'Sem fotos da base: painel de antes e depois não gerado.' }
    & (Join-Path $PSScriptRoot 'fotos.ps1') @parametros
}

Write-Host ($(if ($resultado -eq 0) { 'CONFERÊNCIA: PASSOU' } else { 'CONFERÊNCIA: FALHOU (veja o relatório)' }))
exit $resultado
