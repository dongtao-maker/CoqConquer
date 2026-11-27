@echo off
chcp 65001 >nul
rem Met a jour les Dong Tao et les Rongeurs dans Cameo puis lance le jeu.
set "DEST=C:\Jeux\Cameo-CoqConquer"
if not exist "%DEST%\mods\cameo\mod.yaml" (
  echo Cameo n'est pas installe dans %DEST%. Lance d'abord INSTALLER-dans-Cameo.cmd
  pause
  exit /b 1
)
echo Mise a jour des Dong Tao et des Rongeurs...
tar -xf "%~dp0coqconquer-cameo-kit.zip" -C "%DEST%"
echo Lancement de Cameo...
cd /d "%DEST%"
start "" launch-game.cmd
