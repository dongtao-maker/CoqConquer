#!/bin/bash
# Turns a clean Cameo checkout (first argument) into "Coq et Conquer (Cameo)":
# adds the Dong Tao and Rodents kit, our icons and our names for the installers.
set -e
SRC="$1"
KIT="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "${KIT}/.." && pwd)"
cd "${SRC}"
unzip -o -q "${KIT}/coqconquer-cameo-kit.zip" -d .
cp "${ROOT}"/packaging/artwork/icon_*.png packaging/artwork/
set_cfg() { perl -pi -e "s|^$1=.*|$1=\"$2\"|" mod.config; }
set_cfg PACKAGING_INSTALLER_NAME "CoqConquer"
set_cfg PACKAGING_DISPLAY_NAME "Coq et Conquer (Cameo)"
set_cfg PACKAGING_WINDOWS_LAUNCHER_NAME "CameoCoqConquer"
set_cfg PACKAGING_WINDOWS_INSTALL_DIR_NAME "Cameo Coq et Conquer"
set_cfg PACKAGING_WINDOWS_REGISTRY_KEY "CameoCoqConquer"
# Desktop shortcut "Coq et Conquer (Cameo)" instead of "OpenRA - ..."
perl -pi -e 's|\$DESKTOP\\OpenRA - \$\{PACKAGING_DISPLAY_NAME\}\.lnk|\$DESKTOP\\\$\{PACKAGING_DISPLAY_NAME\}.lnk|g' packaging/windows/buildpackage.nsi
# Mac application named "Coq et Conquer (Cameo).app"
perl -pi -e 's|^PACKAGING_OSX_APP_NAME="OpenRA - \$\{PACKAGING_DISPLAY_NAME\}\.app"|PACKAGING_OSX_APP_NAME="\$\{PACKAGING_DISPLAY_NAME\}.app"|' packaging/macos/buildpackage.sh
grep -E '^PACKAGING_(INSTALLER|DISPLAY|WINDOWS)' mod.config
grep -n 'DESKTOP\\' packaging/windows/buildpackage.nsi | head -2
grep -n '^PACKAGING_OSX_APP_NAME' packaging/macos/buildpackage.sh
