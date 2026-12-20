"""Menu, configuration, votes et affichage de la partie locale."""

import argparse
from getpass import getpass
from pathlib import Path
import sys

from .backlog import ErreurBacklog, charger_backlog
from .moteur_regles import (
    CARTES,
    est_carte_numerique,
    evaluer_vote,
    libelle_carte,
    lire_carte,
)
from .partie import ConfigurationPartie, Fonctionnalite, Partie, RegleValidation
from .persistance import (
    ErreurSauvegarde,
    charger_sauvegarde,
    exporter_resultats,
    lister_sauvegardes,
    sauvegarder_partie,
)


def _effacer_ecran() -> None:
    """Masque le vote précédent avant de passer l'appareil au joueur suivant."""
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)
    else:
        print("\n" * 3)


def _saisir_carte_cachee(invite: str) -> str:
    """Lit une carte sans l'afficher lorsque le terminal le permet."""
    if sys.stdin.isatty():
        return getpass(invite)
    return input(invite)


def _saisir_configuration() -> ConfigurationPartie:
    while True:
        try:
            nombre = int(input("Nombre de joueurs : "))
            if nombre >= 1:
                break
        except ValueError:
            pass
        print("Saisissez un entier supérieur ou égal à 1.")

    pseudos: list[str] = []
    while len(pseudos) < nombre:
        pseudo = input(f"Pseudo du joueur {len(pseudos) + 1} : ").strip()
        if not pseudo:
            print("Le pseudo ne peut pas être vide.")
        elif pseudo.casefold() in {nom.casefold() for nom in pseudos}:
            print("Ce pseudo est déjà utilisé.")
        else:
            pseudos.append(pseudo)

    print("Règle : 1 = stricte ; 2 = majorité absolue")
    choix_regles = {
        "1": RegleValidation.STRICTE,
        "2": RegleValidation.MAJORITE_ABSOLUE,
    }

    while True:
        choix = input("Choix de la règle [1/2] : ").strip()
        if choix in choix_regles:
            return ConfigurationPartie(tuple(pseudos), choix_regles[choix])
        print("Saisissez 1 ou 2.")


def _saisir_backlog(chemin: str | None):
    while True:
        if chemin is None:
            chemin = input("Chemin du backlog JSON : ").strip()
            if not chemin:
                print("Indiquez le chemin d'un fichier JSON.")
                chemin = None
                continue
        try:
            return charger_backlog(chemin)
        except ErreurBacklog as erreur:
            print(f"Erreur : {erreur}")
            chemin = None


def _saisir_votes(pseudos: tuple[str, ...]) -> list[int | float | str]:
    """Chaque joueur vote à son tour ; les cartes restent cachées jusqu'à la révélation."""
    votes = []
    cartes = ", ".join(libelle_carte(carte) for carte in CARTES)

    for pseudo in pseudos:
        input(f"\nAu tour de {pseudo}. Les autres joueurs détournent les yeux. "
              "Appuyez sur Entrée...")
        print(f"Cartes disponibles : {cartes}")
        while True:
            carte = lire_carte(_saisir_carte_cachee(f"{pseudo}, votre carte (cachée) : "))
            if carte is not None:
                votes.append(carte)
                break
            print("Carte invalide. Choisissez une carte disponible.")
        _effacer_ecran()
        print(f"Vote de {pseudo} enregistré.")

    return votes


def _annoncer_discussion(
    pseudos: tuple[str, ...],
    votes: list[int | float | str],
) -> None:
    numeriques = [(p, v) for p, v in zip(pseudos, votes) if est_carte_numerique(v)]
    if len(numeriques) >= 2:
        plus_bas = min(v for _, v in numeriques)
        plus_haut = max(v for _, v in numeriques)
        if plus_bas != plus_haut:
            bas = ", ".join(p for p, v in numeriques if v == plus_bas)
            haut = ", ".join(p for p, v in numeriques if v == plus_haut)
            print(f"Vote le plus bas ({libelle_carte(plus_bas)}) : {bas}. "
                  f"Vote le plus haut ({libelle_carte(plus_haut)}) : {haut}.")
            print("Ces joueurs expliquent leur choix.")
    input("Discutez, puis appuyez sur Entrée pour lancer un nouveau tour...")


