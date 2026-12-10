#!/usr/bin/env python3
"""Étiquettes de marché à partir d'un catalogue Ouvretaferme.

Le script lit un catalogue par l'API et fabrique « etiquettes.html », une page
à imprimer en A4 : une grande affiche, ou une planche d'étiquettes à découper.
Il ne modifie rien dans Ouvretaferme : il n'emploie que des lectures (GET).

Lancement :  python3 etiquettes.py
"""

import json
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
FICHIER_CONFIGURATION = DOSSIER / "configuration.txt"
FICHIER_BRUT = DOSSIER / "donnees-brutes.json"
FICHIER_MODELE = DOSSIER / "modele.html"
FICHIER_PAGE = DOSSIER / "etiquettes.html"

# L'API donne le nom d'une unité (« kg », « botte ») mais pas son article.
# Cette table le donne pour les unités fournies par Ouvretaferme, d'après leur
# nom technique (« fqn »). Une unité créée par la ferme est affichée telle quelle.
UNITES = {
    "kg": "le kg",
    "gram": "le g",
    "gram-100": "les 100 g",
    "gram-250": "les 250 g",
    "gram-500": "les 500 g",
    "ton": "la tonne",
    "liter": "le litre",
    "centiliter": "le cl",
    "milliliter": "le ml",
    "bunch": "la botte",
    "one": "la pièce",
    "unit": "l'unité",
    "tray": "la barquette",
    "box": "la boite",
    "bottle": "la bouteille",
    "bag": "le sachet",
    "parcel": "le colis",
    "package": "le forfait",
    "hour": "l'heure",
}

MENTIONS_BIO = {
    "yes": "Bio",
    "conversion": "En conversion vers le bio",
}

TAILLE_PAGE = 500  # le plus grand « limit » accepté par l'API
nombre_appels = 0


def arreter(message):
    print()
    print("Arrêt : " + message)
    sys.exit(1)


def lire_configuration():
    """Lit les lignes « NOM = valeur » de configuration.txt."""
    if not FICHIER_CONFIGURATION.exists():
        arreter(
            "le fichier configuration.txt est absent.\n"
            "Copiez configuration.exemple.txt, nommez la copie configuration.txt,\n"
            "puis collez-y votre clé d'API."
        )
    configuration = {}
    for ligne in FICHIER_CONFIGURATION.read_text(encoding="utf-8-sig").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#") or "=" not in ligne:
            continue
        nom, valeur = ligne.split("=", 1)
        configuration[nom.strip().upper()] = valeur.strip()
    if not configuration.get("CLE"):
        arreter(
            "la clé d'API manque.\n"
            "Ouvrez configuration.txt et collez votre clé après « CLE = »."
        )
    if not configuration.get("ADRESSE"):
        arreter("l'adresse de l'API manque dans configuration.txt (ligne « ADRESSE = »).")
    configuration["ADRESSE"] = configuration["ADRESSE"].rstrip("/")
    return configuration


def codes_erreur(corps):
    """Une erreur de l'API est un tableau JSON : on en retient les codes."""
    try:
        erreurs = json.loads(corps)
    except ValueError:
        return []
    if isinstance(erreurs, dict):
        erreurs = [erreurs]
    return [str(e.get("code")) for e in erreurs if isinstance(e, dict) and e.get("code")]


def appeler(configuration, route, parametres=None):
    """Fait une lecture (GET) et rend la réponse JSON."""
    global nombre_appels
    adresse = configuration["ADRESSE"] + "/" + route
    if parametres:
        adresse += "?" + urllib.parse.urlencode(parametres)
    requete = urllib.request.Request(
        adresse,
        method="GET",
        headers={
            "Authorization": "Bearer " + configuration["CLE"],
            "Accept": "application/json",
            "User-Agent": "etiquettes-marche/0.1",
        },
    )
    for essai in range(3):
        nombre_appels += 1
        try:
            with urllib.request.urlopen(requete, timeout=30) as reponse:
                return json.loads(reponse.read().decode("utf-8"))
        except urllib.error.HTTPError as erreur:
            corps = erreur.read().decode("utf-8", errors="replace")
            codes = codes_erreur(corps)
            if erreur.code == 429 and "rate_limit_day" not in codes and essai < 2:
                try:
                    attente = int(erreur.headers.get("Retry-After", "5"))
                except ValueError:
                    attente = 5
                print(f"  L'API demande d'attendre {attente} s…")
                time.sleep(min(attente, 120))
                continue
            detail = ", ".join(codes) if codes else corps[:200]
            if erreur.code == 401:
                conseil = "La clé est refusée : vérifiez-la dans configuration.txt, ainsi que l'adresse."
            elif erreur.code == 403:
                conseil = "La clé n'a pas l'accès « Lecture » sur la commercialisation."
            elif erreur.code == 429:
                conseil = "Le plafond d'appels est atteint : réessayez plus tard."
            else:
                conseil = "Le journal des appels, page Données → Intégrations, peut aider."
            arreter(f"l'API a répondu {erreur.code} sur « {route} » ({detail}).\n{conseil}")
        except urllib.error.URLError as erreur:
            arreter(f"impossible de joindre l'API ({erreur.reason}). Vérifiez la connexion et l'adresse.")
    arreter(f"l'API n'a pas répondu sur « {route} ».")


def tout_lire(configuration, route, parametres=None):
    """Parcourt une liste page par page, avec afterId."""
    elements = []
    parametres = dict(parametres or {})
    parametres["limit"] = TAILLE_PAGE
    while True:
        reponse = appeler(configuration, route, parametres)
        page = reponse.get("list", [])
        elements.extend(page)
        if len(page) < TAILLE_PAGE:
            return elements
        parametres["afterId"] = page[-1]["id"]


