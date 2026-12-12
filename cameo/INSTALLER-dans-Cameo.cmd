@echo off
chcp 65001 >nul
setlocal
rem Coq et Conquer dans Cameo : telecharge Cameo (version testee) et y ajoute nos deux factions.
set "KIT=%~dp0coqconquer-cameo-kit.zip"
set "SHA=208f57b6677a20a40a15fdf323eaea224b60ab4d"
set "DEST=C:\Jeux\Cameo-CoqConquer"
echo ==================================================
echo   Coq et Conquer dans Cameo - installation
echo ==================================================
echo.
if not exist "%KIT%" (
  echo Le fichier coqconquer-cameo-kit.zip est introuvable a cote de ce script.
  goto err
)
if exist "%DEST%\mods\cameo\mod.yaml" goto apply
echo Etape 1/2 : telechargement de Cameo (environ 1,5 Go).
echo Cela peut prendre un bon moment, ne ferme pas cette fenetre...
echo.
curl -L --fail -o "%TEMP%\cameo-src.zip" "https://github.com/cameo-mod/Cameo-mod/archive/%SHA%.zip"
if errorlevel 1 goto err
echo.
echo Decompression (quelques minutes)...
if not exist "C:\Jeux" mkdir "C:\Jeux"
tar -xf "%TEMP%\cameo-src.zip" -C "C:\Jeux"
if errorlevel 1 goto err
move "C:\Jeux\Cameo-mod-%SHA%" "%DEST%" >nul
if errorlevel 1 goto err
del "%TEMP%\cameo-src.zip"
:apply
echo.
echo Etape 2/2 : ajout des Dong Tao et des Rongeurs dans Cameo...
tar -xf "%KIT%" -C "%DEST%"
if errorlevel 1 goto err
echo.
echo Creation du raccourci "Cameo - Coq et Conquer" sur le Bureau...
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\Cameo - Coq et Conquer.lnk'); $s.TargetPath='%DEST%\launch-game.cmd'; $s.WorkingDirectory='%DEST%'; $s.Save()"
echo.
echo ==================================================
echo   Termine ! Cameo est dans : %DEST%
echo ==================================================
echo Ensuite : double-clique sur make.cmd dans ce dossier, tape all puis Entree.
echo Quand c'est fini, lance le jeu avec le raccourci "Cameo - Coq et Conquer" du Bureau.
echo.
explorer "%DEST%"
pause
exit /b 0
:err
echo.
echo *** Une erreur est survenue. Fais une capture d'ecran de cette fenetre
echo *** et envoie-la a Claude.
pause
exit /b 1
