# Travaux pratiques MLOps — Détection de fraude bancaire

Travaux pratiques du module MLOps, réalisés par **Lina Azougagh**.

Les TP suivent un même fil rouge : un modèle qui détecte les transactions bancaires frauduleuses. Ce modèle parcourt tout le cycle MLOps : suivi des expériences, pipeline reproductible, registre de modèles, versionnement des données, AutoML, automatisation, explicabilité, conteneurisation, API sécurisée, puis intégration web et mobile.

Le TP de synthèse est un projet à part, mené sur un autre jeu de données (référentiel des médicaments CNOPS).

**Réponses aux questions des TP :** les 93 questions des énoncés et leurs réponses sont dans [`REPONSES.md`](REPONSES.md).

## Le jeu de données

`donnees.py` génère 5 000 transactions avec une graine fixe. Chaque transaction a quatre variables :

| Variable | Description |
|---|---|
| `montant` | Montant de la transaction |
| `anciennete` | Ancienneté du client, en mois |
| `freq_24h` | Nombre de transactions sur les dernières 24 h |
| `nuit` | 1 si le paiement a lieu entre 0 h et 5 h |

La cible est `fraude` (0 ou 1). Le fichier `data/transactions.csv` est versionné avec DVC (deux versions, v1 et v2).

## Contenu par TP

| TP | Thème | Fichiers principaux |
|---|---|---|
| TP1 | Découvrir la boîte à outils MLOps | `donnees.py`, `src/train.py`, `run_tp1.sh` |
| TP2 | Mettre en œuvre un pipeline MLOps simple | `MLproject`, `pipeline.py`, `src/preparer.py`, `src/entrainer.py`, `src/evaluer.py`, `params.yaml` |
| TP3 | Enregistrer modèles et artefacts dans MLflow | `src/train_complet.py`, `reports/confusion.png`, `reports/importances.json` |
| TP4 | Versionner données et expérimentations avec DVC | `dvc.yaml`, `dvc.lock`, `data/transactions.csv.dvc`, `.dvc/config`, [`stockage-dvc/`](stockage-dvc/) |
| TP4 bis | Prendre en main Git (et ses équivalents DVC) | historique Git et DVC du dépôt ; voir [`REPONSES.md`](REPONSES.md) |
| TP de synthèse | Projet Médicaments (synthèse des TP1 à TP3) | [`tp-synthese-medicaments/`](tp-synthese-medicaments/) |
| TP5 | Explorer les plateformes AutoML et low-code | `src/reference.py`, `src/automl.py`, [`workflows/`](workflows/), `fraude-tp5.ows`, `models/fraude-gb.pkcls` |
| TP6 | Créer et déployer un modèle via une plateforme AutoML | `src/h2o_automl.py`, `src/flaml_automl.py`, `src/client.py`, `models/model_flaml.pkl`, [`reports/tp6_comparaison.md`](reports/tp6_comparaison.md) |
| TP7 | Automatiser les workflows MLOps | `flow_mlops.py` |
| TP8 | Appliquer des techniques XAI | `src/xai_*.py`, `src/fuite.py`, `src/equite.py`, `src/lisibles.py`, `src/ebm_monotonie.py`, `src/contrefactuel.py`, `src/journaliser.py`, `tp8_explain.ows`, [`MODEL_CARD.md`](MODEL_CARD.md) |
| TP9 | Conteneuriser avec Docker et déployer sur Kubernetes | [`fraude-api/`](fraude-api/), [`k8s/`](k8s/) |
| TP10 | Construire, déployer et sécuriser l'API REST | [`tp10-api/`](tp10-api/), avec le bilan dans [`tp10-api/bilan-tp10.md`](tp10-api/bilan-tp10.md) |
| TP11 | Intégration web et mobile | [`tp11-projet/`](tp11-projet/) |

### TP1 — Boîte à outils MLOps

`run_tp1.sh` génère les données, puis entraîne une forêt aléatoire avec cinq combinaisons d'hyperparamètres. Chaque essai est journalisé dans MLflow, ce qui permet de les comparer et d'enregistrer le meilleur modèle dans le registre.

### TP2 — Pipeline simple

`pipeline.py` enchaîne trois étapes (préparer, entraîner, évaluer), chacune dans un run MLflow enfant. Tous les réglages sont dans `params.yaml`. Le modèle n'est enregistré dans le registre (`fraude-tp2`) que si son F1 atteint le seuil fixé (0,82).

### TP3 — Modèles et artefacts dans MLflow

`src/train_complet.py` journalise un modèle complet dans l'expérience `tp3-registre` : paramètres, métriques, matrice de confusion, importances des variables, signature et environnement. Les versions sont gérées dans le registre par alias, ce qui permet un retour arrière, puis le modèle promu est servi en HTTP.

### TP4 — DVC

Le jeu de données est versionné avec DVC, en deux versions (v1 et v2). Le pipeline est décrit dans `dvc.yaml`, et `dvc repro` ne rejoue que les étapes dont les dépendances ou les paramètres ont changé. Toutes les versions des données et des modèles sont stockées dans `stockage-dvc/`.

### TP de synthèse — Projet Médicaments

Ce projet classe un médicament du référentiel CNOPS 2014 en princeps (P) ou générique (G), sans code fourni au départ. Il contient le pipeline MLflow, le registre des modèles (`registre.py`), les tests de l'API et le compte rendu en PDF. Le modèle retenu, un arbre de décision, obtient un F1 de 0,76.

### TP5 — AutoML et low-code

