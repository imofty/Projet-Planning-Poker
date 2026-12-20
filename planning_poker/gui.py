"""Interface graphique Tkinter de la partie locale."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .backlog import ErreurBacklog, charger_backlog
from .moteur_regles import CARTES, est_carte_numerique, evaluer_vote, libelle_carte
from .partie import ConfigurationPartie, Partie, RegleValidation
from .persistance import (
    DOSSIER_SAUVEGARDES,
    ErreurSauvegarde,
    charger_sauvegarde,
    exporter_resultats,
    sauvegarder_partie,
)


TITRE = "Planning Poker"
POLICE_TITRE = ("TkDefaultFont", 16, "bold")
POLICE_TEXTE = ("TkDefaultFont", 12)
POLICE_CARTE = ("TkDefaultFont", 14, "bold")


class Application(tk.Tk):
    """
    @brief Fenêtre principale : menu, configuration, tours de vote et résultats.
    Toute la logique de jeu est déléguée aux modules partie, moteur_regles et persistance.
    """

    def __init__(self, chemin_backlog: str | None = None) -> None:
        super().__init__()
        self.title(TITRE)
        self.geometry("760x540")
        self.minsize(600, 460)
        self.chemin_backlog = chemin_backlog
        self.partie: Partie | None = None
        self.numero_tour = 1
        self.votes: list = []
        self.cadre: ttk.Frame | None = None
        self.afficher_menu()

    # --- Outils d'affichage -------------------------------------------------

    def _nouveau_cadre(self) -> ttk.Frame:
        if self.cadre is not None:
            self.cadre.destroy()
        self.cadre = ttk.Frame(self, padding=24)
        self.cadre.pack(fill="both", expand=True)
        return self.cadre

    def _titre(self, parent, texte: str) -> None:
        ttk.Label(parent, text=texte, font=POLICE_TITRE).pack(pady=(0, 16))

    def _texte(self, parent, texte: str, **options) -> ttk.Label:
        label = ttk.Label(parent, text=texte, font=POLICE_TEXTE, wraplength=640,
                          justify="center", **options)
        label.pack(pady=4)
        return label

    # --- Menu principal -----------------------------------------------------

    def afficher_menu(self) -> None:
        cadre = self._nouveau_cadre()
        self._titre(cadre, TITRE)
        for texte, action in (
            ("Nouvelle partie", self.afficher_configuration),
            ("Reprendre une partie sauvegardée", self.reprendre_partie),
            ("Quitter", self.destroy),
        ):
            ttk.Button(cadre, text=texte, command=action, width=34).pack(pady=6)

    # --- Configuration ------------------------------------------------------

    def afficher_configuration(self) -> None:
        cadre = self._nouveau_cadre()
        self._titre(cadre, "Nouvelle partie")

        formulaire = ttk.Frame(cadre)
        formulaire.pack()

        ttk.Label(formulaire, text="Nombre de joueurs :").grid(row=0, column=0, sticky="e", pady=4)
        self.nombre = tk.IntVar(value=2)
        ttk.Spinbox(formulaire, from_=1, to=12, textvariable=self.nombre, width=5,
                    command=self._maj_champs_pseudos).grid(row=0, column=1, sticky="w")

        self.cadre_pseudos = ttk.Frame(formulaire)
        self.cadre_pseudos.grid(row=1, column=0, columnspan=3, pady=8)
        self.champs_pseudos: list[ttk.Entry] = []
        self._maj_champs_pseudos()

        ttk.Label(formulaire, text="Règle :").grid(row=2, column=0, sticky="e", pady=4)
        self.regle = tk.StringVar(value=RegleValidation.STRICTE.value)
        cadre_regles = ttk.Frame(formulaire)
        cadre_regles.grid(row=2, column=1, columnspan=2, sticky="w")
        ttk.Radiobutton(cadre_regles, text="Stricte", value=RegleValidation.STRICTE.value,
                        variable=self.regle).pack(side="left")
        ttk.Radiobutton(cadre_regles, text="Majorité absolue",
                        value=RegleValidation.MAJORITE_ABSOLUE.value,
                        variable=self.regle).pack(side="left", padx=8)

        ttk.Label(formulaire, text="Backlog JSON :").grid(row=3, column=0, sticky="e", pady=4)
        self.chemin = tk.StringVar(value=self.chemin_backlog or "exemples/backlog.json")
        ttk.Entry(formulaire, textvariable=self.chemin, width=36).grid(row=3, column=1)
        ttk.Button(formulaire, text="Parcourir…", command=self._choisir_backlog).grid(
            row=3, column=2, padx=4)

        boutons = ttk.Frame(cadre)
        boutons.pack(pady=16)
        ttk.Button(boutons, text="Retour", command=self.afficher_menu).pack(side="left", padx=6)
        ttk.Button(boutons, text="Commencer", command=self._valider_configuration).pack(
            side="left", padx=6)

    def _maj_champs_pseudos(self) -> None:
        try:
            nombre = max(1, min(12, int(self.nombre.get())))
        except (tk.TclError, ValueError):
            return
        anciens = [champ.get() for champ in self.champs_pseudos]
        for enfant in self.cadre_pseudos.winfo_children():
            enfant.destroy()
        self.champs_pseudos = []
        for index in range(nombre):
            ttk.Label(self.cadre_pseudos, text=f"Pseudo du joueur {index + 1} :").grid(
                row=index, column=0, sticky="e", pady=2)
            champ = ttk.Entry(self.cadre_pseudos, width=24)
            champ.grid(row=index, column=1, padx=4)
            if index < len(anciens):
                champ.insert(0, anciens[index])
            self.champs_pseudos.append(champ)

    def _choisir_backlog(self) -> None:
        chemin = filedialog.askopenfilename(
            title="Choisir un backlog", filetypes=[("JSON", "*.json"), ("Tous", "*.*")])
        if chemin:
            self.chemin.set(chemin)

    def _valider_configuration(self) -> None:
        self._maj_champs_pseudos()
        pseudos = tuple(champ.get() for champ in self.champs_pseudos)
        try:
            configuration = ConfigurationPartie(pseudos, RegleValidation(self.regle.get()))
        except ValueError as erreur:
            messagebox.showerror(TITRE, str(erreur), parent=self)
            return
        try:
            backlog = charger_backlog(self.chemin.get().strip())
        except ErreurBacklog as erreur:
            messagebox.showerror(TITRE, str(erreur), parent=self)
            return
        self.chemin_backlog = None
        self.commencer(Partie(configuration, backlog))

    def reprendre_partie(self) -> None:
        dossier = DOSSIER_SAUVEGARDES if DOSSIER_SAUVEGARDES.is_dir() else Path(".")
        chemin = filedialog.askopenfilename(
            title="Reprendre une partie", initialdir=dossier,
            filetypes=[("Sauvegarde JSON", "*.json")])
        if not chemin:
            return
        try:
            self.commencer(charger_sauvegarde(chemin))
        except ErreurSauvegarde as erreur:
            messagebox.showerror(TITRE, str(erreur), parent=self)

    # --- Déroulement d'une partie --------------------------------------------

    def commencer(self, partie: Partie) -> None:
        self.partie = partie
        self._fonctionnalite_suivante()

    def _fonctionnalite_suivante(self) -> None:
        if self.partie.est_terminee:
            self._afficher_fin()
            return
        self.numero_tour = 1
        self._nouveau_tour()

    def _entete(self, cadre) -> None:
        partie = self.partie
        fonctionnalite = partie.fonctionnalite_courante
        total = len(partie.backlog.fonctionnalites)
        ttk.Label(cadre, text=f"{partie.backlog.projet} · règle {partie.configuration.regle.value}"
                  f" · {len(partie.estimations)}/{total} estimée(s)").pack()
        self._titre(cadre, f"{fonctionnalite.identifiant} : {fonctionnalite.titre}")
        self._texte(cadre, f"Tour {self.numero_tour}")

    def _nouveau_tour(self) -> None:
        self.votes = []
        self._demander_joueur()

    def _demander_joueur(self) -> None:
        pseudos = self.partie.configuration.pseudos
        if len(self.votes) == len(pseudos):
            self._reveler()
            return
        pseudo = pseudos[len(self.votes)]
        cadre = self._nouveau_cadre()
        self._entete(cadre)
        self._texte(cadre, f"Au tour de {pseudo}.\nLes autres joueurs détournent les yeux.")
        ttk.Button(cadre, text=f"Je suis {pseudo}, afficher les cartes",
                   command=lambda: self._afficher_cartes(pseudo)).pack(pady=12)

    def _afficher_cartes(self, pseudo: str) -> None:
        cadre = self._nouveau_cadre()
        self._entete(cadre)
        self._texte(cadre, f"{pseudo}, choisissez votre carte :")
        grille = ttk.Frame(cadre)
        grille.pack(pady=8)
        for index, carte in enumerate(CARTES):
            tk.Button(grille, text=libelle_carte(carte), font=POLICE_CARTE, width=4, height=2,
                      command=lambda c=carte: self._enregistrer_vote(c)).grid(
                row=index // 7, column=index % 7, padx=3, pady=3)

    def _enregistrer_vote(self, carte) -> None:
        self.votes.append(carte)
        self._demander_joueur()

    def _reveler(self) -> None:
        partie = self.partie
        configuration = partie.configuration
        resultat = evaluer_vote(configuration.regle, self.numero_tour, self.votes)

        cadre = self._nouveau_cadre()
        self._entete(cadre)
        tableau = ttk.Frame(cadre)
        tableau.pack(pady=8)
        for ligne, (pseudo, vote) in enumerate(zip(configuration.pseudos, self.votes)):
            ttk.Label(tableau, text=pseudo, font=POLICE_TEXTE).grid(
                row=ligne, column=0, sticky="e", padx=8)
            ttk.Label(tableau, text=libelle_carte(vote), font=POLICE_CARTE).grid(
                row=ligne, column=1, sticky="w")
        self._texte(cadre, resultat.raison)

        if resultat.pause:
            chemin = sauvegarder_partie(partie)
            self._texte(cadre, f"Pause café : partie sauvegardée dans {chemin}")
            ttk.Button(cadre, text="Revenir au menu", command=self.afficher_menu).pack(pady=12)
            return

        if resultat.valide:
            fonctionnalite = partie.fonctionnalite_courante
            partie.valider_estimation(fonctionnalite.identifiant, resultat.estimation)
            self._texte(cadre, f"Estimation validée : {libelle_carte(resultat.estimation)}")
            ttk.Button(cadre, text="Continuer", command=self._fonctionnalite_suivante).pack(pady=12)
            return

        discussion = self._discussion(configuration.pseudos, self.votes)
        if discussion:
            self._texte(cadre, discussion)
        ttk.Button(cadre, text="Nouveau tour", command=self._tour_suivant).pack(pady=12)

    @staticmethod
    def _discussion(pseudos, votes) -> str:
        numeriques = [(p, v) for p, v in zip(pseudos, votes) if est_carte_numerique(v)]
        if len(numeriques) < 2:
            return "Discutez avant le nouveau tour."
        plus_bas = min(v for _, v in numeriques)
        plus_haut = max(v for _, v in numeriques)
        if plus_bas == plus_haut:
            return "Discutez avant le nouveau tour."
        bas = ", ".join(p for p, v in numeriques if v == plus_bas)
        haut = ", ".join(p for p, v in numeriques if v == plus_haut)
        return (f"Vote le plus bas ({libelle_carte(plus_bas)}) : {bas}. "
                f"Vote le plus haut ({libelle_carte(plus_haut)}) : {haut}.\n"
                "Ces joueurs expliquent leur choix.")

    def _tour_suivant(self) -> None:
        self.numero_tour += 1
        self._nouveau_tour()

    def _afficher_fin(self) -> None:
        partie = self.partie
        chemin = exporter_resultats(partie)
        cadre = self._nouveau_cadre()
        self._titre(cadre, "Toutes les fonctionnalités sont estimées")
        tableau = ttk.Frame(cadre)
        tableau.pack(pady=8)
        for ligne, fonctionnalite in enumerate(partie.backlog.fonctionnalites):
            ttk.Label(tableau, text=f"{fonctionnalite.identifiant} : {fonctionnalite.titre}").grid(
                row=ligne, column=0, sticky="w", padx=8)
            ttk.Label(tableau, text=libelle_carte(partie.estimations[fonctionnalite.identifiant]),
                      font=POLICE_CARTE).grid(row=ligne, column=1, sticky="e")
        self._texte(cadre, f"Résultats exportés dans {chemin}")
        ttk.Button(cadre, text="Revenir au menu", command=self.afficher_menu).pack(pady=12)


def lancer(chemin_backlog: str | None = None) -> int:
    """
    @brief Ouvre la fenêtre de l'application.
    @param chemin_backlog backlog proposé par défaut dans la configuration.
    @return 0 à la fermeture de la fenêtre.
    """
    Application(chemin_backlog).mainloop()
    return 0
