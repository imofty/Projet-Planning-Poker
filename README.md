# Projet CAPI - Planning Poker

[![CI](https://github.com/imofty/Projet-Planning-Poker/actions/workflows/ci.yml/badge.svg)](https://github.com/imofty/Projet-Planning-Poker/actions/workflows/ci.yml)
[![Documentation](https://github.com/imofty/Projet-Planning-Poker/actions/workflows/documentation.yml/badge.svg)](https://github.com/imofty/Projet-Planning-Poker/actions/workflows/documentation.yml)

Binôme **B3-5**, membres **A** et **B**.

Application de Planning Poker en terminal : les joueurs estiment un backlog JSON
à tour de rôle sur le même appareil, avec la règle stricte ou la majorité absolue.
Les estimations sont exportées en JSON, et une pause café sauvegarde la partie
pour la reprendre plus tard.

## Installation et lancement

Prérequis : **Python 3.10 ou plus récent**. Aucune dépendance à installer.

```sh
git clone https://github.com/imofty/Projet-Planning-Poker.git
cd Projet-Planning-Poker
python3 -m planning_poker exemples/backlog.json
```

Sous Windows, utilisez `py -3` à la place de `python3` si nécessaire.
Le chemin du backlog est facultatif : sans lui, il est demandé au moment de créer la partie.

### Interface graphique

```sh
python3 -m planning_poker --gui
```

Elle utilise Tkinter, fourni avec Python sous Windows et macOS. Sous Linux, installez
le paquet `python3-tk` si nécessaire (`sudo apt install python3-tk`). Les règles, la
sauvegarde café, la reprise et l'export sont les mêmes qu'en mode terminal.

## Tests

Depuis la racine du dépôt :

```sh
python3 -m unittest discover -s tests -v
```

## Déroulement d'une partie

1. Menu principal : `1` nouvelle partie, `2` reprendre une partie sauvegardée, `3` quitter.
2. Nouvelle partie : nombre de joueurs, pseudos (non vides, distincts sans tenir compte
   des majuscules), règle de validation, puis backlog JSON. Un fichier absent, illisible,
   invalide ou vide est signalé et un autre chemin est demandé.
3. Pour chaque fonctionnalité, chaque joueur vote à son tour. Un écran de transition
   demande aux autres joueurs de détourner les yeux ; la carte tapée n'est pas affichée
   (saisie masquée dans un terminal) et l'écran est effacé avant le joueur suivant.
4. Les cartes sont révélées ensemble. Si la fonctionnalité n'est pas validée, les auteurs
   du vote le plus bas et du plus haut sont désignés pour la discussion, puis un nouveau
   tour commence.
5. Quand tout le backlog est estimé, les résultats sont exportés dans `resultats/`.

`Ctrl+C` interrompt le programme sans sauvegarder.

### Cartes

`0`, `1/2`, `1`, `2`, `3`, `5`, `8`, `13`, `20`, `40`, `100`, `?`, `café`.
La demi-carte se saisit `1/2`, `0.5` ou `0,5` ; la carte café `café`, `cafe` ou `c`.

### Règles implémentées

Le choix se fait dans le menu de configuration (`1` ou `2`).

| Règle | Premier tour | Tours suivants |
|---|---|---|
| Stricte (`strict`) | Unanimité | Unanimité |
| Majorité absolue (`majorite_absolue`) | Unanimité | Une valeur choisie par strictement plus de la moitié des joueurs |

- Une égalité ne valide pas la fonctionnalité.
- Une carte `?` empêche la validation : discussion puis nouveau tour.
- Si **tous** les joueurs jouent `café`, la partie est sauvegardée dans `sauvegardes/`
  et l'application revient au menu.
- Une carte `café` jouée par une partie seulement des joueurs empêche la validation,
  comme `?`.

## Format des fichiers JSON

Tous les fichiers sont en UTF-8. Des exemples complets sont dans `exemples/`.
Les fichiers créés par l'application ne remplacent jamais un fichier existant :
leur nom contient le projet, la date et l'heure.

### Backlog (`exemples/backlog.json`)

```json
{
  "projet": "Bibliothèque en ligne",
  "fonctionnalites": [
    { "id": "F1", "titre": "Rechercher un livre par titre" },
    { "id": "F2", "titre": "Emprunter un livre disponible" }
  ]
}
```

- `projet` : texte non vide ; `fonctionnalites` : liste non vide.
- Chaque fonctionnalité possède un `id` et un `titre` non vides ; les identifiants sont
  uniques après retrait des espaces de bord.
- L'ordre du fichier détermine l'ordre d'estimation. Les champs supplémentaires sont
  ignorés. Un marqueur BOM est accepté.

### Sauvegarde café (`exemples/sauvegarde.json`)

Reprend les champs du backlog et ajoute la configuration et l'avancement :

```json
{
  "format": "planning-poker-sauvegarde",
  "version": 1,
  "date_sauvegarde": "2026-12-20T21:00:00",
  "projet": "Bibliothèque en ligne",
  "regle": "majorite_absolue",
  "joueurs": ["A", "B"],
  "fonctionnalites": [ { "id": "F1", "titre": "..." } ],
  "estimations": { "F1": 5 }
}
```

`estimations` associe l'identifiant d'une fonctionnalité déjà validée à sa valeur.
À la reprise, la partie continue à la première fonctionnalité sans estimation.
Une sauvegarde incohérente (règle inconnue, pseudos en double, estimation hors cartes
ou pour une fonctionnalité absente) est refusée avec un message.

### Export final (`exemples/export.json`)

```json
{
  "format": "planning-poker-resultats",
  "version": 1,
  "date_export": "2026-12-20T21:00:00",
  "projet": "Bibliothèque en ligne",
  "regle": "strict",
  "joueurs": ["A", "B"],
  "fonctionnalites": [
    { "id": "F1", "titre": "...", "estimation": 5, "carte": "5" },
    { "id": "F3", "titre": "...", "estimation": 0.5, "carte": "1/2" }
  ]
}
```

## Documentation générée

La documentation Doxygen est générée par le workflow **Documentation** à chaque push.
Elle se télécharge dans l'onglet **Actions** du dépôt : ouvrir le dernier run du workflow
**Documentation**, puis l'artifact `documentation-doxygen` (ouvrir `index.html`).

En local, si Doxygen est installé : `doxygen Doxyfile`, puis ouvrir `docs/html/index.html`.

## Repères dans le code

```text
planning_poker/
  __main__.py       point d'entrée
  console.py        menu, saisies et affichages en terminal
  gui.py            interface graphique Tkinter (--gui)
  partie.py         configuration, backlog, partie et estimations validées
  backlog.py        lecture et validation du backlog JSON
  moteur_regles.py  cartes et règles de validation d'un tour
  persistance.py    sauvegarde café, reprise et export JSON
tests/              tests unitaires
exemples/           backlog, sauvegarde café et export final
rendus/             documents R0, R1 et R2
```

Seuls `console.py` et `gui.py` gèrent l'interface. Les autres modules sont utilisables sans
terminal, notamment dans les tests.

## Choix et limites

Nous avons choisi Python pour développer une application simple à installer et à utiliser, sans dépendances externes supplémentaires.

Le code est organisé en plusieurs modules afin de séparer les règles métier, les interfaces et la gestion des fichiers.

Nous avons conservé deux interfaces : un mode terminal et une interface graphique avec Tkinter.

Les données sont stockées au format JSON pour faciliter leur lecture, leur sauvegarde et leur échange.

Le moteur de règles est séparé des interfaces, ce qui facilite les tests et la maintenance.

L'application fonctionne sur un seul appareil : le vote distant entre plusieurs appareils n'est pas implémenté.

La gestion des discussions repose sur les joueurs eux-mêmes ; aucun système de discussion intégré n'est proposé.