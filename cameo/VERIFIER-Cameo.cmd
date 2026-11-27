@echo off
chcp 65001 >nul
rem Met a jour nos factions dans Cameo puis fait verifier toutes les regles par Cameo.
set "DEST=C:\Jeux\Cameo-CoqConquer"
if not exist "%DEST%\mods\cameo\mod.yaml" (
  echo Cameo n'est pas installe dans %DEST%. Lance d'abord INSTALLER-dans-Cameo.cmd
  pause
  exit /b 1
)
echo Mise a jour des Dong Tao et des Rongeurs...
tar -xf "%~dp0coqconquer-cameo-kit.zip" -C "%DEST%"
echo Verification des regles par Cameo (une a deux minutes)...
cd /d "%DEST%"
call utility.cmd cameo --check-yaml > "%~dp0verification.txt" 2>&1
echo.
echo Termine. Dis a Claude : "verification faite".
pause
