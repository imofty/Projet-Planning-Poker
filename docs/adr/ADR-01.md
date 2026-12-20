# ADR-01 — Choix du langage et organisation du code

- **Statut :** Accepté
- **Date :** 20/12/2026
- **Décision :** Utiliser Python et organiser l'application en modules séparés au sein du package `planning_poker`.

## 1. Contexte

Le projet consiste à développer une application de Planning Poker permettant de configurer une partie, charger un backlog, organiser les votes, appliquer des règles de validation et conserver les résultats.

Il fallait choisir un langage adapté au développement de l'application et une organisation permettant de séparer les différentes responsabilités du programme.

## 2. Décision

Nous avons choisi Python pour développer l'application.

Le code est organisé dans le package `planning_poker`, avec plusieurs modules ayant chacun un rôle précis :

- `backlog.py` : chargement et gestion du backlog.
- `partie.py` : configuration et état de la partie.
- `moteur_regles.py` : application des règles de validation des votes.
- `console.py` : interactions avec l'utilisateur en mode console.
- `gui.py` : interface graphique.
- `persistance.py` : sauvegarde et récupération des données.
- `__main__.py` : point d'entrée de l'application.

Cette organisation permet de distinguer la logique métier des interactions avec l'utilisateur et de la gestion des fichiers.

## 3. Alternatives envisagées

- **Un programme regroupé dans un seul fichier :** plus rapide à démarrer, mais difficile à maintenir et à tester lorsque les fonctionnalités deviennent nombreuses.
- **Une architecture composée de modules séparés :** demande un peu plus d'organisation au départ, mais facilite les modifications et les tests.
- **Un autre langage de programmation :** aurait nécessité de changer d'environnement et d'organisation de développement.

## 4. Conséquences

**Avantages :**

- Le code est réparti selon les responsabilités de chaque module.
- Le moteur de règles peut être testé indépendamment de l'interface.
- Les évolutions de l'interface ne nécessitent pas de réécrire toute la logique métier.
- La structure facilite la lecture et la maintenance du projet.

**Inconvénients :**

- Il faut gérer les imports et les relations entre les différents modules.
- Une modification peut parfois nécessiter des changements dans plusieurs fichiers.

## 5. Justification

Ce choix répond au besoin de développer une application comportant plusieurs fonctionnalités indépendantes, tout en conservant une structure compréhensible pour les membres du binôme. La séparation entre le moteur de règles, les données et les interfaces facilite également les tests unitaires.

