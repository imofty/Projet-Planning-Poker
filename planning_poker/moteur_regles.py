
from collections import Counter
from dataclasses import dataclass
from typing import Sequence

from .partie import RegleValidation


@dataclass(frozen=True)
class ResultatVote:
    """
    @brief represente le resultat d'une evaluation de vote.
    contient l'état de validation, l'estimation retenue et le message qui explique le resultat.
    """
    valide: bool
    estimation: int | None
    raison: str


def evaluer_vote(
    regle: RegleValidation,
    numero_tour: int,
    votes: Sequence[int],
) -> ResultatVote:
    """
    @brief Évalue les votes selon la règle choisie.

    Au premier tour, la règle d'unanimité est appliquée. Elle est obligatoire quelque soit la règle choisie.
    a partir du deuxième tour, la majorité absolue est appliquée pour permettre de valider une estimation obtenue par plus de la moitié des participants.

    @param regle la regle de validation choisie.
    @param numero_tour numéro de tour de vote.
    @param votes liste de estimations proposées par les participants.

    @return Un ResultatVote indiquant si le vote est validé, l'estimation retenue et la raison du résultat.
    @throws ValueError si les votes sont vides ou si la règle de validation est inconnue.
    @see RegleValidation
    """

    if not votes:
        raise ValueError("La liste des votes ne peut pas être vide.")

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
