# Apre l'editor, esegue uno script di questa cartella (che finisce con passi_editor.py), chiude l'editor, stampa l'esito e rimette a posto la configurazione.
# lancia_editor.ps1 -Script importa_oggetti.py [-Solo cactus]
param([Parameter(Mandatory)][string]$Script, [string]$Solo = '')
. "$PSScriptRoot\..\..\..\..\_tools\macchina.ps1"; $m = (Get-Macchina).unreal
$u = Join-Path $PSScriptRoot '..\DamnCactus\DamnCactus.uproject' | Resolve-Path; $py = (Join-Path $PSScriptRoot $Script).Replace('\', '/')
$env:CHIUDI = '1'; $env:SOLO = $Solo; $e = Join-Path (Split-Path $u) ('Saved\' + [IO.Path]::GetFileNameWithoutExtension($Script) + '.json'); if (Test-Path $e) { Remove-Item $e }
$p = Start-Process (Join-Path $m 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList "`"$u`"", "-ExecCmds=`"py $py`"" -PassThru
$log = Join-Path (Split-Path $u) 'Saved\Logs\DamnCactus.log'; $inizio = Get-Date
while (-not $p.WaitForExit(3000)) {
    $s = ((Get-Date) - $inizio).TotalSeconds
    # lo script e' caduto prima di cominciare: niente esito ma un errore di Python nel registro
    if (-not (Test-Path $e) -and $s -gt 20 -and (Get-Item $log).LastWriteTime -gt $inizio) {
        $r = Select-String -Path $log -Pattern 'LogPython: Error' | Select-Object -Last 8
        if ($r) { $r.Line; Stop-Process -Id $p.Id; break }
    }
    if ($s -gt 1500) { Write-Output "ancora aperto dopo 25 minuti (processo $($p.Id))"; break }
}
if (Test-Path $e) { Get-Content $e -Raw } else { Write-Output 'nessun esito' }
git -C (Split-Path $u) checkout HEAD -- Config/DefaultEngine.ini
