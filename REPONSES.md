# MLOps — Questions et réponses des travaux pratiques

**Lina Azougagh** · EMSI Rabat · 5ᵉ année IA et Sciences des Données · 2026–2027

## Sommaire

- [TP 1 — Découvrir la boîte à outils MLOps](#tp-1)
- [TP 2 — Mettre en œuvre un pipeline MLOps simple](#tp-2)
- [TP 3 — Enregistrer modèles et artefacts dans MLflow](#tp-3)
- [TP 4 — Versionner données et expérimentations avec DVC](#tp-4)
- [TP 4 bis — Prendre en main Git (et ses équivalents DVC)](#tp-5)
- [TP 5 — Explorer les plateformes AutoML et low-code](#tp-6)
- [TP 6 — Créer et déployer un modèle via une plateforme AutoML](#tp-7)
- [TP 7 — Automatiser les workflows MLOps](#tp-8)
- [TP 8 — Appliquer des techniques XAI](#tp-9)
- [TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes](#tp-10)
- [TP 10 — Construire, déployer et sécuriser l'API REST du modèle](#tp-11)
- [TP 11 — Applications web et mobile pour le modèle : Flask, Django, Flutter ou React Native](#tp-12)
- [TP de synthèse - Projet « Médicaments » : des données réelles au modèle servi](#tp-13)

<a id="tp-1"></a>

## TP 1 — Découvrir la boîte à outils MLOps

### Question 1

Quelle différence faites-vous entre un paramètre et une métrique dans MLflow ? Donnez un exemple de chaque.

**Réponse** — Un paramètre est un réglage que je choisis avant l’entraînement, par exemple 300 arbres. Une métrique est un résultat que je mesure ensuite, comme le F1 obtenu sur le jeu de test.

### Question 2

Deux exécutions ont un F1 très proche mais des durées très différentes. Laquelle promouvez-vous, et pourquoi ?

**Réponse** — À performances comparables sur le même test, je retiens l’exécution la plus rapide si elle reste stable. Je vérifie aussi la latence de prédiction, car la durée d’entraînement ne suffit pas pour juger la rapidité du service.

### Question 3

À quoi sert l'alias production plutôt que le numéro de version dans le code du service d'inférence ?

**Réponse** — L’alias `production` pointe vers la version choisie dans le registre. Je peux déplacer cet alias pour promouvoir une version ou revenir à la précédente. Au prochain chargement, le service récupère le modèle désigné sans modification du code.

### Question 4

Que contient exactement le fichier .dvc, et pourquoi Git ne doit-il pas suivre le CSV lui-même ?

**Réponse** — Le fichier `.dvc` décrit la sortie suivie, avec son chemin, sa taille et son empreinte. Git garde ce petit fichier. DVC gère le contenu du CSV, ce qui évite d’alourdir l’historique Git à chaque modification.

### Question 5

Citez deux informations qu'il faudrait journaliser en plus pour qu'une exécution soit vraiment reproductible.

**Réponse** — Je conserverais l’identifiant du commit Git et la version exacte des données utilisée. Je pourrais ainsi retrouver le code et les données associés au score.

<a id="tp-2"></a>

## TP 2 — Mettre en œuvre un pipeline MLOps simple

### Question 1

Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage train / test ?

**Réponse** — Je fais le découpage une seule fois dans la préparation. Si chaque entraînement le refait, les modèles risquent d’être évalués sur des transactions différentes. Je ne pourrais plus attribuer un écart de F1 au seul changement de modèle.

### Question 2

Quel intérêt y a-t-il à structurer les exécutions en parent et enfants plutôt qu'en une seule ?

**Réponse** — L’exécution parente regroupe le pipeline complet. Les exécutions enfants isolent la préparation, l’entraînement et l’évaluation. Quand le pipeline ralentit ou échoue, je retrouve directement l’étape concernée et ses paramètres.

### Question 3

Le seuil de validation est fixé à 0,82. Comment le choisiriez-vous dans un vrai projet ?

**Réponse** — Je comparerais plusieurs modèles sur un jeu de validation en tenant compte du coût des fraudes manquées et des fausses alertes. Je fixerais le F1 minimal par rapport au modèle déjà utilisé, avec un rappel minimal si nécessaire. Je garderais le test final à part.

### Question 4

Que se passe-t-il si deux étudiants lancent le pipeline avec des params.yaml différents sans le versionner ?

**Réponse** — Deux personnes peuvent lancer le même code avec des profondeurs d’arbre différentes et obtenir deux F1 difficiles à expliquer. Je versionne `params.yaml` et j’enregistre les valeurs réellement utilisées dans MLflow.

### Question 5

Quelle étape du pipeline serait la plus coûteuse sur un vrai jeu de données, et que cela implique-t-il ?

**Réponse** — Je commencerais par mesurer chaque étape. L’entraînement peut dominer si je teste beaucoup de configurations, tandis que la préparation peut coûter plus cher sur de gros volumes. Je réutiliserais les sorties inchangées et j’optimiserais l’étape la plus lente.

### Question 6

Avec stratify=df['fraude'], le F1 passe de 0,8636 à 0,7849. Le modèle est-il devenu moins bon ? Que mesure-t-on réellement ?

**Réponse** — La baisse ne prouve pas que l’algorithme s’est dégradé. La stratification conserve mieux la proportion de fraudes et change les exemples présents dans les deux lots. Le F1 mesure la performance sur ce découpage précis. Je comparerais les variantes sur plusieurs découpages communs.

<a id="tp-3"></a>

## TP 3 — Enregistrer modèles et artefacts dans MLflow

### Question 1

Citez trois éléments contenus dans le dossier model en plus du fichier sérialisé, et leur utilité.

**Réponse** — Dans le dossier `model`, le fichier `MLmodel` décrit le modèle et son mode de chargement, `requirements.txt` liste les dépendances Python et `conda.yaml` décrit l’environnement Conda à recréer.

### Question 2

Quelle est la différence entre une version et un alias ? Pourquoi le service d'inférence utilise-t-il un alias ?

**Réponse** — Une version identifie un enregistrement précis du modèle. Un alias est un nom que je peux réaffecter à une autre version. Le service peut donc charger la version retenue à partir d’un nom stable.

### Question 3

Vous devez expliquer une décision prise il y a six mois. Quelles informations journalisées mobilisez-vous ?

**Réponse** — Je pars de l’identifiant de la requête et de sa date pour retrouver la version réellement chargée. Je vérifie les entrées autorisées à être conservées, le score, le seuil et le prétraitement. Le run MLflow permet ensuite de retrouver les artefacts. Sans les entrées, je ne peux pas rejouer exactement la décision.

### Question 4

Pourquoi journaliser le commit Git et la version du jeu de données comme tags de l'exécution ?

**Réponse** — Ces deux tags relient le résultat au code et aux données utilisés. Si un score change, je peux vérifier si la différence vient du programme, du jeu de données ou des deux.

### Question 5

Quel est l'intérêt de la signature du modèle pour l'équipe qui développera l'API au TP 10 ?

**Réponse** — La signature précise les colonnes, les types attendus et le format de sortie. Je m’en sers pour construire le schéma de l’API et tester qu’une requête valide produit bien une entrée compatible avec le modèle.

<a id="tp-4"></a>

## TP 4 — Versionner données et expérimentations avec DVC

### Question 1

Pourquoi la taille du dépôt .git ne redescend-elle pas après suppression du gros fichier ?

**Réponse** — Le commit qui a introduit le gros fichier reste accessible dans l’historique. Sa suppression dans un commit ultérieur retire le fichier de la version courante, mais Git conserve les objets nécessaires pour restaurer les anciennes versions.

### Question 2

Que contient le fichier .dvc, et où se trouvent réellement les données ?

**Réponse** — Le pointeur `.dvc` contient notamment le chemin, l’empreinte et la taille de la donnée. Le contenu se trouve dans le cache DVC, avec une copie de travail et, après synchronisation, une copie sur le stockage distant.

### Question 3

Un collègue lance git checkout v1 mais oublie dvc checkout. Que risque-t-il concrètement ?

**Réponse** — Le code et le pointeur reviennent en V1 alors que le CSV local peut rester en V2. Le collègue risque de produire un résultat attribué à la mauvaise version. Je lance `dvc checkout` ou `dvc pull` si le contenu manque dans le cache.

### Question 4

Vous modifiez uniquement max_depth. Pourquoi l'étape de préparation n'est-elle pas rejouée ?

**Réponse** — Dans ce pipeline, `max_depth` intervient dans l’entraînement. Les dépendances de la préparation restent identiques. DVC réutilise donc ses sorties et réévalue les étapes qui dépendent du changement.

### Question 5

DVC et MLflow se recouvrent-ils ? Précisez ce que chacun apporte et pourquoi on utilise les deux.

**Réponse** — Les deux outils contribuent à la traçabilité. Avec DVC, je retrouve les données et les dépendances du pipeline. Avec MLflow, je compare les paramètres, métriques et artefacts des runs, puis je gère les versions du modèle.

<a id="tp-5"></a>

## TP 4 bis — Prendre en main Git (et ses équivalents DVC)

### Question 1

Nommez les quatre zones de Git. Pour chaque commande de l'étape 2 (git add, git commit) et de l'étape 9 (git push, git pull), indiquez de quelle zone vers quelle zone elle déplace les fichiers.

**Réponse** — Les quatre zones sont le répertoire de travail, l’index, le dépôt local et le dépôt distant. `git add` copie les changements sélectionnés dans l’index. `git commit` enregistre l’index dans le dépôt local. `git push` publie les commits vers le dépôt distant. `git pull` récupère les commits distants et les intègre à la branche locale.

### Question 2

Pourquoi data/ disparaît-il de git status après la création de .gitignore ? Donnez deux raisons de ne jamais commiter data/transactions.csv dans Git.

**Réponse** — Git masque les fichiers non suivis qui correspondent à une règle de `.gitignore`. Un CSV volumineux alourdirait l’historique et pourrait exposer des transactions à toute personne ayant accès au dépôt. Je garde le pointeur DVC sous Git.

### Question 3

À l'étape 4, git diff est vide juste après git add. Le changement est-il perdu ? Où est-il, et quelle commande le montre ?

**Réponse** — Après `git add`, le changement est dans l’index. Le répertoire de travail et l’index sont identiques, donc `git diff` est vide. Je vois les modifications préparées avec `git diff --cached`.

### Question 4

Comparez git restore et git revert : que modifie chacune, laquelle peut faire perdre du travail, laquelle utiliser sur un commit déjà poussé ?

**Réponse** — Par défaut, `git restore fichier` remet le fichier de travail dans l’état de l’index et peut effacer des changements locaux. Sur un commit déjà publié, j’utilise `git revert` pour enregistrer un nouveau commit qui annule les modifications.

### Question 5

Que signifie « HEAD detached at v1 » ? Comment en sortir, et que faudrait-il faire pour y créer de nouveaux commits sans les perdre ?

**Réponse** — Je suis positionnée sur le commit du tag `v1`, sans branche active. Je reviens sur ma branche avec `git switch main` si elle s’appelle `main`. Pour conserver de nouveaux commits, je crée une branche sur place avec `git switch -c essai-v1`.

### Question 6

Pourquoi la fusion de l'étape 7 est-elle un « fast-forward » alors que celle de l'étape 8 crée un commit de fusion à deux parents ? Appuyez-vous sur la sortie de git log --graph.

**Réponse** — À l’étape 7, la branche cible est un ancêtre de la branche à intégrer. Git avance simplement son pointeur. À l’étape 8, les deux branches ont avancé séparément. Le graphe montre deux lignes qui se rejoignent sur un commit ayant deux parents.

### Question 7

Expliquez le message « ! [rejected] ... (fetch first) » et la bonne procédure pour s'en sortir. Pourquoi git push --force est-il dangereux sur une branche partagée ?

**Réponse** — Le dépôt distant contient des commits absents de ma branche. Je les récupère avec `git fetch`, j’examine les différences, puis je les intègre et je résous les éventuels conflits avant de pousser. Un envoi forcé pourrait écarter les commits du collègue de la branche partagée.

### Question 8

Après git clone, le collègue n'a pas de dossier data/. Pourquoi ? Quelles deux commandes lui redonnent le jeu de données, et que prouve la comparaison des empreintes MD5 ?

**Réponse** — Le clone récupère les fichiers suivis par Git. Dans le scénario du TP, le collègue lance `git pull` pour obtenir le nouveau pointeur puis `dvc pull` pour récupérer le CSV. J’ai retrouvé la même empreinte MD5 dans les deux copies, ce qui confirme leur concordance pour ce contrôle.

### Question 9

Il n'existe pas de « dvc commit » au sens de git commit. Qui enregistre la version des données dans l'historique, et sous quelle forme ?

**Réponse** — Git enregistre les versions successives du pointeur `.dvc` ou du fichier `dvc.lock`. DVC conserve le contenu identifié par son empreinte. Je peux donc rattacher chaque version des données à un commit Git.

### Question 10

Complétez le tableau de correspondance Git ↔ DVC de l'étape 10.

**Réponse** — Je distingue les commandes qui manipulent les données de celles qui gèrent leur historique.

| Git | Équivalent ou rôle de DVC |
| --- | --- |
| `git init` | `dvc init` |
| `git config` | `dvc config` |
| `git status` | `dvc status` |
| `git add` | `dvc add` pour la donnée, puis ajout du pointeur à Git |
| `git commit` | Historique délégué à Git |
| `git log` | Historique Git du pointeur ou de `dvc.lock` |
| `git diff` | `dvc diff` |
| `git restore` | `dvc checkout` pour restaurer le contenu référencé |
| Passage au tag `v1` | `git switch --detach v1` puis `dvc checkout` |
| `git revert` | Annulation dans Git puis `dvc checkout` |
| `git tag` | Tags gérés par Git |
| `git switch -c` et `git merge` | Branches et fusions gérées par Git, puis synchronisation des données |
| `git remote add` | `dvc remote add` |
| `git push` | `dvc push` pour le contenu |
| `git clone` | Clonage par Git puis `dvc pull` |
| `git fetch` | `dvc fetch` |
| `git pull` | `dvc pull` |
| `git rm` et `git mv` | `dvc remove` pour retirer le suivi et `dvc move` pour déplacer une donnée suivie |

<a id="tp-6"></a>

## TP 5 — Explorer les plateformes AutoML et low-code

### Question 1

Dans Orange, le kNN obtient 0,904 d'exactitude (CA) mais 0,478 de F1. Expliquez cet écart, puis pourquoi la normalisation le fait passer à 0,780.

**Réponse** — Le kNN reconnaît beaucoup de transactions normales, qui sont majoritaires. Son exactitude élevée masque les difficultés sur la fraude. Comme le montant a une grande amplitude, il domine les distances. La normalisation rééquilibre les variables et le F1 de l’énoncé passe de 0,478 à 0,780.

### Question 2

Sans « Replicable training », le F1 de la forêt aléatoire change d'une exécution à l'autre. Pourquoi est-ce un problème en MLOps ? Citez le réglage équivalent dans KNIME et dans scikit-learn / FLAML.

**Réponse** — Les tirages aléatoires changent les arbres et le score. Pour comparer mes essais, je fixe la graine dans KNIME avec « Static random seed », dans scikit-learn avec `random_state` et dans FLAML avec `seed`. Je conserve aussi le même découpage.

### Question 3

Matrice du Gradient Boosting (Orange) : 29 fraudes manquées, 15 fausses alertes. Laquelle de ces erreurs coûte le plus cher à une banque ? Quel réglage permettrait de déplacer l'équilibre ?

**Réponse** — Une fraude manquée entraîne une perte potentielle, tandis qu’une fausse alerte peut bloquer un client honnête. Les effectifs seuls ne permettent pas de comparer les coûts. Si les fraudes manquées coûtent plus cher, je baisse le seuil de décision et je mesure les alertes supplémentaires.

### Question 4

Pourquoi KNIME exige-t-il le nœud Number to String ? Quel est le geste équivalent dans Orange, et que se passe-t-il si on l'oublie ?

**Réponse** — KNIME doit reconnaître les valeurs 0 et 1 comme des catégories pour les nœuds de classification concernés. Dans Orange, je définis `fraude` comme variable catégorielle et comme cible. Sinon, elle risque d’être traitée comme une quantité à prédire par régression.

### Question 5

Comparez le composant AutoML de KNIME et FLAML : qu'est-ce qui est automatisé, qu'est-ce qui reste à votre charge, et quelle trace de la recherche chacun laisse-t-il ?

**Réponse** — KNIME regroupe la recherche et la comparaison dans un composant visuel. FLAML teste des algorithmes et leurs paramètres selon un budget. Je choisis les données, la cible, la métrique et le protocole de test. Le workflow KNIME conserve le montage et ses réglages. Le journal FLAML détaille les essais. Dans mon cas, le composant KNIME est resté bloqué au niveau du Workflow Combiner.

### Question 6

Comment versionneriez-vous fraude-tp5.ows, tp5-fraude.knwf et fraude-gb.pkcls (TP 4 et 4 bis) ? Que manque-t-il à Orange et à KNIME Analytics Platform pour servir le modèle en production ?

**Réponse** — Je placerais le workflow Orange `.ows` sous Git. Pour l’archive KNIME `.knwf` et le modèle binaire `.pkcls`, je privilégierais DVC s’ils sont volumineux ou changent souvent. Pour servir le modèle, il faut aussi un processus de prédiction accessible aux clients, un environnement reproductible et une surveillance.

### Question 7

Le réglage manuel (0,8669) et FLAML (0,8636) battent Orange et KNIME sur ce jeu. Cela remet-il en cause l'intérêt du low-code ? Pour quel public et quel usage le recommanderiez-vous ?

**Réponse** — Les scores cités dépendent du découpage et des réglages. Je recommanderais le low-code à une équipe métier pour explorer les données, visualiser les erreurs et tester rapidement une idée. Pour comparer les outils, je garderais les mêmes lignes de test et la même définition du F1.

<a id="tp-7"></a>

## TP 6 — Créer et déployer un modèle via une plateforme AutoML

### Question 1

Le modèle retenu par H2O est un Stacked Ensemble. Qu'est-ce que c'est, et qu'est-ce que cela change pour expliquer une décision à un client dont la carte a été bloquée ?

**Réponse** — Un Stacked Ensemble combine les prédictions de plusieurs modèles grâce à un autre modèle appelé méta-apprenant. Pour expliquer un blocage, je dois analyser la décision finale. L’importance des variables d’un seul arbre ne suffit pas à expliquer l’ensemble.

### Question 2

Pourquoi avoir fixé max_models, seed et exclu Deep Learning ? Qu'aurait-on perdu avec max_runtime_secs=60 (voir la slide 10 de la partie 5) ?

**Réponse** — Je fixe le nombre de modèles pour limiter la recherche et la graine pour réduire les variations. L’exclusion du Deep Learning évite une source de variabilité dans cet exercice. En 60 secondes, deux machines peuvent terminer des essais différents et sélectionner des modèles différents.

### Question 3

La latence du modèle H2O est environ 50 fois celle du modèle FLAML pour la même décision. D'où vient cet écart ? Quel modèle choisiriez-vous pour autoriser un paiement en temps réel ?

**Réponse** — H2O fait intervenir le service Java, les échanges de données et plusieurs modèles de base. Dans mes mesures, les médianes étaient de 521,6 ms pour H2O et 6,9 ms pour FLAML, soit environ 76 fois. Pour le paiement en temps réel, je privilégierais FLAML si son rappel satisfait les exigences métier.

### Question 4

À l'étape 7, que révèle le message « Object ... not found » sur l'architecture du service H2O ? Comment détecteriez-vous automatiquement cette panne (TP 7) ?

**Réponse** — Le service Python conserve une référence à un objet du cluster H2O. Après un redémarrage, cet objet peut avoir disparu alors que le serveur HTTP répond toujours. Je planifierais dans Prefect une prédiction de contrôle avec une entrée connue et une alerte en cas d’échec.

### Question 5

Le réglage manuel du TP 3 a le meilleur F1. Quel modèle déploieriez-vous en production, et sur quels critères autres que le F1 ?

**Réponse** — Je choisirais FLAML pour une première mise en service à faible latence, sous réserve de valider son taux de fraudes manquées. Mon essai FLAML du TP 6 donne un F1 de 0,8359 contre 0,8623 pour H2O. Je comparerais aussi la mémoire, le coût, la maintenance et la facilité d’explication.

### Question 6

Que faut-il conserver pour pouvoir reconstruire à l'identique le modèle H2O dans deux ans ?

**Réponse** — Je garderais les données et leur découpage, le code, les transformations, les graines, les paramètres AutoML, les versions de H2O, Java et Python, les ressources utilisées et le journal des essais. Je conserverais aussi le modèle exporté, car un nouvel entraînement peut varier.

<a id="tp-8"></a>

## TP 7 — Automatiser les workflows MLOps

### Question 1

Quelle différence de rôle entre un orchestrateur (Prefect), un outil d'automatisation low-code (Node-RED) et une chaîne d'intégration continue ?

**Réponse** — Prefect organise les tâches, leurs dépendances, les horaires et les reprises. Node-RED relie des événements à des actions dans un flux visuel. L’intégration continue vérifie le code à chaque changement, par exemple en exécutant les tests avant une fusion.

### Question 2

Le workflow échoue à 6 h du matin un lundi. Comment l'équipe l'apprend-elle, et que doit-elle trouver ? Comment Node-RED pourrait-il aider ?

**Réponse** — Je configurerais une alerte sur l’état d’échec du workflow, avec l’heure, le nom de la tâche, l’erreur, les tentatives et un lien vers les logs. Node-RED pourrait transmettre cette alerte à l’équipe. Lors de mon essai avec une profondeur de 2, le F1 est tombé à 0,2013 et la tâche de notification normale n’a pas été exécutée. Il faut donc prévoir une alerte indépendante.

### Question 3

Pourquoi avoir mis deux réessais sur la tâche de pipeline, mais aucun sur la tâche de validation ?

**Réponse** — Un accès temporairement indisponible peut réussir au deuxième ou au troisième essai. En revanche, si le score mesuré est inférieur à 0,82, répéter la même comparaison avec la même valeur donnera le même refus.

### Question 4

Le bouton du flux 1 permet à n'importe qui de relancer le réentraînement. Quels risques voyez-vous, et quelles protections ajouteriez-vous ?

**Réponse** — Des relances répétées peuvent saturer la machine ou produire plusieurs modèles concurrents. Je réserverais le bouton aux personnes autorisées, je bloquerais les lancements simultanés et je journaliserais chaque demande.

### Question 5

Expliquez l'incident de la règle « otherwise » (étape 8). Quelle leçon en tirer pour toute surveillance automatique ?

**Réponse** — Dans l’incident décrit, le texte d’une erreur réseau a suivi la branche par défaut et la transaction a été affichée comme normale. Je testerais explicitement les deux valeurs acceptées, 0 et 1, avec une branche séparée pour les erreurs et les réponses inattendues.

### Question 6

Quels avantages et quels risques voyez-vous à configurer un flux dans une interface graphique plutôt que dans un fichier versionné ? L'export JSON règle-t-il tous les problèmes ?

**Réponse** — Une interface graphique facilite la lecture du parcours et les essais rapides. Les modifications peuvent cependant être difficiles à comparer. Je versionnerais l’export JSON avec les versions des nœuds, les instructions de configuration et des tests. Les secrets restent séparés.

### Question 7

Quel événement, autre qu'une date ou un clic, pourrait déclencher le réentraînement ? Comment le détecteriez-vous ?

**Réponse** — Une baisse durable du rappel sur les fraudes confirmées pourrait déclencher un nouvel entraînement. Je comparerais le rappel récent à une référence sur plusieurs périodes avec assez de cas. Le nouveau modèle devrait encore réussir la validation avant sa promotion.

<a id="tp-9"></a>

## TP 8 — Appliquer des techniques XAI

### Question 1

Rédigez la phrase destinée à Mme Benali, puis le contrefactuel que vous lui proposeriez. Pourquoi pas « ayez 92 mois d'ancienneté » ?

**Réponse** — « Mme Benali, votre paiement de 1 800 MAD a été signalé principalement en raison de l’heure tardive et du montant. Vous pouvez demander une vérification. » Dans ma simulation, à données identiques, effectuer le paiement en journée fait passer le score de 0,6738 à environ 0,035. C’est une simulation du modèle. La cliente ne peut pas modifier immédiatement son ancienneté.

### Question 2

MDI, permutation et SHAP global donnent-ils le même classement ? Expliquez la différence sur nuit entre MDI (0,093) et permutation (0,193).

**Réponse** — Le montant arrive en tête dans les trois méthodes. Ensuite, la MDI classe l’ancienneté, la fréquence et la nuit. La permutation classe la fréquence, l’ancienneté puis la nuit. SHAP classe l’ancienneté, la nuit puis la fréquence. La MDI mesure les réductions d’impureté et peut favoriser les variables offrant beaucoup de coupures. La permutation mesure ici la baisse de F1. Les valeurs 0,093 et 0,193 ont donc des unités différentes.

### Question 3

LIME : quelles contributions sont stables, lesquelles changent de signe ? Quelle règle adopter avant de communiquer une explication à un client ?

**Réponse** — Dans mes essais LIME, le montant et la nuit gardent une contribution positive. Le signe de l’ancienneté varie notamment à 500 perturbations et celui de la fréquence à 2 000. Je répéterais l’explication avec plusieurs graines et tailles d’échantillon avant de communiquer les facteurs stables.

### Question 4

À l'étape 7, quelle information a révélé la fuite, et pourquoi un F1 de 0,93 aurait-il dû alerter ?

**Réponse** — La variable `statut_enquete` arrive largement en tête alors que son contenu n’est connu qu’après l’enquête. Le F1 de 0,9323, en forte hausse par rapport à 0,8636, m’a amenée à vérifier quand chaque information devient disponible. C’est cette vérification qui confirme la fuite.

### Question 5

La logistique avec log(montant) atteint 0,8593 contre 0,8636 pour la forêt. Quel modèle mettriez-vous en production pour bloquer des paiements, et pourquoi ?

**Réponse** — Je privilégierais la régression logistique si son rappel et ses fausses alertes restent acceptables. Son F1 est inférieur de 0,0043 seulement et ses coefficients facilitent l’explication. Avant de bloquer des paiements, je vérifierais aussi le seuil et les erreurs par groupe.

### Question 6

Le modèle ne voit pas le groupe. Pourquoi les clients honnêtes du groupe B ont-ils deux fois plus de fausses alertes ? Quelle métrique d'équité choisiriez-vous, et pourquoi ?

**Réponse** — Une variable comme l’ancienneté peut être liée au groupe et transmettre indirectement une différence. J’ai relevé 1,08 % de fausses alertes dans le groupe A et 2,13 % dans le groupe B. Je suivrais l’écart de taux de faux positifs, ici 1,05 point, car il mesure les blocages injustifiés parmi les clients honnêtes.

### Question 7

Orange partage la contribution de nuit entre deux colonnes et H2O donne des log-cotes : comment comparer honnêtement des explications venant d'outils différents ?

**Réponse** — Je compare le même dossier, la même classe et la même référence. Je regroupe les contributions des colonnes qui représentent la nuit. Pour H2O, je reconstruis le score total en log-cotes avant de le convertir en probabilité. Je compare ensuite le sens et le classement des facteurs, en précisant le modèle utilisé.

### Question 8

Le garde-fou 1 de l'étape 14 repère statut_enquete par son nom. Si la colonne fautive s'appelait montant_verifie, quel garde-fou la détecterait encore ? Calculez la part de la variable en tête.

**Réponse** — Le deuxième contrôle vérifie si une variable dépasse 60 % des importances positives. Avec les valeurs de l’énoncé, je calcule 0,754 ÷ (0,754 + 0,285 + 0,056 + 0,046 + 0,045) = 63,58 %. Le seuil est dépassé. Dans le code fourni, le premier contrôle rejette aussi tout nom absent de la liste autorisée, y compris `montant_verifie`.

### Question 9

Quels éléments de ce TP permettraient de reconstituer la décision de Mme Benali dans six mois ?

**Réponse** — Je conserverais la référence de la demande, la date, les entrées nécessaires avec accès restreint, la version du modèle, les transformations, le seuil et le score. Pour retrouver l’explication, je garderais également la méthode, sa version, ses paramètres et les données de référence.

<a id="tp-10"></a>

## TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes

### Question 1

Expliquez la différence entre une image et un conteneur à partir de l'étape 1. Après une modification de api/main.py, que faut-il faire pour que le conteneur utilise le nouveau code ?

**Réponse** — L’image contient le code, le modèle et les dépendances. Un conteneur est une instance de cette image. Comme le Dockerfile copie le code pendant la construction, après une modification je reconstruis l’image puis je recrée le conteneur à partir de cette version.

### Question 2

Pourquoi requirements.txt utilise-t-il == ? Que risquerait-on avec scikit-learn sans version, sachant que le modèle a été entraîné avec la 1.9.1 ?

**Réponse** — Avec `==`, je fixe la version utilisée pour installer chaque dépendance indiquée. Une autre version de scikit-learn peut être incompatible avec le modèle sérialisé en 1.9.1. Je conserve la version d’entraînement et je vérifie la prédiction sur une transaction connue.

### Question 3

Donnez vos deux durées de reconstruction de l'étape 9 et expliquez l'écart avec les notions de couche et de cache.

**Réponse** — J’ai mesuré 2,8 s lors de la reconstruction qui réutilisait les dépendances et 132,9 s lorsqu’il fallait les réinstaller. Copier `requirements.txt` avant le code permet à Docker de réutiliser la couche d’installation si seul le code change.

### Question 4

Quelle est la différence entre RUN et CMD ? Pourquoi --host 0.0.0.0 ? EXPOSE 8000 suffit-il à rendre le service joignable depuis votre machine ?

**Réponse** — `RUN` exécute une commande pendant la construction. `CMD` indique la commande par défaut au démarrage. L’écoute sur `0.0.0.0` rend le serveur accessible sur les interfaces du conteneur. `EXPOSE 8000` documente le port. Je dois aussi le publier pour y accéder depuis mon PC.

### Question 5

Quel est le rôle du Deployment, du Service et de l'étiquette app: fraude-api ? Que se passerait-il si le selector du Service indiquait app: fraude ?

**Réponse** — Le Deployment maintient le nombre de répliques et organise les mises à jour. Le Service fournit une adresse stable et sélectionne les pods par étiquette. Avec `app: fraude`, il ne sélectionnerait plus les pods portant uniquement `app: fraude-api` et n’aurait plus de destination valide dans cet exercice.

### Question 6

Pourquoi les pods passent-ils par 0/1 avant 1/1 ? Sans readinessProbe, que se serait-il passé pour les clients lors du déploiement de la version 2.1 ?

**Réponse** — Le pod affiche 0/1 tant que son unique conteneur n’est pas prêt, puis 1/1 après validation. Sans sonde, le trafic pourrait arriver avant le chargement du modèle. En V2.1, le chemin incorrect provoque une erreur de démarrage. Une sonde évite de diriger les clients vers une instance encore indisponible.

### Question 7

Combien d'erreurs le client a-t-il comptées pendant la mise à jour de l'étape 18 ? À quoi sert la ligne preStop ? (Facultatif : retirez-la, refaites une mise à jour et comparez.)

**Réponse** — Je n’ai pas de décompte fiable pendant la mise à jour. Les quatre délais dépassés ont été observés avant cette phase. Je ne peux donc pas conclure à zéro erreur. Le délai de `preStop` laisse le temps au routage de retirer le pod avant l’arrêt du processus, ce qui réduit le risque de couper des requêtes.

### Question 8

Remplissez le tableau « avantage / mesure obtenue » pour la cohérence (0,8899 dans les trois environnements), la portabilité (étape 10) et l'évolutivité (étapes 15 à 17).

**Réponse** — Pour le même dossier, j’ai obtenu 0,6738 dans mes trois environnements. La valeur de 0,8899 correspond à l’exemple du sujet.

| Avantage | Observation |
| --- | --- |
| Cohérence | Même score de 0,6738 sous Python, Docker et Kubernetes avec kind. |
| Portabilité | Après export et rechargement de l’archive de 150,90 Mio, j’ai retrouvé le même identifiant d’image, `71830929e208`. |
| Évolutivité | Avec deux pods, j’ai compté 80 et 61 réponses. Avec quatre pods, j’en ai compté 21, 18, 19 et 18. Les appels ont été répartis entre les répliques. Les deux séries ne suffisent pas pour calculer un gain de débit. |

<a id="tp-11"></a>

## TP 10 — Construire, déployer et sécuriser l'API REST du modèle

### Question 1

Pour montant=abc, Flask a répondu 500 et FastAPI 422 (étape 2). Lequel aide le développeur de l'application cliente, et pourquoi ?

**Réponse** — FastAPI m’aide davantage avec le code 422. La réponse indique le champ `montant` et précise qu’un nombre est attendu. Le code 500 de Flask indique une erreur interne sans guider la correction de la saisie.

### Question 2

Expliquez la différence entre les codes 404, 405 et 422 obtenus à l'étape 4.

**Réponse** — J’ai obtenu 404 sur l’ancienne route `/predict`, 405 avec GET sur `/v1/predict` qui attend POST, et 422 avec une requête POST dont le corps contient une valeur invalide ou un champ interdit.

### Question 3

Donnez vos deux médianes de l'étape 6 et leur rapport. Pourquoi les cinq tests de l'étape 5 passent-ils quand même avec main_lent.py ? Quel type de test aurait détecté le problème ?

**Réponse** — Avec 200 requêtes et un client sur 127.0.0.1, j’ai mesuré 43,3 ms en chargement unique et 99,9 ms avec rechargement à chaque appel. La seconde médiane est 2,31 fois plus élevée. Les cinq tests fonctionnels vérifient les réponses sans imposer de durée maximale. Un test de charge avec un seuil sur la médiane ou le p95 aurait révélé la régression.

### Question 4

Donnez vos deux débits de l'étape 7. Avec --workers 2, la limite de 60 requêtes par minute de l'étape 13 est-elle encore respectée exactement ? Pourquoi ?

**Réponse** — Avec 400 requêtes et 20 clients, j’ai obtenu 19 requêtes/s avec un worker et 47 avec deux. Chaque processus possède son compteur en mémoire. Une même clé pourrait donc atteindre 120 requêtes sur une minute si les appels se répartissent entre les deux processus. Pour garantir un quota global, je centraliserais le compteur avec une mise à jour atomique.

### Question 5

L'espion de l'étape 9 a lu la clé admin. Une clé de 43 caractères aléatoires aurait-elle été protégée en HTTP ? Que faut-il donc toujours combiner ?

**Réponse** — En HTTP, la clé circule en clair quelle que soit sa longueur. Une clé longue et aléatoire réduit le risque de devinette. Je la combine avec HTTPS et la vérification du certificat pour protéger les échanges.

### Question 6

À l'étape 10, les 14 essais reçoivent 401 avant d'être comptés par limiter_debit. Un attaquant peut donc essayer des millions de clés. Proposez une protection.

**Réponse** — Je limiterais aussi les tentatives avant l’authentification, au niveau de la passerelle. Je suivrais les échecs répétés par source, avec des délais progressifs et des alertes. Je garderais en parallèle le quota par clé valide.

### Question 7

Pourquoi .env figure-t-il à la fois dans .gitignore et dans .dockerignore ? Où placer la clé en production ?

**Réponse** — `.gitignore` évite d’ajouter le fichier local à Git. `.dockerignore` l’exclut du contexte de construction. En production, je fournirais la clé au démarrage depuis un gestionnaire de secrets, avec des droits limités et une procédure de rotation.

### Question 8

Le brouillon a renvoyé une probabilité pour nuit = 7 (étape 12). Pourquoi est-ce plus dangereux qu'une erreur 500 ?

**Réponse** — Une probabilité plausible peut être utilisée pour bloquer ou autoriser une transaction malgré une entrée incohérente. Une erreur 500 signale au moins que le traitement a échoué. Je limite `nuit` à 0 ou 1 et je renvoie 422 si cette règle est violée.

### Question 9

Parmi les 8 pratiques, lesquelles sont assurées par le code de l'API, et lesquelles par la façon de la déployer (serveur, conteneur, réseau) ?

**Réponse** — Dans le code, je vérifie la clé (2), je valide les entrées (4), je limite le débit (5), je contrôle les erreurs retournées (6) et je produis les journaux (8). Au déploiement, je configure HTTPS (1), l’injection des secrets (3) et l’utilisateur sans privilèges (7). Le déploiement complète aussi le quota global, la désactivation du débogage et la collecte des logs.

<a id="tp-12"></a>

## TP 11 — Applications web et mobile pour le modèle : Flask, Django, Flutter ou React Native

### Question 1

Avec la version 1 du site Flask, un montant de -5 donne un verdict. Pourquoi le modèle ne proteste-t-il pas ? À quels endroits du projet vérifie-t-on maintenant les données ?

**Réponse** — Le modèle accepte un nombre négatif comme une valeur numérique et applique ses règles. Dans la première version de Flask, il a même rendu un verdict pour −5. Je contrôle désormais la saisie dans l’interface, je la vérifie côté serveur dans Flask ou dans le formulaire Django, et l’API impose aussi ses contraintes avec Pydantic.

### Question 2

Le site Flask charge model.pkl, le site Django appelle l'API. Comparez les deux approches quand une nouvelle version du modèle est livrée.

**Réponse** — Avec Flask, je remplace le fichier local et je recharge le modèle dans chaque instance. Avec Django, je mets à jour le modèle dans le service de prédiction. Tant que le contrat HTTP reste compatible, Django et l’application mobile continuent d’utiliser le même point d’accès.

### Question 3

Dans Django, à quoi servent models.py, forms.py, views.py, urls.py et admin.py ? Que garde la base du site que le journal de l'API ne garde pas, et pourquoi ?

**Réponse** — `models.py` décrit les données enregistrées, `forms.py` valide la saisie, `views.py` traite la demande, `urls.py` associe les chemins aux vues et `admin.py` configure l’administration. Django conserve les valeurs saisies et le résultat pour consulter le dossier. Le journal de l’API contient surtout la référence, la version, le score et la durée. J’ai retrouvé la référence `b3626ca1` avec une durée de 48,4 ms.

### Question 4

Pourquoi l'application dans le navigateur (ports 8081 et 8082) a-t-elle besoin de CORS, alors que le site Django ou l'application sur un téléphone n'en ont pas besoin ? Que faire si une nouvelle page web tourne sur le port 8090 ?

**Réponse** — Le navigateur applique la politique de même origine. Les ports 8081 et 8000 correspondent à deux origines différentes. L’appel du serveur Django et celui d’une application native ne sont pas soumis à cette règle du navigateur. Pour une page de confiance sur 8090, j’ajoute son origine exacte à `ORIGINES_WEB`, puis je recharge la configuration et je teste la requête préalable.

### Question 5

Que désigne localhost dans l'émulateur Android ? Pourquoi 10.0.2.2 échoue-t-il dans Chrome, et comment kIsWeb règle-t-il le problème ? Quelle adresse met-on pour un vrai téléphone ?

**Réponse** — Dans l’émulateur, `localhost` désigne l’émulateur. L’adresse spéciale `10.0.2.2` y donne accès au PC hôte. Dans Chrome sur le PC, j’utilise `localhost`. Flutter distingue le Web avec `kIsWeb`. Pour mon application React Native, je peux utiliser `Platform.OS`. Sur un téléphone connecté au même Wi-Fi, j’utilise l’adresse locale du PC, qui était `10.22.124.56` pendant le TP, avec le port 8000.

### Question 6

Pourquoi teste-t-on la couche service (étape 12) avant d'écrire l'écran ? Que se passerait-il au cas 5 sans délai d'attente ?

**Réponse** — J’ai testé le service séparément pour distinguer les erreurs réseau des problèmes d’affichage. J’ai vérifié la prédiction, la saisie invalide, la clé incorrecte, le service arrêté et le serveur muet. Dans le dernier cas, le message est arrivé après 3 007 ms. Sans limite explicite, l’attente pourrait durer beaucoup plus longtemps.

### Question 7

Citez les quatre états de l'écran et expliquez pourquoi le bouton est désactivé pendant l'appel.

**Réponse** — Les quatre états sont la saisie initiale, le chargement, le résultat et l’erreur. Je désactive le bouton pendant la requête pour éviter les doubles envois, les enregistrements en double et les résultats qui arrivent dans le désordre.

### Question 8

À l'étape 15, l'API est passée d'uvicorn à un conteneur sans modification des applications. Qu'est-ce qui l'a rendu possible ?

**Réponse** — J’ai conservé la même adresse côté client, le port 8000, la route `/v1/predict`, l’authentification et le format JSON. Docker publie le port de l’API. Pour le dossier Benali, j’ai retrouvé une probabilité de 0,6738 avec le modèle 1.0.0.

### Question 9

La clé de démonstration du TP 11 est lue par Django dans .env, mais écrite dans la configuration de l'application mobile. Dans quel cas reste-t-elle secrète ? Que mettre en place pour une application grand public ?

**Réponse** — La clé peut rester privée côté Django si elle est conservée sur le serveur et absente des réponses et des logs. Une clé intégrée au code distribué aux utilisateurs est récupérable. Pour une application publique, j’utiliserais une authentification par utilisateur, des jetons de courte durée et un serveur qui conserve les secrets du service.

### Question 10

Android refuse le HTTP en clair par défaut. Que faut-il changer avant de publier l'application, côté API et côté application ?

**Réponse** — Je publierais l’API en HTTPS avec un certificat valide pour son domaine. Dans l’application, je remplacerais l’URL locale par cette adresse HTTPS, je retirerais les exceptions de développement pour le trafic en clair et je testerais la version de diffusion sur un appareil réel.

<a id="tp-13"></a>

## TP de synthèse - Projet « Médicaments » : des données réelles au modèle servi

### Question 1

Pourquoi la régression logistique échoue-t-elle ici alors que les méthodes à base d'arbres réussissent ? Appuyez-vous sur la nature des variables.

**Réponse** — La régression logistique simple combine les variables de façon linéaire dans les log-cotes. Or l’effet du prix peut dépendre du dosage et du nombre de laboratoires qui commercialisent la molécule. Les arbres apprennent directement des seuils et des combinaisons de ce type, ce qui peut expliquer leur avantage dans l’exercice.

### Question 2

Votre meilleure variable construite utilise-t-elle une information qui serait disponible pour un médicament entièrement nouveau ? Qu'est-ce que cela implique pour le modèle en production ?

**Réponse** — Je prendrais comme exemple le nombre de laboratoires distincts qui commercialisent la même molécule. Pour un nouveau médicament, ce nombre dépend de l’historique disponible à la date de prédiction. Pour une molécule inédite, je prévoirais une valeur de repli et un indicateur de nouveauté. Je calculerais cette information uniquement à partir des données antérieures autorisées.

### Question 3

Le fichier contient des lignes presque identiques (même médicament, codes-barres différents). Quel risque cela fait-il courir à un découpage aléatoire entre entraînement et test ? Comment le mesurer ?

**Réponse** — Des présentations presque identiques peuvent se retrouver dans les deux lots. Le F1 risque alors de surestimer la capacité à généraliser. Je comparerais le découpage aléatoire à un découpage par molécule avec `GroupShuffleSplit`, puis je mesurerais l’écart de F1 sur plusieurs graines.

### Question 4

Que se serait-il passé, dans une chaîne automatisée, si le pipeline refusé s'était terminé avec le code de sortie 0 ?

**Réponse** — Le code de sortie 0 aurait signalé une réussite à l’orchestrateur. Les étapes suivantes auraient pu continuer malgré un F1 inférieur à 0,75. Je renverrais un code non nul et je bloquerais séparément l’enregistrement du modèle refusé.

### Question 5

Lors du retour arrière, qu'est-ce qui a changé côté serveur et qu'est-ce qui n'a pas changé côté application ?

**Réponse** — Le retour arrière réaffecte l’alias de production à la version précédente. Le serveur doit recharger cette version pour la servir. L’application conserve la même adresse, le même format de requête et le même traitement de la réponse tant que le contrat reste compatible.

### Question 6

Les données datent de 2014. Citez deux raisons concrètes pour lesquelles ce modèle se dégraderait sur le référentiel d'aujourd'hui, et dites comment vous le détecteriez.

**Réponse** — Les prix et les règles de remboursement peuvent évoluer. De nouvelles molécules et de nouveaux génériques peuvent aussi modifier la composition du catalogue. Je surveillerais les distributions de prix, les taux de remboursement et la proportion de molécules inédites. Avec les étiquettes récentes, je recalculerais le F1 et le rappel des génériques.
