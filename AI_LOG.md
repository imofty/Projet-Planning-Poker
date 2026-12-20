# Journal d'utilisation de l'IA

## R1 - US-04

L'IA générative a été utilisée comme outil d'assistance pour :

- clarifier les consignes et les livrables attendus pour R1 ;
- suggérer une organisation du projet et des pistes de mise en œuvre pour US-04 ;
- aider à préparer des exemples de tests et de documentation ;
- accompagner les vérifications locales du code et la préparation de la branche Git.

Le binôme reste responsable de la sélection des propositions, de la compréhension du
code, de sa relecture et de la validation du résultat final. L'application et les tests
doivent être essayés par les deux membres avant le dépôt.

Une proposition de votes, d'arguments et d'estimations a été préparée avec l'aide de
l'IA comme support de discussion. A et B doivent la confirmer ou l'adapter ensemble
avant le dépôt ; les valeurs finales restent une décision du binôme.

**## R2 - Moteur de règles et intégration continue**

Le binôme a réalisé les travaux suivants :

- préparation de la table de décision et des critères d'acceptation ;
- rédaction des tests unitaires et implémentation du moteur de règles ;
- intégration du moteur dans le système de vote local ;
- configuration de GitHub Actions et vérification des tests ;
- rédaction du rendu R2, notamment la création des tableaux et l'amélioration de la mise en page Markdown.

L'IA générative a servi ponctuellement d'aide à la création des tableaux, à l'organisation du contenu et à l'amélioration de la présentation du document.

## Rendu final - US-05, US-06 et CI

### Cartes spéciales et votes cachés (US-05)
- **Demande** : compléter le code de production du vote local avec les cartes `1/2`, `?` et `café`, une saisie masquée et un écran de transition entre les joueurs.
- **Résultat** : à compléter par le binôme (accepté / modifié / rejeté).
- **Vérifié** : à compléter (essais de partie, tests existants).
- **Changé ou rejeté** : à compléter. Comportement d'une carte `café` isolée (traitée comme `?`) à confirmer et à documenter dans ADR-02.

### Sauvegarde café, reprise et export (US-06)
- **Demande** : générer le module `persistance.py` (sauvegarde lorsque tous les joueurs jouent `café`, reprise depuis le menu, export JSON final) et le menu principal.
- **Résultat** : à compléter par le binôme.
- **Vérifié** : à compléter (partie complète avec pause, reprise et export).
- **Changé ou rejeté** : à compléter. Les tests d'US-06 restent à écrire par le binôme.

### Configuration de la CI
- **Demande** : épingler les actions GitHub par SHA, lancer les tests sur tous les push et ajouter les badges au README.
- **Résultat** : à compléter par le binôme.
- **Vérifié** : à compléter (runs verts dans l'onglet Actions).
- **Changé ou rejeté** : à compléter.

### Interface graphique (bonus)
- **Demande** : générer une interface graphique Tkinter (`gui.py`, option `--gui`) réutilisant le moteur de règles et la persistance.
- **Résultat** : à compléter par le binôme.
- **Vérifié** : à compléter (partie complète avec l'interface).
- **Changé ou rejeté** : à compléter. La user story correspondante reste à ajouter au backlog par le binôme.
