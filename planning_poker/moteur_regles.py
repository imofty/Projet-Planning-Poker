"""Cartes du jeu et règles de validation d'un tour de vote."""

from collections import Counter
from dataclasses import dataclass
from typing import Sequence

from .partie import RegleValidation


## Carte jouée quand un joueur ne sait pas estimer la fonctionnalité.
CARTE_INCONNUE = "?"
## Carte jouée pour demander une pause.
CARTE_CAFE = "café"

## Jeu de cartes de référence, dans l'ordre d'affichage.
CARTES = (0, 0.5, 1, 2, 3, 5, 8, 13, 20, 40, 100, CARTE_INCONNUE, CARTE_CAFE)

_SAISIES_SPECIALES = {
    "1/2": 0.5,
    "0.5": 0.5,
    "0,5": 0.5,
    "?": CARTE_INCONNUE,
    "café": CARTE_CAFE,
    "cafe": CARTE_CAFE,
    "c": CARTE_CAFE,
}


def libelle_carte(carte: int | float | str) -> str:
    """
    @brief Donne le texte affiché pour une carte.
    @param carte valeur de la carte.
    @return "1/2" pour la demi-carte, sinon la valeur sous forme de texte.
    """
    if carte == 0.5:
        return "1/2"
    return str(carte)


def lire_carte(saisie: str) -> int | float | str | None:
    """
    @brief Convertit une saisie clavier en carte du jeu.
    @param saisie texte tapé par le joueur.
    @return la carte correspondante, ou None si la saisie ne correspond à aucune carte.
    """
    texte = saisie.strip().casefold()
    if texte in _SAISIES_SPECIALES:
        return _SAISIES_SPECIALES[texte]
    try:
        valeur = int(texte)
    except ValueError:
        return None
    return valeur if valeur in CARTES else None


def est_carte_numerique(carte: object) -> bool:
    """
    @brief Indique si une carte porte une estimation chiffrée.
    @param carte valeur à tester.
    @return True pour les cartes 0 à 100, False pour "?" et "café".
    """
    return carte in CARTES and not isinstance(carte, str)


@dataclass(frozen=True)
class ResultatVote:
    """
    @brief Représente le résultat de l'évaluation d'un tour de vote.
    Contient l'état de validation, l'estimation retenue, le message qui explique
    le résultat et l'indication d'une pause café demandée par tous les joueurs.
    """
    valide: bool
    estimation: int | float | None
    raison: str
    pause: bool = False


def evaluer_vote(
    regle: RegleValidation,
    numero_tour: int,
    votes: Sequence[int | float | str],
) -> ResultatVote:
    """
    @brief Évalue les votes d'un tour selon la règle choisie.

    Si tous les joueurs jouent la carte café, la partie est mise en pause.
    Une carte "?" ou "café" isolée empêche la validation : un nouveau tour est nécessaire.
    Au premier tour, l'unanimité est obligatoire quelle que soit la règle choisie.
    À partir du deuxième tour, la règle stricte exige toujours l'unanimité et la
    majorité absolue valide une valeur choisie par strictement plus de la moitié des joueurs.

    @param regle la règle de validation choisie.
    @param numero_tour numéro du tour de vote, à partir de 1.
    @param votes cartes révélées par les joueurs.

    @return Un ResultatVote indiquant si le vote est validé, l'estimation retenue et la raison du résultat.
    @throws ValueError si les votes sont vides ou si la règle de validation est inconnue.
    @see RegleValidation
    """

    if not votes:
        raise ValueError("La liste des votes ne peut pas être vide.")

    if all(vote == CARTE_CAFE for vote in votes):
        return ResultatVote(
            valide=False,
            estimation=None,
            raison="Tous les joueurs demandent une pause café.",
            pause=True,
        )

    if any(vote in (CARTE_INCONNUE, CARTE_CAFE) for vote in votes):
        return ResultatVote(
            valide=False,
            estimation=None,
            raison="Une carte spéciale a été jouée : discussion puis nouveau tour.",
        )

    # Au premier tour, toutes les règles exigent l'unanimité.
    if numero_tour == 1 or regle == RegleValidation.STRICTE:
        if all(vote == votes[0] for vote in votes):
            return ResultatVote(
                valide=True,
                estimation=votes[0],
                raison="Unanimité obtenue."
            )

        return ResultatVote(
            valide=False,
            estimation=None,
            raison="Les votes ne sont pas unanimes."
        )

    # À partir du deuxième tour : majorité absolue.
    if regle == RegleValidation.MAJORITE_ABSOLUE:
        occurrences = Counter(votes)

        for valeur, nombre in occurrences.items():
            if nombre > len(votes) / 2:
                return ResultatVote(
                    valide=True,
                    estimation=valeur,
                    raison="Majorité absolue obtenue."
                )

        return ResultatVote(
            valide=False,
            estimation=None,
            raison="Aucune majorité absolue."
        )

    raise ValueError("Règle de validation inconnue.")
