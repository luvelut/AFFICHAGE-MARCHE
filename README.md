# Étiquettes de marché pour Ouvretaferme

Un petit outil qui fabrique une affiche et les étiquettes de prix d'un étal de marché à partir d'un catalogue saisi dans [Ouvretaferme](https://www.ouvretaferme.org).

| L'affiche | La planche d'étiquettes |
|---|---|
| <img src="images/affiche.png" alt="Une affiche A4 : le nom de la ferme et du catalogue, puis seize légumes avec leur photo, leur prix et la mention bio" width="380"> | <img src="images/etiquettes.png" alt="Une planche A4 de huit étiquettes à découper, une par légume, avec photo, prix, unité et mention bio" width="380"> |

Vous choisissez un catalogue, et l'outil prépare une page à imprimer en A4 :

- **une affiche** qui liste tous les produits ;
- ou **une planche d'étiquettes** à découper, 8 par feuille, une par produit.

Chaque produit porte son nom, son prix, son unité (« le kg », « la botte »), sa photo s'il en a une, et la mention bio quand il l'est. Avant d'imprimer, vous décochez les produits que vous n'aurez pas sur l'étal ce jour-là.

L'outil **ne modifie rien** dans Ouvretaferme : il ne fait que lire. Il tourne sur votre ordinateur, et votre clé n'en sort pas.


## Ce qu'il vous faut

- Une structure Ouvretaferme que vous administrez, avec une offre qui donne accès à l'API.


## Installation, pas à pas

### 1. Récupérer l'outil

Sur la page GitHub de ce dépôt, cliquez sur le bouton vert **Code**, puis sur **Download ZIP**. Décompressez le fichier, par exemple dans votre dossier Documents. Vous obtenez un dossier qui contient entre autres `etiquettes.py`, `modele.html` et `configuration.exemple.txt`.

### 2. Vérifier que Python est là

Ouvrez un terminal :

- **Windows** : menu Démarrer, tapez `PowerShell`, Entrée ;
- **macOS** : application « Terminal » ;
- **Linux** : application « Terminal ».

Tapez `python3 --version` (sous Windows : `py --version`), puis Entrée. Si un numéro de version s'affiche, c'est bon.

Sinon, installez Python depuis https://www.python.org/downloads/. Sous Windows, cochez « Add python.exe to PATH » au début de l'installation, puis fermez et rouvrez le terminal.

### 3. Créer votre clé

Dans Ouvretaferme, ouvrez la page **Données → Intégrations** ou **Construire (dans la communauté) - Mes accès API** et cliquez sur « Générer une clé ». Donnez-lui l'accès **Lecture** sur la commercialisation, et **Aucun accès** sur le reste.

La clé ne s'affiche qu'une fois : gardez la page ouverte jusqu'à l'étape suivante.

### 4. Remplir la configuration

Dans le dossier de l'outil, faites une copie de `configuration.exemple.txt` et nommez-la `configuration.txt`. Ouvrez cette copie avec un éditeur de texte (Bloc-notes, TextEdit…) et remplissez deux lignes :

```
CLE = collez ici votre clé
NOM_FERME = Le nom de votre ferme
```

Enregistrez. `NOM_FERME` est facultatif : il s'affiche en tête de l'affiche.

**Ne partagez jamais `configuration.txt`** : ni par courriel, ni sur GitHub, ni dans une conversation avec une IA. Qui a votre clé peut lire vos produits, vos clients et vos ventes. Si elle a fuité, supprimez-la dans **Données → Intégrations** et créez-en une autre.

### 5. Lancer l'outil

Dans le terminal, placez-vous dans le dossier de l'outil, puis lancez le script. Par exemple, si le dossier est dans Documents :

```
cd Documents/AFFICHAGE-MARCHE-main
python3 etiquettes.py
```

Sous Windows, la seconde ligne est `py etiquettes.py`. Le nom du dossier est celui que vous avez obtenu à l'étape 1.

Le script affiche vos catalogues : tapez le numéro de celui du marché, puis Entrée. La page s'ouvre dans votre navigateur.

## Imprimer

Dans la page :

1. choisissez **Une affiche** ou **Des étiquettes** ;
2. décochez les produits absents de l'étal ;
3. cliquez sur **Imprimer**.

Dans la fenêtre d'impression de votre navigateur, réglez :

- le format du papier sur **A4** ;
- les marges sur **Aucune** ;
- l'option **Graphiques d'arrière-plan** (Chrome, Edge) ou **Imprimer les arrière-plans** (Firefox) : cochée, sinon les fonds de couleur ne sortent pas.

L'affiche tient sur une feuille jusqu'à 24 produits ; au-delà, elle continue sur une autre feuille. Les étiquettes se découpent le long des pointillés.

Chaque semaine, relancez simplement le script : il relit les prix du jour dans Ouvretaferme. Vos cases décochées ne sont pas gardées d'une fois sur l'autre.

## Si ça ne marche pas

| Message | Que faire |
|---|---|
| « le fichier configuration.txt est absent » | Refaites l'étape 4 : la copie doit s'appeler exactement `configuration.txt` et rester dans le dossier de l'outil. |
| « la clé d'API manque » | Collez la clé après `CLE =` dans `configuration.txt`, puis enregistrez. |
| « l'API a répondu 401 » | La clé est refusée : elle est mal copiée, expirée ou supprimée. Créez-en une nouvelle. |
| « l'API a répondu 403 » | La clé n'a pas l'accès « Lecture » sur la commercialisation. |
| « l'API a répondu 429 » | Le plafond d'appels est atteint. Réessayez plus tard. |
| « cette structure n'a aucun catalogue actif » | Créez un catalogue dans Ouvretaferme et mettez-y vos produits. |
| « impossible de joindre l'API » | Vérifiez votre connexion à internet. |

Dans Ouvretaferme, la page **Données → Intégrations** montre le journal des appels : il aide à comprendre un refus.

L'API de Ouvretaferme est en bêta : si elle change, l'outil peut demander une retouche. Sa [documentation](https://ouvretaferme.gitbook.io/ouvretaferme) fait foi.

## Essayer sans toucher à vos vraies données

Ouvretaferme propose une structure de test, avec des données d'exemple : page **Données → Intégrations**, partie « Bac à sable ». Créez-y une clé, puis remplacez dans `configuration.txt` l'adresse de la ligne `ADRESSE` par celle du bac à sable, que donne la [documentation](https://ouvretaferme.gitbook.io/ouvretaferme).

## Adapter l'outil

- `modele.html` porte la mise en page : les couleurs sont en haut du fichier, sous `:root`, et le nombre d'étiquettes par feuille dans `PAR_PLANCHE`.
- `etiquettes.py` porte la lecture de l'API. La table `UNITES` donne le libellé de chaque unité, et `MENTIONS_BIO` le texte de la mention bio.

Le script n'emploie aucune bibliothèque hors de celles de Python.

## Demander de l'aide

La rubrique [Construire](https://communaute.ouvretaferme.org/construire) de la communauté de Ouvretaferme. N'y collez jamais votre clé.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et redistribuer cet outil librement.

Cet outil n'est pas un produit de Ouvretaferme. Il a été écrit avec l'aide d'une IA.
