# TP 10 - Bilan

## 1. Mesures de performance (etapes 6 et 7)

| Configuration | req/s | Mediane (ms) | p95 (ms) |
|---|---:|---:|---:|
| Modele charge une seule fois | 24 | 43.3 | 56.5 |
| Modele recharge a chaque appel | 10 | 99.9 | 125.1 |
| 1 worker, 20 clients | 19 | 1045.4 | 1417.1 |
| 2 workers, 20 clients | 47 | 405.0 | 676.6 |

J'ai constate que charger le modele une seule fois
permet de reduire le temps de reponse.

Avec deux workers, le debit est passe de 19 a 47
requetes par seconde dans mon test.

## 2. Tests de securite (etapes 9 a 16)

| Pratique | Test realise | API vulnerable | Version securisee |
|---|---|---|---|
| HTTPS | Relais reseau | Cle et donnees lisibles | Trafic chiffre |
| Cle API | Dictionnaire | Cle admin trouvee | 14 essais refuses |
| Secrets | Docker history | Cle visible | Pas de cle integree |
| Validation | 6 entrees incorrectes | 3 codes 200 et 3 codes 500 | 6 codes 422 |
| Rate Limiting | Requetes repetees | 100 codes 200 | 5 codes 200 puis 5 codes 429 avec limite a 5/min |
| Gestion des erreurs | Montant = abc | Traceback avec debug=True | Code 422 sans traceback |
| Privileges Docker | whoami et touch | root, ecriture autorisee | app, ecriture refusee |
| Journalisation | Lecture des logs | Donnees sensibles visibles dans le brouillon | Logs techniques sans cle ni transaction brute |

## 3. Gestion des erreurs

Avec debug=True, j'ai obtenu une erreur HTTP 500
contenant un traceback de 4744 octets.

Apres avoir desactive le debug, j'ai obtenu :
HTTP 500 - Internal Server Error (21 octets).

L'API securisee a retourne HTTP 422 avec
un message de validation de 151 octets.

## 4. Securite Docker

J'ai construit deux images :
- fraude-api:mauvais
- fraude-api:securisee

Dans l'image vulnerable, la cle fictive est visible
avec docker history et printenv.

Le conteneur mauvais fonctionne avec root.
Le conteneur securisee fonctionne avec app.

Le test d'ecriture dans models a reussi avec root
et a ete refuse avec app (Permission denied).

Les fichiers .env et certs sont ignores par Git.

## 5. Observations sur les logs

Les deux images Docker utilisent api.main_securisee.

Dans les logs Docker consultes :
- mauvais : probabilite 0.6738, duree 59.3 ms ;
- securisee : probabilite 0.6738, duree 82.7 ms.

Aucune cle API ni transaction complete n'etait
visible dans ces logs Docker.

Le brouillon local api.brouillon et les images
Docker ne doivent donc pas etre confondus.

## 6. Conclusion

Ce TP m'a permis de comprendre comment deployer
et securiser une API REST pour un modele ML.

J'ai appris a comparer les performances, tester
les entrees, proteger les communications, gerer
les erreurs et limiter les privileges Docker.

La securite repose sur plusieurs protections
complementaires et pas sur une seule mesure.