def identifiant(valeur):
    """Un lien vers un autre élément peut être un identifiant ou un objet."""
    if isinstance(valeur, dict):
        return valeur.get("id")
    return valeur


def choisir_catalogue(catalogues):
    if len(sys.argv) > 1:
        for catalogue in catalogues:
            if str(catalogue["id"]) == sys.argv[1]:
                return catalogue
        arreter(f"aucun catalogue actif ne porte l'identifiant {sys.argv[1]}.")
    print()
    print("Vos catalogues :")
    for numero, catalogue in enumerate(catalogues, start=1):
        print(f"  {numero}. {catalogue.get('name')}")
    while True:
        reponse = input("Numéro du catalogue à utiliser : ").strip()
        if reponse.isdigit() and 1 <= int(reponse) <= len(catalogues):
            return catalogues[int(reponse) - 1]
        print("  Tapez un des numéros de la liste.")


def lire_catalogue(configuration):
    catalogues = tout_lire(configuration, "catalogList", {"status": "active"})
    if not catalogues:
        arreter("cette structure n'a aucun catalogue actif.")
    catalogue = choisir_catalogue(catalogues)

    offres = tout_lire(configuration, "catalogOfferList", {"catalog": catalogue["id"]})

    # Les produits des offres, lus par paquets de 100 identifiants (le plus que « ids » accepte).
    ids_produits = sorted({identifiant(o.get("product")) for o in offres} - {None})
    produits = []
    for debut in range(0, len(ids_produits), 100):
        paquet = ids_produits[debut:debut + 100]
        reponse = appeler(
            configuration,
            "productList",
            {"ids": ",".join(str(i) for i in paquet), "limit": TAILLE_PAGE},
        )
        produits.extend(reponse.get("list", []))

    unites = tout_lire(configuration, "unitList")

    return {"catalogue": catalogue, "offres": offres, "produits": produits, "unites": unites}


def ecrire_prix(prix):
    if not isinstance(prix, (int, float)):
        return "—"
    return f"{prix:.2f}".replace(".", ",") + " €"


def cle_de_tri(nom):
    """Range « Échalote » avec les E, sans tenir compte des accents ni des majuscules."""
    sans_accent = unicodedata.normalize("NFD", nom)
    return "".join(c for c in sans_accent if unicodedata.category(c) != "Mn").casefold()


def preparer_page(donnees, configuration):
    """Ne garde des données lues que ce que la page affiche."""
    produits = {p.get("id"): p for p in donnees["produits"]}
    unites = {u.get("id"): u for u in donnees["unites"]}
    lignes = []
    for offre in donnees["offres"]:
        produit = produits.get(identifiant(offre.get("product")))
        if produit is None:
            continue
        unite = unites.get(identifiant(produit.get("unit"))) or {}
        photo = produit.get("vignette")
        if not (isinstance(photo, str) and photo.startswith("https://")):
            photo = None
        # Décoché d'avance : une offre désactivée ou marquée indisponible, un produit qui n'est plus actif.
        coche = (
            offre.get("status") == "active"
            and offre.get("available") not in (False, 0)
            and produit.get("status") == "active"
        )
        lignes.append({
            "nom": produit.get("name") or "",
            "variete": produit.get("variety") or "",
            "prix": ecrire_prix(offre.get("price")),
            "unite": UNITES.get(unite.get("fqn")) or unite.get("singular") or "",
            "bio": MENTIONS_BIO.get(produit.get("organic"), ""),
            "photo": photo,
            "coche": coche,
        })
    lignes.sort(key=lambda ligne: cle_de_tri(ligne["nom"]))
    return {
        "ferme": configuration.get("NOM_FERME", ""),
        "catalogue": donnees["catalogue"].get("name") or "",
        "produits": lignes,
    }


def ecrire_page(page):
    if not FICHIER_MODELE.exists():
        arreter("le fichier modele.html est absent : il doit rester à côté de etiquettes.py.")
    # « </ » est écrit « <\/ » pour qu'un nom de produit ne puisse pas fermer la balise des données.
    texte = json.dumps(page, ensure_ascii=False).replace("</", "<\\/")
    modele = FICHIER_MODELE.read_text(encoding="utf-8")
    FICHIER_PAGE.write_text(modele.replace("__DONNEES__", texte), encoding="utf-8")


def main():
    ouvrir = "--sans-ouvrir" not in sys.argv
    if not ouvrir:
        sys.argv.remove("--sans-ouvrir")

    configuration = lire_configuration()
    donnees = lire_catalogue(configuration)
    FICHIER_BRUT.write_text(json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")
    page = preparer_page(donnees, configuration)
    ecrire_page(page)

    produits_lus = {p.get("id") for p in donnees["produits"]}
    produits_manquants = [
        identifiant(o.get("product")) for o in donnees["offres"]
        if identifiant(o.get("product")) not in produits_lus
    ]
    unites_lues = {u.get("id") for u in donnees["unites"]}
    unites_manquantes = sorted(
        {identifiant(p.get("unit")) for p in donnees["produits"]} - unites_lues - {None}
    )

    print()
    print(f"Catalogue : {donnees['catalogue'].get('name')}")
    print(f"  {len(donnees['offres'])} offres, {len(donnees['produits'])} produits, {len(donnees['unites'])} unités")
    print(f"  offres dont le produit n'a pas été rendu : {len(produits_manquants)}")
    print(f"  unités citées par un produit mais absentes de la liste : {unites_manquantes or 'aucune'}")
    print(f"  {nombre_appels} appels à l'API")
    print(f"Page à imprimer : {FICHIER_PAGE}")
    if ouvrir:
        webbrowser.open(FICHIER_PAGE.as_uri())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("Arrêté.")
