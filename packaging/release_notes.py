#!/usr/bin/env python3
"""Writes the French release page of Coq et Conquer, in order: choose, download, install, play.

Usage: release_notes.py TAG OWNER/REPO > notes.md
Reads the files already attached to the release (gh api) to show sizes and spot missing ones.
"""
import json, subprocess, sys

tag, repo = sys.argv[1], sys.argv[2]
owner, name = repo.split('/')
try:
    assets = json.loads(subprocess.check_output(['gh', 'api', f'repos/{repo}/releases/tags/{tag}'], text=True)).get('assets', [])
except Exception:
    assets = []
have = {a['name']: a['size'] for a in assets}
base = f'https://github.com/{repo}/releases/download/{tag}/'
pages = f'https://{owner.lower()}.github.io/{name}/'

def link(fname, label):
    if fname in have:
        mb = have[fname] / 1e6
        size = f'{mb:.0f} Mo' if mb >= 10 else f'{mb:.1f} Mo'.replace('.', ',')
        return f'[{label}]({base}{fname}) ({size})'
    return f'{label} : fichier en cours de préparation, reviens dans un moment'

win = f'CoqConquer-{tag}-x64.exe'
mac = f'CoqConquer-{tag}.dmg'
apk = f'CoqConquer-{tag}-Android.apk'
lin = f'CoqConquer-{tag}-x86_64.AppImage'
kit = f'CoqConquer-{tag}-Cameo.zip'

print(f"""# Coq et Conquer {tag}

## Étape 1 : télécharge le fichier de ton appareil

| Appareil | Lien |
|---|---|
| PC Windows | {link(win, 'Télécharger pour Windows')} |
| Mac | {link(mac, 'Télécharger pour Mac')} |
| Téléphone Android | {link(apk, "Télécharger l'appli Android")} |
| iPhone ou iPad | rien à télécharger : [ouvre ce lien dans Safari]({pages}) |
| Linux | {link(lin, 'Télécharger pour Linux')} |

Sur PC et Mac, tu joues à Coq et Conquer dans Cameo, avec toutes les factions. Sur téléphone, c'est l'édition tactile, faite pour jouer au doigt.

## Étape 2 : installe

### PC Windows
1. Ouvre le fichier téléchargé.
2. Si Windows affiche « Windows a protégé votre ordinateur », clique sur « Informations complémentaires », puis sur « Exécuter quand même ».
3. Clique sur « Suivant » jusqu'à la fin.
4. Lance le jeu avec l'icône « Coq et Conquer (Cameo) » du Bureau.

### Mac
1. Ouvre le fichier téléchargé, puis glisse l'appli dans « Applications ».
2. La première fois, fais un clic droit sur l'appli, puis « Ouvrir », et confirme.

### Téléphone Android
1. Ouvre le fichier téléchargé.
2. Si le téléphone le demande, autorise l'installation d'applis inconnues.
3. Si tu avais déjà une version, celle-ci s'installe par-dessus, sans rien perdre.

### iPhone ou iPad
1. Ouvre [le lien du jeu]({pages}) dans Safari.
2. Touche le bouton Partager, puis « Sur l'écran d'accueil ».
3. Lance le jeu avec la nouvelle icône.

### Linux
1. Fais un clic droit sur le fichier, « Propriétés », et coche « Autoriser l'exécution ».
2. Double-clique dessus.

## Étape 3 : joue avec un ami

Sur PC et Mac, vous devez avoir tous les deux la même version ({tag}). Ensuite, rejoignez la même partie dans Cameo, en ligne ou sur le serveur.

Sur téléphone, un joueur crée la partie et donne son code de 4 lettres. L'autre le tape après avoir touché « Jouer avec un ami ».

<details>
<summary>Autres fichiers (tu n'en as pas besoin pour jouer)</summary>

- `{kit}` : le kit à ajouter à un Cameo que tu as déjà installé toi-même.
- `CoqConquer-Autonome-...` : l'ancien jeu autonome, sans Cameo (poulets contre marmottes seulement).
- « Source code » : le code du jeu, pour les développeurs.

</details>
""")

# What changed in this version: packaging/changelog/<tag>.md, shown after the install steps
import os
_cl = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'changelog', tag + '.md')
if os.path.exists(_cl):
    print('\n## Quoi de neuf dans la ' + tag + '\n')
    print(open(_cl, encoding='utf-8').read().strip())
