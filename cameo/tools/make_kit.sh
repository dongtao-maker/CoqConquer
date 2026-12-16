#!/bin/bash
# Sync the generated pack into the local Cameo checkout and rebuild coqconquer-cameo-kit.zip.
set -e
CAMEO=/home/claude/ext/Cameo-mod
rm -rf "$CAMEO/mods/cameo/ContentPacks/CoqConquer"
cp -r /home/claude/cameo-port/CoqConquer "$CAMEO/mods/cameo/ContentPacks/CoqConquer"
cd "$CAMEO"
KIT=/home/claude/coqconquer/cameo/coqconquer-cameo-kit.zip
rm -f "$KIT"
zip -q -r -X "$KIT" mods/cameo/ContentPacks/CoqConquer mods/cameo/ai/ai.yaml mods/cameo/ai/fransbot_lists.yaml \
  mods/cameo/uibits/flags.png mods/cameo/uibits/flags_2x.png mods/cameo/uibits/flags_3x.png mods/cameo/uibits/flags_4x.png \
  mods/cameo/chrome.yaml mods/cameo/audio/notifications.yaml mods/cameo/metrics.yaml mods/cameo/mod.yaml \
  OpenRA.Mods.Cameo/Projectiles/RevealingBullet.cs OpenRA.Mods.Cameo/Traits/ChickenGlide.cs
unzip -l "$KIT" | tail -1