def _jouer_fonctionnalite(
    fonctionnalite: Fonctionnalite,
    configuration: ConfigurationPartie,
) -> int | float | None:
    """
    Fait voter les joueurs jusqu'à validation.
    Retourne l'estimation validée, ou None si tous les joueurs demandent une pause café.
    """
    numero_tour = 1
    print(f"\nFonctionnalité : {fonctionnalite.identifiant} - {fonctionnalite.titre}")

    while True:
        print(f"\n--- Tour {numero_tour} ---")
        votes = _saisir_votes(configuration.pseudos)

        print("\nRévélation des votes :")
        for pseudo, vote in zip(configuration.pseudos, votes):
            print(f"{pseudo} : {libelle_carte(vote)}")

        resultat = evaluer_vote(configuration.regle, numero_tour, votes)
        print(f"\nRésultat : {resultat.raison}")

        if resultat.pause:
            return None
        if resultat.valide:
            print("Fonctionnalité validée avec l'estimation : "
                  f"{libelle_carte(resultat.estimation)}")
            return resultat.estimation

        _annoncer_discussion(configuration.pseudos, votes)
        numero_tour += 1


def jouer_partie(partie: Partie) -> None:
    """Fait estimer les fonctionnalités restantes, puis exporte ou sauvegarde la partie."""
    configuration = partie.configuration
    print(f"\nProjet : {partie.backlog.projet}")
    print(f"Joueurs ({len(configuration.pseudos)}) : {', '.join(configuration.pseudos)}")
    print(f"Règle sélectionnée : {configuration.regle.value}")
    total = len(partie.backlog.fonctionnalites)

    while (fonctionnalite := partie.fonctionnalite_courante) is not None:
        print(f"\nProgression : {len(partie.estimations)}/{total} fonctionnalité(s) estimée(s)")
        estimation = _jouer_fonctionnalite(fonctionnalite, configuration)
        if estimation is None:
            chemin = sauvegarder_partie(partie)
            print(f"Pause café : partie sauvegardée dans {chemin}")
            input("Appuyez sur Entrée pour revenir au menu principal...")
            return
        partie.valider_estimation(fonctionnalite.identifiant, estimation)

    print("\nToutes les fonctionnalités ont été estimées.")
    for f in partie.backlog.fonctionnalites:
        print(f"  {f.identifiant} : {libelle_carte(partie.estimations[f.identifiant])}")
    chemin = exporter_resultats(partie)
    print(f"Résultats exportés dans {chemin}")


def _choisir_sauvegarde() -> Partie | None:
    sauvegardes = lister_sauvegardes()
    if sauvegardes:
        print("\nSauvegardes disponibles :")
        for numero, chemin in enumerate(sauvegardes, start=1):
            print(f"  {numero}. {chemin}")
    else:
        print("\nAucune sauvegarde dans le dossier sauvegardes/.")

    while True:
        choix = input("Numéro ou chemin de la sauvegarde (Entrée pour annuler) : ").strip()
        if not choix:
            return None
        if choix.isdigit() and 1 <= int(choix) <= len(sauvegardes):
            chemin = sauvegardes[int(choix) - 1]
        else:
            chemin = Path(choix)
        try:
            return charger_sauvegarde(chemin)
        except ErreurSauvegarde as erreur:
            print(f"Erreur : {erreur}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="CAPI - partie locale de Planning Poker."
    )
    parser.add_argument("backlog", nargs="?", help="Chemin du backlog JSON.")
    parser.add_argument("--gui", action="store_true",
                        help="Ouvrir l'interface graphique au lieu du terminal.")
    arguments = parser.parse_args()
    chemin_backlog = arguments.backlog

    if arguments.gui:
        try:
            from .gui import lancer
        except ImportError:
            print("Tkinter n'est pas disponible : installez-le (paquet python3-tk sous Linux) "
                  "ou lancez la version terminal sans --gui.")
            return 1
        return lancer(chemin_backlog)

    try:
        while True:
            print("\n=== Planning Poker ===")
            print("1. Nouvelle partie")
            print("2. Reprendre une partie sauvegardée")
            print("3. Quitter")
            choix = input("Votre choix [1/2/3] : ").strip()

            if choix == "1":
                configuration = _saisir_configuration()
                backlog = _saisir_backlog(chemin_backlog)
                chemin_backlog = None
                jouer_partie(Partie(configuration, backlog))
            elif choix == "2":
                partie = _choisir_sauvegarde()
                if partie is not None:
                    jouer_partie(partie)
            elif choix == "3":
                return 0
            else:
                print("Saisissez 1, 2 ou 3.")

    except EOFError:
        print("\nSaisie interrompue.")
        return 1
    except KeyboardInterrupt:
        print("\nPartie interrompue.")
        return 130
