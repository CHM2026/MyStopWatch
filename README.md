# MyStopWatch

<p align="center"><img src="assets/icon.png" width="96" alt="Icône de MyStopWatch"></p>

[Français](README.md) · [English](README.en.md) · [العربية](README.ar.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-41CD52?logo=qt&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-blue)
![CI](https://github.com/CHM2026/MyStopWatch/actions/workflows/ci.yml/badge.svg)
![Build](https://github.com/CHM2026/MyStopWatch/actions/workflows/build.yml/badge.svg)

**MyStopWatch** est une petite application de bureau multiplateforme (Windows, macOS, Linux) développée avec **PySide6 (Qt)**. Elle réunit un **chronomètre** et un **minuteur / compte à rebours** dans une fenêtre compacte et sans cadre, avec affichage LCD, thèmes clair/sombre et alerte sonore de fin.

## Fonctionnalités

- **Chronomètre** : compte vers le haut depuis `00:00.00`, avec objectif optionnel au format `mm:ss`.
- **Minuteur** : compte à rebours depuis une durée saisie jusqu'à `00:00.00`.
- **Alerte de fin** : bip (`beep.wav`) et flash de la fenêtre, puis arrêt automatique.
- **Mode compact** : réduit la fenêtre au strict nécessaire pour agrandir visuellement le temps affiché.
- **Thèmes clair et sombre** (`themes/dark.qss`, `themes/light.qss`), sombre par défaut.
- **Interface en 3 langues** — français, anglais et arabe (avec mise en page droite-à-gauche) — commutable à chaud et mémorisée.
- **Icône dédiée** pour la fenêtre, les exécutables Windows/macOS et la documentation.
- **Fenêtre sans cadre** déplaçable à la souris, avec poignée de redimensionnement et option « Toujours visible ».
- **Saisie validée** : le bouton `Réinitialiser` reste désactivé tant que la saisie n'est pas valide.
- **Confirmation avant fermeture** si un compteur est encore en cours.
- **Raccourcis clavier** pour piloter l'application sans la souris.

## Prérequis

- Python **3.10+**
- `pip`
- Un environnement de bureau compatible Qt

> PySide6 fournit les bibliothèques Qt nécessaires. Le module `QtMultimedia` est utilisé pour le son ; s'il est indisponible, un bip système sert de repli.

## Installation

Cloner le dépôt, puis créer et activer un environnement virtuel :

```bash
git clone https://github.com/CHM2026/MyStopWatch.git
cd MyStopWatch
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux (bash/zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Lancement

```bash
python stop_watch.py
```

Sous Windows (environnement virtuel activé) :

```powershell
python .\stop_watch.py
```

## Utilisation

### Interface

- L'affichage LCD occupe l'essentiel de la fenêtre.
- Le bouton `⋮` en haut à droite ouvre le menu : démarrer/pause, réinitialiser, changer de mode, changer de thème, langue, « Toujours visible », mode compact, réduire et quitter.
- La fenêtre se déplace en glissant le LCD ou le fond de la fenêtre.
- En mode normal, une poignée en bas à droite permet de redimensionner la fenêtre.

### Mode chronomètre

1. Laisser le champ vide pour un chronomètre simple, ou saisir un temps cible (`mm:ss`, ex. `01:30`).
2. Démarrer avec `Démarrer`, `Espace` ou un clic sur le LCD.
3. `Pause` fige le temps ; `Réinitialiser` remet à `00:00.00` et efface la saisie.

Avec un objectif, l'application émet un bip et flashe à l'atteinte de la cible, puis s'arrête exactement dessus.

### Mode compte à rebours

1. Passer en mode compte à rebours via le menu (ou `M`).
2. Saisir une durée `mm:ss` (ex. `00:45`).
3. Démarrer : le temps défile jusqu'à `00:00.00`, puis bip/flash et arrêt.

### Mode compact

Le mode compact s'active depuis le menu. La fenêtre est automatiquement maintenue dans l'écran disponible lors des changements de taille.

| Contexte | Taille | Saisie `mm:ss` |
| --- | --- | --- |
| Chrono à l'arrêt, avant le départ | `300×145` | visible (temps cible) |
| Chrono en cours ou en pause | `280×82` | masquée |
| Compte à rebours | `300×145` | visible |
| Chrono après `Réinitialiser` | `300×145` | de nouveau visible |

En compact, le libellé d'état et la poignée de redimensionnement sont masqués. Le champ de saisie réapparaît dès qu'il redevient utile (départ d'un chrono ou réinitialisation).

### Thèmes

Le menu permet de basculer entre le thème **sombre** (par défaut) et le thème **clair**. Les styles sont chargés depuis `themes/dark.qss` et `themes/light.qss` : ils peuvent être personnalisés sans modifier le code.

### Langues

L'application est disponible en **français**, **anglais** et **arabe**. Le sous-menu `Langue` propose chaque langue écrite dans sa propre langue : `Français`, `English`, `العربية`.

- Au premier lancement, la langue du système est utilisée si elle est prise en charge ; sinon le français.
- Le changement est immédiat, sans redémarrage, et le choix est mémorisé dans les préférences.
- En arabe, toute l'interface passe en **droite-à-gauche** (libellés, menu, disposition). La saisie `mm:ss` et l'affichage LCD restent lus de gauche à droite, comme les chiffres.

Les traductions sont centralisées dans `i18n.py` (une entrée par langue et par clé). Pour ajouter une langue, il suffit d'ajouter son code dans `LANGUAGES`, son nom dans `LANGUAGE_NAMES` et un bloc de traductions : les tests vérifient automatiquement que toutes les langues possèdent les mêmes clés.

### Toujours visible

L'option « Toujours visible » place la fenêtre au-dessus des autres applications. Elle est mémorisée entre deux lancements.

## Raccourcis clavier

| Touche | Action |
| --- | --- |
| `Espace` | Démarrer / mettre en pause |
| `R` | Réinitialiser |
| `M` | Changer de mode (chrono ↔ compte à rebours) |
| `Échap` | Quitter (confirmation si un compteur est actif) |

`Espace` fonctionne également lorsque le champ de saisie a le focus.

## Son de fin (`beep.wav`)

L'application lit le fichier `beep.wav` placé à côté de l'application (dans le bundle `_MEIPASS` pour la version empaquetée).

- Fichier présent et lisible : il est joué à l'objectif ou à la fin du minuteur.
- Fichier absent ou illisible : repli sur le bip système (`QApplication.beep()`).

Pour personnaliser le son, remplacez `beep.wav` par un autre fichier WAV compatible avec Qt Multimedia, en conservant le même nom.

## Préférences enregistrées

Les préférences (thème, langue, mode, taille/position de la fenêtre, mode compact, « Toujours visible ») sont stockées dans le dossier de configuration standard du système, via `QStandardPaths.AppConfigLocation`.

Sous Windows, par exemple :

```text
%LOCALAPPDATA%\MyStopWatch\Chronomètre\settings.ini
```

Au premier lancement, un ancien fichier `settings.ini` présent à côté du script est migré automatiquement. Le fichier `settings.ini` du projet n'est donc pas versionné.

## Structure du projet

```text
MyStopWatch/
├─ stop_watch.py          # Application (interface, logique, thèmes, préférences)
├─ i18n.py                # Traductions français / anglais / arabe
├─ beep.wav               # Son de fin (optionnel mais recommandé)
├─ build.py               # Construction de l'exécutable (PyInstaller)
├─ assets/
│  ├─ icon.png            # Icône source 1024 px (fenêtre, Linux, README)
│  ├─ icon.ico            # Icône Windows (16 à 256 px)
│  └─ icon.icns           # Icône macOS
├─ themes/
│  ├─ dark.qss            # Thème sombre
│  └─ light.qss           # Thème clair
├─ tests/
│  ├─ conftest.py         # Fixtures partagées (Qt hors écran, préférences isolées)
│  ├─ test_i18n.py        # Couverture et cohérence des traductions
│  ├─ test_logic.py       # Formatage, analyse des saisies, ressources
│  ├─ test_timer.py       # Chrono, compte à rebours, fermeture
│  └─ test_ui.py          # Mode compact, thèmes, langues, persistance
├─ tools/
│  └─ make_icons.py       # Régénère assets/ (PNG, ICO, ICNS) via Pillow
├─ requirements.txt       # Dépendances d'exécution (PySide6)
├─ requirements-dev.txt   # Dépendances de test (pytest, pytest-qt)
├─ requirements-build.txt # Dépendances de construction (PyInstaller)
├─ README.md              # Documentation française
├─ README.en.md           # Documentation anglaise
├─ README.ar.md           # Documentation arabe
├─ LICENSE                # Licence MIT
├─ .gitignore             # Fichiers exclus du dépôt
├─ .gitattributes         # Normalisation des fins de ligne
└─ .github/
   └─ workflows/
      ├─ ci.yml           # CI : compilation + tests hors écran
      └─ build.yml        # Exécutables Windows/Linux/macOS + release
```

## Limites

- L'affichage est limité à `99:59:59` (8 digits). En mode chrono, le compteur s'arrête proprement à cette durée avec un message dédié.
- Le mode compact chrono masque la saisie pendant la course ; utilisez `Réinitialiser` pour saisir un nouveau temps cible.

## Dépannage

### Aucun son à la fin

- Vérifier que `beep.wav` se trouve bien à côté de l'application. Dans une version empaquetée, il est intégré à l'exécutable.
- Vérifier le volume système et la sortie audio.
- Si le fichier ne peut pas être lu, l'application utilise automatiquement le bip système.

### Message FFmpeg dans la console

Qt peut afficher une ligne du type :

```text
qt.multimedia.ffmpeg: Using Qt multimedia with FFmpeg version ...
```

C'est un message informatif sur le backend multimédia, pas une erreur. L'application le désactive déjà par défaut ; pour le masquer manuellement dans un autre contexte :

```powershell
$env:QT_LOGGING_RULES="qt.multimedia.ffmpeg=false"
python .\stop_watch.py
```

### Erreur d'installation de PySide6

- Vérifier la version de Python (`python --version`).
- Si la version est très récente, essayer un Python plus courant (ex. 3.12 ou 3.13) pour disposer de wheels précompilés.

## Sécurité et fiabilité

- Aucune exécution de commande shell depuis l'interface.
- Aucun usage de `eval` ou `exec`.
- Chargement audio limité au fichier local attendu (`beep.wav` du dossier de l'application).
- Validation des saisies utilisateur (`mm:ss`) et confirmation avant fermeture pendant une course.

## Exécutables précompilés

Les binaires Windows, Linux et macOS sont construits automatiquement par GitHub Actions.

- **Version publiée** : télécharger l'archive correspondant à votre système dans la section [Releases](https://github.com/CHM2026/MyStopWatch/releases) : `MyStopWatch-windows-x64.zip`, `MyStopWatch-linux-x64.zip`, `MyStopWatch-macos-x64.zip` (Intel, fonctionne aussi sur Apple Silicon via Rosetta 2) ou `MyStopWatch-macos-arm64.zip` (Apple Silicon natif, quand disponible).
- **Dernière version de développement** : onglet [Actions](https://github.com/CHM2026/MyStopWatch/actions/workflows/build.yml) → dernière exécution → artefacts `MyStopWatch-windows-latest`, `MyStopWatch-ubuntu-latest`, `MyStopWatch-macos-15-intel` ou `MyStopWatch-macos-latest`.

La version macOS Apple Silicon est optionnelle : si les runners arm64 de GitHub sont saturés, la release est publiée quand même (la version Intel fonctionne via Rosetta 2).

Aucune installation de Python n'est nécessaire : décompressez l'archive et lancez `MyStopWatch` (`MyStopWatch.exe` sous Windows).

> Les exécutables ne sont pas signés. Windows SmartScreen ou macOS Gatekeeper peuvent afficher un avertissement ; il faut alors autoriser explicitement l'application.

## Tests

La suite de tests couvre la logique (formatage, analyse des saisies), le minuteur (démarrage, pause, arrêt à l'objectif, confirmation de fermeture), l'interface (mode compact, thèmes, langues, persistance des préférences) et les traductions (même jeu de clés dans les trois langues, aucune chaîne vide). Les tests s'exécutent hors écran, sans fenêtre visible.

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Les tests forcent automatiquement la plateforme Qt `offscreen` : aucune fenêtre ne s'ouvre et aucun serveur graphique n'est requis. Pour utiliser une autre plateforme, définissez `QT_QPA_PLATFORM` avant de lancer `pytest`.

Les fichiers de préférences ne sont jamais touchés : chaque test travaille dans un dossier temporaire isolé.

## Créer l'exécutable

Le script `build.py` encapsule PyInstaller avec les bonnes options (fenêtre sans console, ressources `themes/`, `beep.wav` et `assets/icon.png` embarquées) :

```bash
pip install -r requirements-build.txt
python build.py
```

Le résultat est écrit dans `dist/` :

| Option | Résultat |
| --- | --- |
| *(aucune)* | Fichier unique `dist/MyStopWatch.exe` (Windows) ou `dist/MyStopWatch` (Linux/macOS) |
| `--onedir` | Dossier autonome, démarrage plus rapide |
| `--console` | Conserve la console pour le débogage |

L'icône de l'exécutable est choisie automatiquement selon le système : `assets/icon.ico` (Windows), `assets/icon.icns` (macOS) ou `assets/icon.png` (Linux).

L'exécutable doit être construit sur le système cible : un binaire Windows ne peut pas être produit depuis Linux, et inversement. Le workflow `.github/workflows/build.yml` s'en charge pour les trois plateformes.

## Icône

Les trois fichiers de `assets/` sont générés à partir d'un même dessin vectoriel (carré arrondi sombre, anneau et aiguilles bleus, palette du thème sombre). Pour les régénérer après une modification du dessin :

```bash
pip install pillow
python tools/make_icons.py
```

Le script produit `icon.png` (1024 px), `icon.ico` (16 à 256 px) et `icon.icns` (16 à 1024 px), ainsi qu'un aperçu `icon-preview.png` pour vérifier la lisibilité aux petites tailles.

## Contribuer

Les rapports de bugs et les propositions d'amélioration sont bienvenus via les issues GitHub. Pour une contribution :

1. Créer une branche depuis `main`.
2. Effectuer les modifications en respectant le style du projet.
3. Vérifier que l'application se lance (`python stop_watch.py`) et que les tests passent (`python -m pytest -q`).
4. Ouvrir une pull request en décrivant le changement.

## Licence

Distribué sous licence **MIT**. Voir le fichier [LICENSE](LICENSE).

Copyright © 2026 CHM2026.