Ce TP compare plusieurs façons d'obtenir le modèle de fraude : le réglage manuel, la bibliothèque AutoML FLAML (`src/automl.py`), puis deux plateformes sans code, Orange (`.ows`) et KNIME (`.knwf`).

### TP6 — Plateforme AutoML

Ce TP lance une recherche AutoML avec H2O-3, enregistre le meilleur modèle dans MLflow, le déploie et l'appelle depuis un client (`src/client.py`) pour mesurer sa latence. Il refait ensuite la même chose avec FLAML. Les résultats sont dans [`reports/tp6_comparaison.md`](reports/tp6_comparaison.md) :

| | Manuel (TP3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 | 0,8669 | 0,8623 | 0,8359 |
| Latence médiane | — | 521,6 ms | 6,9 ms |

### TP7 — Automatisation

`flow_mlops.py` est un flow Prefect. Il rejoue le pipeline DVC du TP4, valide le F1 par rapport au seuil, refuse le modèle s'il est insuffisant, puis notifie l'équipe.

### TP8 — Explicabilité

- **Explicabilité :** importance des variables, SHAP (global et local), LIME, courbes PDP et ICE, contrefactuel.
- **Fiabilité :** détection d'une fuite de données (`fuite.py`), équité avec Fairlearn (`equite.py`), modèles interprétables comme l'arbre, la régression logistique et l'EBM, et contrainte de monotonie.
- **Traçabilité :** les graphiques sont dans `reports/`. Ils sont journalisés dans MLflow avec la fiche modèle [`MODEL_CARD.md`](MODEL_CARD.md).

### TP9 — Docker et Kubernetes

`fraude-api/` est une API FastAPI (`/health`, `/predict`) packagée dans une image Docker. `k8s/` la déploie avec deux réplicas derrière un Service.

### TP10 — API REST et sécurisation

Ce TP mesure d'abord les performances de l'API : modèle chargé une seule fois, nombre de workers. Il compare ensuite une version vulnérable et une version sécurisée (`api/main_securisee.py`), en simulant des attaques (scripts dans `attaques/`). Les pratiques testées sont HTTPS, la clé API, la gestion des secrets, la validation des entrées, la limitation de débit, la gestion des erreurs, un conteneur sans root et la journalisation.

### TP11 — Intégration web et mobile

L'API sécurisée, avec CORS configuré, est utilisée par trois clients :
- une application web **Django** ;
- une application web **Flask** ;
- une application mobile **React Native (Expo)**.

## Structure du dépôt

```
.
├── data/                   # données (pointeurs DVC) et jeu « fuite »
├── src/                    # scripts Python des TP1 à TP8
├── reports/                # métriques, graphiques et comparaisons
├── models/                 # modèles (DVC, Orange, FLAML)
├── workflows/              # workflows Orange et KNIME (TP5)
├── mlartifacts/, mlflow.db # historique MLflow (expériences et modèles)
├── stockage-dvc/           # stockage DVC : toutes les versions des données et modèles (TP4)
├── fraude-api/, k8s/       # TP9
├── tp-synthese-medicaments/ # TP de synthèse
├── tp10-api/               # TP10
└── tp11-projet/            # TP11
```

## Installation et lancement

Prérequis : Python 3.12. Docker et kubectl sont nécessaires pour les TP9 à TP11, et Node.js pour l'application mobile.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (source .venv/bin/activate sous Linux/macOS)
pip install mlflow dvc scikit-learn pandas numpy pyyaml matplotlib joblib \
            prefect "flaml[automl]" h2o shap lime interpret fairlearn
```

Récupérez les données et les modèles versionnés, puis démarrez MLflow :

```bash
dvc pull                        # récupère les données depuis stockage-dvc/
mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
```

Lancez ensuite un TP :

```bash
bash run_tp1.sh                  # TP1
mlflow run . --env-manager local # TP2 (ou : python pipeline.py)
python src/train_complet.py 300 12  # TP3 : n_estimators, max_depth
dvc repro && dvc metrics show    # TP4
python src/automl.py 60          # TP5 : FLAML avec un budget de 60 s
python flow_mlops.py             # TP7 : flow Prefect
```

Pour passer d'une version des données à l'autre : `git checkout <commit>`, puis `dvc checkout`.

### TP9 — Docker et Kubernetes

```bash
docker build -t fraude-api:1.0 fraude-api
kubectl apply -f k8s/
```

### TP10 et TP11 — API

Les clés ne sont pas versionnées. Copiez le fichier `.env.example` en `.env`, puis choisissez une clé :

```bash
cd tp11-projet/api
cp .env.example .env
docker build -t tp11-api .
docker run --env-file .env -p 8000:8000 tp11-api
```

Le TP10 fonctionne de la même façon dans `tp10-api/`. Les certificats HTTPS (`certs/`) ne sont pas versionnés : il faut les régénérer.

### TP11 — Clients web et mobile

```bash
# Django (lit la clé dans tp11-projet/api/.env)
cd tp11-projet/web_django
python manage.py migrate
python manage.py runserver 8001

# Flask (à lancer depuis tp11-projet/)
cd tp11-projet
flask --app web_flask/app run --port 5001

# Application mobile
cd tp11-projet/app_mobile
npm install
npx expo start
```

## Fichiers non versionnés

Ces fichiers ne sont pas dans le dépôt, volontairement :

- **Les secrets :** les fichiers `.env` et les certificats `tp10-api/certs/`. Des fichiers `.env.example` indiquent les variables à définir.
- **Ce qui se régénère :** les environnements virtuels, `node_modules/` et la base Django `db.sqlite3` (recréée par `migrate`).
