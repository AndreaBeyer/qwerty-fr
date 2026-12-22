# QWERTY-FR · Custom layout

[Français](#français) · [English](#english) · Downloads / Téléchargements: Releases

## Français

Dérivé de [qwerty-fr](https://github.com/qwerty-fr/qwerty-fr), avec des ajustements pour écrire en français sur un clavier QWERTY tout en gardant les raccourcis et les symboles de programmation habituels.

| AltGr (⌥ sur Mac) + touche | Minuscule | Majuscule (avec Maj) |
|---|---|---|
| W | è | È |
| E | é | É |
| R | ê | Ê |
| Y | û | Û |
| U | ù | Ù |
| Q | â | Â |
| I | î | Î |
| O | ô | Ô |
| 8 | ì | Ì |
| 9 | ò | Ò |
| A | à | À |
| C | ç | Ç |
| P | œ | Œ |
| S | æ | Æ |
| D | ë | Ë |
| J | ü | Ü |
| K | ï | Ï |
| H | ÿ | Ÿ |
| Z | ä | Ä |
| L | ö | Ö |

L'arobase `@` reste accessible avec **Maj + 2** ; la touche en haut à gauche conserve l'accent grave `` ` `` et `~` avec Maj. AltGr + 3 donne ®.

Autres raccourcis utiles : **AltGr + [** → « ; **AltGr + ]** → » ; **AltGr + Espace** → espace insécable ; **AltGr + Maj + Espace** → espace fine insécable. Les raccourcis de lettres du tableau incluent les accents usuels, pas uniquement les modifications personnalisées.

### Linux (Debian, Ubuntu et GNOME/Wayland)

1. Télécharger puis extraire `QWERTY-FR-Linux.zip` depuis les releases.
2. Ouvrir un terminal dans le dossier extrait et lancer `python3 install-user.py` (Python 3 requis). Aucun `sudo` nécessaire.
3. Dans **Paramètres → Clavier → Sources de saisie**, ajouter **QWERTY-FR** (français). Si nécessaire, fermer puis rouvrir la session pour que GNOME découvre la disposition.
4. Basculer avec **Super + Espace**. Conserver une autre disposition comme solution de secours.

Pour une mise à jour depuis la version 1.1.0, ajouter la nouvelle source avant de retirer l’ancienne.

**Facultatif (Vocalinux / IBus sous GNOME)** : si la dictée reconnaît la voix mais ne peut pas insérer le texte avec ce clavier, lancer `python3 install-ibus.py` après l’installation du clavier (IBus et `python3-gi` nécessaires). Fermer puis rouvrir la session. Le script ajoute uniquement un moteur IBus utilisateur, sans changement du clavier sélectionné ni des réglages Vocalinux.

Le script installe la disposition dans `~/.config/xkb/` (ou `$XDG_CONFIG_HOME/xkb/`) et ne modifie pas les fichiers système. Testé sur Debian 13/GNOME. Les touches mortes utilisent les compositions Linux natives ; les touches mortes mathématiques personnalisées de Windows/macOS ne sont pas toutes disponibles sous Linux.

### Windows (x86-64 et x86)

1. Télécharger puis extraire **`QWERTY-FR-Windows.zip`** depuis les releases.
2. Exécuter `setup.exe` et suivre l’assistant d’installation (droits administrateur requis). Aucun logiciel supplémentaire n'est nécessaire.
3. Choisir **QWERTY-FR** dans les options de langue et de clavier de Windows, puis basculer avec **Win + Espace**. Fermer puis rouvrir la session si nécessaire.

Si une ancienne version est déjà installée, la désinstaller depuis les applications Windows avant d’installer la nouvelle. Le fichier source KLC est également fourni pour les développeurs. L’installateur n’est pas signé avec un certificat de signature de code ; ne pas désactiver les protections de Windows. ARM64 non pris en charge.

### macOS

1. Télécharger puis extraire `QWERTY-FR-macOS.zip`.
2. Dans Finder, choisir **Aller → Aller au dossier…**, saisir `~/Library/Keyboard Layouts/` (créer le dossier si nécessaire), puis y copier `qwerty-fr.bundle` en entier.
3. Fermer puis rouvrir la session si nécessaire. Dans **Réglages Système → Clavier → Saisie de texte → Modifier**, ajouter la nouvelle source de saisie `qwerty-fr` et la sélectionner dans le menu de saisie.
4. Utiliser **Option (⌥)** pour les accents et Option + Maj pour les majuscules.

Le bundle a été vérifié par des tests de ses tables ANSI/ISO ; il n'a pas été testé sur un Mac physique.

## English

A fork of [qwerty-fr](https://github.com/qwerty-fr/qwerty-fr), customized for typing French on QWERTY without giving up the familiar programming symbols. Use AltGr (Option on macOS) for the accents in the table above, and add Shift for uppercase. `@` is still Shift+2; the top-left key is backtick/tilde. AltGr + [ and ] produce French guillemets; AltGr + Space produces a non-breaking space, and adding Shift produces a narrow non-breaking space.

### Linux (Debian, Ubuntu, GNOME/Wayland)

1. Download and extract `QWERTY-FR-Linux.zip` from Releases.
2. Open a terminal in the extracted folder and run `python3 install-user.py` (Python 3 required; no sudo).
3. Open **Settings → Keyboard → Input Sources**, add **QWERTY-FR** under French. Log out and back in if needed to refresh the list.
4. Switch with **Super + Space** and keep your previous input source as a fallback.

When upgrading from 1.1.0, add the new input source before removing the old one.

**Optional (Vocalinux / IBus on GNOME)**: if dictation recognizes speech but cannot insert text, run `python3 install-ibus.py` after installing the layout (requires IBus and `python3-gi`). Log out and back in. The script registers a user-specific IBus engine without changing the selected layout or Vocalinux settings.

The script installs only in `~/.config/xkb/` (or `$XDG_CONFIG_HOME/xkb/`). Tested on Debian 13/GNOME. Linux uses native dead-key composition; not all custom Windows/macOS mathematical dead keys are available.

### Windows (x86-64 and x86)

1. Download and extract **`QWERTY-FR-Windows.zip`** from Releases.
2. Run `setup.exe` and follow the installer (administrator rights required). No additional software is needed.
3. Select **QWERTY-FR** in Windows language/keyboard settings and switch with **Win + Space**. Log out and back in if needed.

If you have an older version, uninstall it from Windows Apps before installing the new one. The KLC source remains available for developers. The installer is not code-signed; do not disable Windows security protections. ARM64 is not supported.

### macOS

1. Download and extract `QWERTY-FR-macOS.zip`.
2. In Finder, choose **Go → Go to Folder…**, open `~/Library/Keyboard Layouts/` (create it if necessary) and copy the entire `qwerty-fr.bundle` there.
3. Log out and back in if needed. Open **System Settings → Keyboard → Text Input → Edit**, add `qwerty-fr` and select it from the input menu.
4. Use **Option (⌥)** for accents and Option + Shift for uppercase.

The bundle is validated with ANSI/ISO mapping tests, but has not been tested on a physical Mac.

## License / Licence

MIT. Original project and credits: [qwerty-fr/qwerty-fr](https://github.com/qwerty-fr/qwerty-fr). See [LICENSE](LICENSE).
