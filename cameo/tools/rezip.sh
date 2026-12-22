#!/bin/bash
# Rebuild cameo/coqconquer-cameo-kit.zip from the edited kit folder
set -e
cd /home/claude/kit && rm -f /tmp/kit.zip && zip -q -r -X /tmp/kit.zip . && cp /tmp/kit.zip /home/claude/coqconquer/cameo/coqconquer-cameo-kit.zip && ls -la /home/claude/coqconquer/cameo/coqconquer-cameo-kit.zip
