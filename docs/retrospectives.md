# Rétrospectives

Binôme **B3-5** (membres **A** et **B**).

## Séance 3

### Ce qui a bien fonctionné

- La répartition du travail a permis d'avancer sur plusieurs fonctionnalités du Planning Poker.
- La séparation entre la logique métier et l'interface a facilité le développement et les tests.
- Les échanges au sein du binôme ont permis de résoudre les difficultés techniques rencontrées.
- Les tests unitaires ont aidé à vérifier le comportement du moteur de règles.

### Ce qui a posé problème

- Certaines fonctionnalités étaient plus complexes que prévu, notamment la gestion des votes et de la sauvegarde.
- Des problèmes d'intégration sont apparus entre les différents modules.
- La documentation et le suivi des modifications n'ont pas toujours été réalisés au même rythme que le développement.

### Actions décidées

| Action | Responsable | Suivi en séance 4 |
|---|---|---|
| Tester chaque fonctionnalité avant son intégration dans l'application complète. | Les deux membres | Menée : les tests ont été exécutés pour vérifier les fonctionnalités développées. |
| Mieux répartir le temps entre développement, tests et documentation. | Les deux membres | Partiellement menée : les fonctionnalités principales ont été terminées, mais certains documents sont restés à compléter. |

## Séance 4 (rétrospective finale)

### Suivi des actions de la séance 3

La première action a été suivie avec la mise en place et l'exécution de tests unitaires. Cela a permis de vérifier le moteur de règles et les autres fonctionnalités avant la livraison.

La deuxième action a été partiellement respectée. Le développement a bien avancé, notamment avec l'ajout de l'interface graphique, de la sauvegarde, de la reprise et de l'export. Cependant, la documentation et les livrables écrits ont nécessité davantage de temps en fin de projet.

### Ce qui a bien fonctionné

- L'application a évolué progressivement, depuis la configuration de la partie jusqu'à la gestion complète des votes.
- La séparation des modules a facilité l'ajout de nouvelles fonctionnalités.
- Les tests automatisés et l'intégration continue ont permis de vérifier le fonctionnement du projet.
- La génération automatique de la documentation avec Doxygen a été intégrée au pipeline GitHub Actions.
- Le travail en binôme a permis de partager les tâches et de résoudre les problèmes rencontrés.

### Ce qui a posé problème

- L'estimation initiale de certaines fonctionnalités était insuffisante par rapport à leur complexité réelle.
- L'intégration de l'interface graphique avec la logique existante a demandé des ajustements.
- La documentation technique et les documents de suivi ont été repoussés vers la fin du projet.
- Certaines incohérences entre les critères d'acceptation et les documents des différentes séances ont compliqué le suivi.

### Ce que nous ferions différemment

- Prévoir du temps dédié à la documentation dès le début de chaque sprint.
- Définir plus précisément les critères d'acceptation avant de commencer le développement.
- Tester régulièrement l'application complète sur les deux environnements de travail.
- Intégrer les fonctionnalités progressivement plutôt que d'attendre la fin pour vérifier leur compatibilité.
- Mettre à jour le backlog et les documents de suivi à chaque évolution importante du projet.