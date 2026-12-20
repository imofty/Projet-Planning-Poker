"""Données et validation d'une partie, indépendantes de la console."""

from dataclasses import dataclass, field
from enum import Enum


class RegleValidation(str, Enum):
    STRICTE = "strict"
    MAJORITE_ABSOLUE = "majorite_absolue"


@dataclass(frozen=True)
class ConfigurationPartie:
    """
    @brief stocke la configuration d'une partie.
    contient les pseudos des joueurs et la règle de validation choisie.
    """
    pseudos: tuple[str, ...]
    regle: RegleValidation

    def __post_init__(self) -> None:
        if not self.pseudos:
            raise ValueError("La partie doit comporter au moins un joueur.")
        if any(not isinstance(pseudo, str) or not pseudo.strip() for pseudo in self.pseudos):
            raise ValueError("Chaque joueur doit avoir un pseudo non vide.")
        pseudos = tuple(pseudo.strip() for pseudo in self.pseudos)
        if len({pseudo.casefold() for pseudo in pseudos}) != len(pseudos):
            raise ValueError("Les pseudos doivent être distincts, même sans tenir compte des majuscules.")
        if not isinstance(self.regle, RegleValidation):
            raise ValueError("La règle de validation est inconnue.")
        object.__setattr__(self, "pseudos", pseudos)


@dataclass(frozen=True)
class Fonctionnalite:
    identifiant: str
    titre: str


@dataclass(frozen=True)
class Backlog:
    projet: str
    fonctionnalites: tuple[Fonctionnalite, ...]


@dataclass
class Partie:
    """
    @brief Représente une session de planning poker.
    Regroupe la configuration, le backlog à estimer et les estimations déjà validées,
    indexées par identifiant de fonctionnalité.
    """
    configuration: ConfigurationPartie
    backlog: Backlog
    estimations: dict[str, int | float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        identifiants = {f.identifiant for f in self.backlog.fonctionnalites}
        inconnus = set(self.estimations) - identifiants
        if inconnus:
            raise ValueError(
                "Estimations pour des fonctionnalités absentes du backlog : "
                + ", ".join(sorted(inconnus))
            )

    @property
    def fonctionnalite_courante(self) -> Fonctionnalite | None:
        """
        @brief Première fonctionnalité du backlog qui n'a pas encore d'estimation.
        @return la fonctionnalité à estimer, ou None si toutes sont estimées.
        """
        for fonctionnalite in self.backlog.fonctionnalites:
            if fonctionnalite.identifiant not in self.estimations:
                return fonctionnalite
        return None

    @property
    def est_terminee(self) -> bool:
        """@brief Indique si toutes les fonctionnalités ont une estimation validée."""
        return self.fonctionnalite_courante is None

    def valider_estimation(self, identifiant: str, estimation: int | float) -> None:
        """
        @brief Enregistre l'estimation validée d'une fonctionnalité.
        @param identifiant identifiant de la fonctionnalité estimée.
        @param estimation valeur retenue par le moteur de règles.
        @throws ValueError si la fonctionnalité n'existe pas ou est déjà estimée.
        """
        if identifiant not in {f.identifiant for f in self.backlog.fonctionnalites}:
            raise ValueError(f"Fonctionnalité inconnue : {identifiant}")
        if identifiant in self.estimations:
            raise ValueError(f"La fonctionnalité {identifiant} est déjà estimée.")
        self.estimations[identifiant] = estimation
