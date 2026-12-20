"""Sauvegarde, reprise et export JSON d'une partie."""

from datetime import datetime
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

from .backlog import ErreurBacklog, backlog_depuis_donnees, lire_json
from .moteur_regles import est_carte_numerique, libelle_carte
from .partie import ConfigurationPartie, Partie, RegleValidation


## Valeur du champ "format" d'un fichier de sauvegarde.
FORMAT_SAUVEGARDE = "planning-poker-sauvegarde"
## Valeur du champ "format" d'un fichier d'export.
FORMAT_EXPORT = "planning-poker-resultats"
## Version des formats ci-dessus.
VERSION_FORMAT = 1

## Dossier par défaut des parties mises en pause.
DOSSIER_SAUVEGARDES = Path("sauvegardes")
## Dossier par défaut des résultats exportés.
DOSSIER_RESULTATS = Path("resultats")


class ErreurSauvegarde(ValueError):
    """Un fichier de sauvegarde ne peut pas être utilisé pour reprendre une partie."""


def _fonctionnalites_json(partie: Partie) -> list[dict[str, str]]:
    return [
        {"id": f.identifiant, "titre": f.titre}
        for f in partie.backlog.fonctionnalites
    ]


def _nom_fichier(partie: Partie, maintenant: datetime) -> str:
    sans_accents = (
        unicodedata.normalize("NFKD", partie.backlog.projet)
        .encode("ascii", "ignore")
        .decode("ascii")
    )
    base = re.sub(r"[^A-Za-z0-9]+", "-", sans_accents).strip("-").lower()
    return f"{base or 'partie'}-{maintenant:%Y%m%d-%H%M%S}.json"


def _ecrire_json(contenu: dict, dossier: Path, nom: str) -> Path:
    """Écrit le fichier via un fichier temporaire, sans écraser un fichier existant."""
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / nom
    numero = 2
    while chemin.exists():
        chemin = dossier / f"{Path(nom).stem}-{numero}.json"
        numero += 1

    descripteur, temporaire = tempfile.mkstemp(dir=dossier, suffix=".tmp")
    try:
        with os.fdopen(descripteur, "w", encoding="utf-8") as fichier:
            json.dump(contenu, fichier, ensure_ascii=False, indent=2)
            fichier.write("\n")
        os.replace(temporaire, chemin)
    except BaseException:
        Path(temporaire).unlink(missing_ok=True)
        raise
    return chemin


def donnees_sauvegarde(partie: Partie, maintenant: datetime | None = None) -> dict:
    """
    @brief Construit le contenu JSON d'une sauvegarde.
    @param partie partie à sauvegarder.
    @param maintenant date de sauvegarde, utile pour les tests.
    @return un dictionnaire sérialisable en JSON.
    """
    maintenant = maintenant or datetime.now()
    return {
        "format": FORMAT_SAUVEGARDE,
        "version": VERSION_FORMAT,
        "date_sauvegarde": maintenant.isoformat(timespec="seconds"),
        "projet": partie.backlog.projet,
        "regle": partie.configuration.regle.value,
        "joueurs": list(partie.configuration.pseudos),
        "fonctionnalites": _fonctionnalites_json(partie),
        "estimations": dict(partie.estimations),
    }


def sauvegarder_partie(
    partie: Partie,
    dossier: str | Path = DOSSIER_SAUVEGARDES,
    maintenant: datetime | None = None,
) -> Path:
    """
    @brief Enregistre l'état d'une partie en cours dans un nouveau fichier JSON.
    @param partie partie à sauvegarder.
    @param dossier dossier de destination, créé si besoin.
    @param maintenant date de sauvegarde, utile pour les tests.
    @return le chemin du fichier créé.
    """
    maintenant = maintenant or datetime.now()
    return _ecrire_json(
        donnees_sauvegarde(partie, maintenant),
        Path(dossier),
        _nom_fichier(partie, maintenant),
    )


