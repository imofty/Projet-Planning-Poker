# ADR-02 — Définition des règles de validation des votes

- **Statut :** Accepté
- **Date :** 20/12/2026
- **Décision :** Appliquer une unanimité obligatoire au premier tour, puis utiliser la règle de validation choisie pour les tours suivants.

## 1. Contexte

L'application doit permettre de choisir entre deux règles de validation :

- La règle stricte : tous les joueurs doivent donner la même estimation.
- La majorité absolue : une estimation est validée lorsqu'elle obtient strictement plus de 50 % des votes.

Une difficulté concernait le premier tour : il fallait garantir que toutes les estimations initiales soient prises en compte avant d'appliquer la règle choisie.

Il fallait également préciser le traitement des égalités et éviter de considérer une égalité à 50 % comme une majorité absolue.

## 2. Décision

Nous avons décidé d'imposer l'unanimité au premier tour, quelle que soit la règle sélectionnée.

À partir du deuxième tour :
- En règle stricte, tous les votes doivent être identiques.
- En majorité absolue, une valeur doit obtenir strictement plus de la moitié des votes.

Si aucune condition n'est satisfaite, le vote n'est pas validé et les joueurs doivent effectuer un nouveau tour.

## 3. Table de décision

| Condition | Règle stricte | Majorité absolue |
|---|---|---|
| Premier tour avec unanimité | Validation | Validation |
| Premier tour sans unanimité | Nouveau tour | Nouveau tour |
| Tour suivant avec unanimité | Validation | Validation |
| Tour suivant avec plus de 50 % pour une même valeur, sans unanimité | Nouveau tour | Validation |
| Tour suivant sans majorité absolue | Nouveau tour | Nouveau tour |
| Tour suivant avec exactement 50 % pour une même valeur | Nouveau tour | Nouveau tour |

## 4. Exemples

Avec trois joueurs donnant les votes `5, 5, 8` :

| Situation | Résultat |
|---|---|
| Premier tour, règle stricte | Nouveau tour |
| Premier tour, majorité absolue | Nouveau tour |
| Deuxième tour, règle stricte | Nouveau tour |
| Deuxième tour, majorité absolue | Validation à 5 |

Avec quatre joueurs donnant les votes `5, 5, 8, 8`, aucune valeur n'obtient strictement plus de 50 % des votes. La majorité absolue n'est donc pas atteinte.

## 5. Justification

Cette décision garantit que le premier tour permet à chaque joueur d'exprimer son estimation initiale sans qu'une majorité puisse directement imposer une valeur.

La majorité absolue permet ensuite d'éviter de recommencer les votes lorsqu'une estimation rassemble plus de la moitié des joueurs.

Le seuil strictement supérieur à 50 % évite de considérer une égalité comme une majorité.

## 6. Conséquences

**Avantages :**
- Les règles sont définies de manière précise et vérifiable.
- Le premier tour est traité de la même façon pour les deux modes.
- Les égalités et les cas limites sont explicitement pris en compte.
- Les résultats peuvent être vérifiés à l'aide de tests unitaires.

**Inconvénients :**
- Le numéro du tour doit être conservé pour appliquer la bonne règle.
- Le premier tour peut nécessiter un nouveau vote même lorsqu'une majorité absolue existe déjà.

## 7. Mise en œuvre

Les règles sont regroupées dans le module `moteur_regles.py`. La règle choisie est représentée dans la configuration de la partie et le moteur retourne un résultat indiquant si le vote est validé, l'estimation retenue et la raison du résultat.

Cette décision correspond aux besoins décrits dans US-01, US-02 et US-03, ainsi qu'aux critères d'acceptation présentés dans R1.