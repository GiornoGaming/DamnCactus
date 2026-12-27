# Apre l'editor, importa gli animali indicati, rifa' il livello L_ProvaAnimali, chiude l'editor e rimette a posto la configurazione.
# porta_animali.ps1 -Chi Armadillo,Cinghiale
param([string[]]$Chi = @())
. "$PSScriptRoot\..\..\..\..\_tools\macchina.ps1"; $m = (Get-Macchina).unreal
$u = Join-Path $PSScriptRoot '..\DamnCactus\DamnCactus.uproject' | Resolve-Path; $py = (Join-Path $PSScriptRoot 'importa_animali.py').Replace('\', '/')
if ($Chi.Count) { $env:ANIMALI = $Chi -join ',' } else { Remove-Item Env:ANIMALI -ErrorAction SilentlyContinue }
$env:CHIUDI = '1'; $e = Join-Path (Split-Path $u) 'Saved\importa_animali.json'; if (Test-Path $e) { Remove-Item $e }
$p = Start-Process (Join-Path $m 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList "`"$u`"", "-ExecCmds=`"py $py`"" -PassThru
if (-not $p.WaitForExit(540000)) { Write-Output "ancora aperto dopo 9 minuti (processo $($p.Id))" }
Get-Content $e -Raw
git -C (Split-Path $u) checkout HEAD -- Config/DefaultEngine.ini