def partie_depuis_donnees(contenu: object) -> Partie:
    """
    @brief Reconstruit une partie à partir du contenu d'une sauvegarde.
    @param contenu objet JSON décodé.
    @return la partie avec ses joueurs, sa règle, son backlog et ses estimations.
    @throws ErreurSauvegarde si le contenu est incomplet ou incohérent.
    """
    if not isinstance(contenu, dict) or contenu.get("format") != FORMAT_SAUVEGARDE:
        raise ErreurSauvegarde("Ce fichier n'est pas une sauvegarde de partie.")
    if contenu.get("version") != VERSION_FORMAT:
        raise ErreurSauvegarde("Version de sauvegarde non prise en charge.")

    try:
        backlog = backlog_depuis_donnees(contenu)
    except ErreurBacklog as erreur:
        raise ErreurSauvegarde(str(erreur)) from erreur

    joueurs = contenu.get("joueurs")
    if not isinstance(joueurs, list):
        raise ErreurSauvegarde("Le champ joueurs doit être une liste.")
    try:
        regle = RegleValidation(contenu.get("regle"))
        configuration = ConfigurationPartie(tuple(joueurs), regle)
    except ValueError as erreur:
        raise ErreurSauvegarde(f"Configuration invalide : {erreur}") from erreur

    estimations = contenu.get("estimations")
    if not isinstance(estimations, dict):
        raise ErreurSauvegarde("Le champ estimations doit être un objet.")
    for identifiant, valeur in estimations.items():
        if isinstance(valeur, bool) or not est_carte_numerique(valeur):
            raise ErreurSauvegarde(
                f"Estimation invalide pour {identifiant} : {valeur!r}."
            )

    try:
        return Partie(configuration, backlog, dict(estimations))
    except ValueError as erreur:
        raise ErreurSauvegarde(str(erreur)) from erreur


def charger_sauvegarde(chemin: str | Path) -> Partie:
    """
    @brief Charge un fichier de sauvegarde pour reprendre une partie.
    @param chemin chemin du fichier.
    @return la partie reconstruite.
    @throws ErreurSauvegarde si le fichier est absent, illisible ou invalide.
    """
    try:
        contenu = lire_json(chemin)
    except ErreurBacklog as erreur:
        raise ErreurSauvegarde(str(erreur)) from erreur
    return partie_depuis_donnees(contenu)


def lister_sauvegardes(dossier: str | Path = DOSSIER_SAUVEGARDES) -> list[Path]:
    """
    @brief Liste les fichiers de sauvegarde, du plus récent au plus ancien.
    @param dossier dossier à parcourir.
    @return les chemins des fichiers JSON du dossier.
    """
    dossier = Path(dossier)
    if not dossier.is_dir():
        return []
    return sorted(dossier.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)


def donnees_export(partie: Partie, maintenant: datetime | None = None) -> dict:
    """
    @brief Construit le contenu JSON des résultats d'une partie terminée.
    @param partie partie dont toutes les fonctionnalités sont estimées.
    @param maintenant date de l'export, utile pour les tests.
    @return un dictionnaire sérialisable en JSON.
    @throws ValueError si une fonctionnalité n'a pas d'estimation.
    """
    if not partie.est_terminee:
        raise ValueError("Toutes les fonctionnalités doivent être estimées avant l'export.")
    maintenant = maintenant or datetime.now()
    return {
        "format": FORMAT_EXPORT,
        "version": VERSION_FORMAT,
        "date_export": maintenant.isoformat(timespec="seconds"),
        "projet": partie.backlog.projet,
        "regle": partie.configuration.regle.value,
        "joueurs": list(partie.configuration.pseudos),
        "fonctionnalites": [
            {
                "id": f.identifiant,
                "titre": f.titre,
                "estimation": partie.estimations[f.identifiant],
                "carte": libelle_carte(partie.estimations[f.identifiant]),
            }
            for f in partie.backlog.fonctionnalites
        ],
    }


def exporter_resultats(
    partie: Partie,
    dossier: str | Path = DOSSIER_RESULTATS,
    maintenant: datetime | None = None,
) -> Path:
    """
    @brief Exporte les estimations finales dans un nouveau fichier JSON.
    @param partie partie terminée.
    @param dossier dossier de destination, créé si besoin.
    @param maintenant date de l'export, utile pour les tests.
    @return le chemin du fichier créé.
    """
    maintenant = maintenant or datetime.now()
    return _ecrire_json(
        donnees_export(partie, maintenant),
        Path(dossier),
        _nom_fichier(partie, maintenant),
    )
