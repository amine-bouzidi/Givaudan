# Umi — Compte rendu journalier Data/IA

**Date :** lundi 30 novembre 2026  
**Projet :** Umi — assistant conversationnel de recommandation d'arômes alimentaires  
**Périmètre :** données, indexation sémantique, API, modèle de langage, tests et évaluation  
**Équipe :** équipe Data/IA du projet Umi

> **Principe directeur :** une recommandation doit rester rattachée au catalogue local. Les critères exacts sont vérifiés dans PostgreSQL, tandis que ChromaDB fournit un classement sémantique. Les données commerciales et de démonstration ne doivent pas être présentées comme des références Givaudan authentifiées.

## 1. Contexte et objectifs

Umi aide un utilisateur à préciser son besoin aromatique puis propose des arômes issus d'un catalogue de démonstration.

Le cœur du système comprend :

- un **référentiel PostgreSQL** de 201 arômes synthétiques ;
- une **indexation vectorielle** dans ChromaDB avec `nomic-embed-text` ;
- une **détection de critères** pour la famille, l'application, la sucrosité, la tenue à la chaleur et les certifications ;
- un **filtrage SQL** des contraintes exactes ;
- une **génération conversationnelle** avec `qwen2.5:1.5b` ;
- une **API FastAPI** exposant `/health`, `/aromes`, `/search` et `/ask`.

Les livrables du projet ont été organisés en deux jeux d'évaluation :

- le jeu du jeudi, centré sur les données, le retrieval et les filtres ;
- le jeu du vendredi, comparant les réponses Qwen sans RAG et les réponses `/ask` avec RAG.

## 2. Synthèse opérationnelle

| Chantier | État au 30/11 au soir | Résultat vérifié |
|---|---|---|
| Catalogue de démonstration | **DISPONIBLE** | 201 lignes PostgreSQL, toutes marquées synthétiques |
| Pipeline d'indexation | **FONCTIONNEL** | PostgreSQL → texte descriptif → Ollama embeddings → ChromaDB |
| Détection des critères | **FONCTIONNEL** | famille et application testées sur le jeu de 30 cas |
| Retrieval vectoriel | **FONCTIONNEL** | recherche limitée aux documents dont `source_type = arome` |
| Filtrage SQL | **FONCTIONNEL** | contraintes familiales, applicatives, numériques et thermiques |
| Qualification conversationnelle | **FONCTIONNEL** | Qwen choisit le prochain champ manquant parmi une liste fermée |
| API `/ask` | **TESTÉE EN LOCAL** | statut, réponse, sources structurées et suggestions |
| Cache des réponses | **DÉVELOPPEMENT SIGNALÉ** | un cache a été réalisé par un camarade ; ses fichiers et procédures doivent être intégrés au compte rendu final |
| Évaluation sur 30 cas | **ARCHIVÉE** | résultats du 13/11 enregistrés dans les livrables |
| Modèle publié | **NON DÉMONTRÉ** | aucun fine-tuning ni endpoint distant livré |
| Déploiement public | **NON DÉMONTRÉ** | aucune plateforme externe vérifiée |

## 3. État d'avancement global

| Domaine | État initial | État actuel | Reste ouvert |
|---|---|---|---|
| Données | Catalogue SQL disponible | 201 arômes structurés, provenance synthétique identifiée | remplacer les données fictives par des données métier validées |
| Recherche | Modèle d'embeddings configuré | index ChromaDB de 208 documents : 201 arômes + 7 documents de connaissance | constituer un jeu aveugle et indépendant |
| Génération | Qwen configuré localement | sortie structurée, historique limité à 24 messages | réduire fortement la latence |
| API | routes locales disponibles | `/ask`, `/search`, `/aromes` et `/health` | tester un déploiement réseau |
| Qualité | livrables initiaux | 30 cas, comparaison V1/V2, métriques et limites documentées | validation métier et évaluation humaine |
| Conversation | logique de qualification | choix, mélange, volumes, commandes séparées et volumes minimums testés | parcours complet sur plusieurs utilisateurs réels |

## 4. Travaux techniques vérifiés

### Fonctionnement du cœur IA

1. `ingest.py` lit `public.food_aromas` depuis PostgreSQL.
2. Chaque arôme est transformé en texte descriptif contenant ses attributs.
3. `nomic-embed-text` calcule les embeddings.
4. ChromaDB conserve les vecteurs avec les métadonnées `source_type`, `source_id` et `is_synthetic`.
5. `/ask` concatène l'historique utile, détecte les critères manquants et recherche les candidats.
6. PostgreSQL applique les contraintes exactes.
7. `qwen2.5:1.5b` écrit la réponse ou choisit le prochain critère de qualification.
8. `/ask` renvoie le statut, le texte, les sources et les suggestions.

La chaîne principale est :

```text
PostgreSQL
  -> ingest.py
  -> nomic-embed-text
  -> ChromaDB
  -> filtres SQL
  -> qwen2.5:1.5b
  -> FastAPI /ask
```

### Dernière modification locale non encore intégrée

Le dépôt contient actuellement deux modifications locales non commitées :

- extension du détecteur d'applications dans `api.py` ;
- ajout d'un test couvrant les applications du catalogue dans `tests/test_conversation_rag.py`.

Les applications ajoutées couvrent notamment :

- pâtisserie ;
- assaisonnements ;
- plats préparés ;
- sauces ;
- snacks ;
- soupes ;
- chocolat.

Cette modification est cohérente avec les valeurs du catalogue et améliore la couverture de la détection applicative.

## 5. Qualité et gouvernance des données

Le catalogue contient :

- 201 lignes ;
- 201 identifiants distincts ;
- 201 lignes marquées `is_synthetic=true` ;
- six familles aromatiques ;
- 13 applications ;
- une collection ChromaDB contenant 208 documents.

Les contrôles effectués montrent notamment :

- aucun doublon de variante sur `nom + famille + applications` ;
- champs principaux toujours renseignés ;
- 76 arômes à tenue élevée ;
- 100 à tenue moyenne ;
- 25 à tenue faible ;
- certifications commerciales absentes du jeu ;
- prix, délais et volumes minimums fictifs.

### Provenance

Selon le porteur du projet, le jeu synthétique serait issu d'un brief réel puis généré à partir de familles publiques Givaudan. Le brief source n'est pas inclus dans le dépôt, et cette provenance n'a pas été vérifiée indépendamment.

Chaque réponse doit donc conserver les avertissements suivants :

- les arômes sont des données de démonstration ;
- les identifiants ne sont pas des SKU authentifiés ;
- les prix et délais ne sont pas contractuels ;
- aucune recommandation n'est une formule industrielle validée.

## 6. Évaluation sur 30 cas

Le jeu `livrables_jeudi/cas_reference_30.jsonl` contient cinq cas par famille aromatique. Il vérifie les cibles, la famille, l'application, la sucrosité et la tenue à la chaleur lorsque celle-ci est demandée.

### Résultats du jeudi

| Mesure | Résultat |
|---|---:|
| Cas | 30 |
| Détection de famille | 100 % — 30/30 |
| Détection d'application | 100 % — 30/30 |
| Cible dans le top 4 vectoriel | 56,7 % — 17/30 |
| MRR vectoriel top 4 | 0,344 |
| Cible dans le top 4 après filtres SQL | 100 % — 30/30 |
| Conformité des résultats SQL aux critères | 100 % |
| Latence embedding + retrieval + SQL : moyenne | 389,60 ms |
| Latence embedding + retrieval + SQL : médiane | 375,02 ms |
| Latence embedding + retrieval + SQL : p95 | 543,44 ms |

Ces chiffres proviennent de `livrables_jeudi/metriques_30.json`. Le parcourt complet Qwen n'a pas été exécuté sur les 30 cas dans cette évaluation.

### Comparaison V1/V2 du vendredi

V1 désigne Qwen utilisé seul, sans catalogue récupéré. V2 désigne `POST /ask` avec le RAG et les sources structurées.

| Mesure | V1 — modèle seul | V2 — `/ask` avec RAG |
|---|---:|---:|
| Libellé exact de la cible dans la réponse | 0/30 — 0 % | 29/30 — 96,7 % |
| Statut `recommendations_ready` | Non applicable | 30/30 |
| Cible présente dans les sources | Non applicable | 29/30 — 96,7 % |
| Sources conformes aux critères | Non applicable | 90/90 — 100 % |
| Sources marquées synthétiques | Non applicable | 90/90 — 100 % |
| Latence moyenne | 5,99 s | 31,91 s |
| Latence médiane | 5,26 s | 33,02 s |
| Latence p95 | 11,58 s | 43,63 s |

Ces résultats proviennent de :

- `livrables_vendredi/metriques_api_ask.json` ;
- `livrables_vendredi/metriques_sans_rag.json` ;
- `livrables_vendredi/resultats_api_ask.json` ;
- `livrables_vendredi/resultats_sans_rag.json`.

Le périmètre des latences est différent : la mesure V1 porte sur l'appel direct au modèle, tandis que la mesure V2 porte sur toute la chaîne HTTP `/ask`.

## 7. Tests et validation 

La suite locale a été exécutée aujourd'hui :

```text
python -m unittest discover -s tests -v
```

Résultat :

- **33 tests exécutés** ;
- **33 tests réussis** ;
- durée : 0,056 s ;
- aucune erreur ni échec.

Les tests couvrent notamment :

- détection famille/application ;
- filtres SQL ;
- tri par similarité cosinus ;
- sortie structurée des sources ;
- qualification progressive ;
- historique conversationnel ;
- sélection d'un ou plusieurs arômes ;
- commandes séparées ;
- mélanges et proportions ;
- volumes minimums ;
- réponse de repli lorsque les critères exacts ne donnent aucun résultat.

## 8. Qualité des réponses

Les mesures disponibles permettent d'évaluer :

- la pertinence de retrieval ;
- le respect des contraintes ;
- la présence de la cible ;
- le statut de la réponse ;
- la provenance synthétique ;
- la latence ;
- la capacité du modèle seul à retrouver le nom exact d'un produit.

Les mesures ne valident pas encore :

- une qualité commerciale auprès d'un parfumeur ou d'un spécialiste Givaudan ;
- la pertinence sémantique des reformulations ;
- la qualité sur des phrases réelles non incluses dans le jeu ;
- la latence en production ;
- la fidélité aux données vérifiées ;
- la valeur d'une formule industrielle.

Dans le jeu actuel, le libellé exact est une métrique volontairement stricte : une bonne paraphrase n'est pas comptée comme une réussite pour le modèle sans RAG.

## 9. API et contrats

Le contrat proposé par l'application comprend :

- `GET /health` ;
- `GET /aromes` ;
- `POST /search` ;
- `POST /ask` ;
- Swagger sur `/docs` ;
- schéma OpenAPI sur `/openapi.json`.

`/ask` renvoie principalement :

- `question` ;
- `status` ;
- `answer` ;
- `model` ;
- `sources` ;
- `suggestions`.

Les sources contiennent les champs utiles au front-end : identifiant, nom, famille, notes, applications, sucrosité, tenue à la chaleur, prix, délai et caractère synthétique.

## 10. Historique Git vérifié

La branche active est `main`.

Les derniers commits connus sont :

| Commit | Date | Auteur | Objet |
|---|---|---|---|
| `189e89d` | 13/11/2026 | amine-bouzidi | livrables API du vendredi |
| `e9870b0` | 12/11/2026 | amine-bouzidi | livrables data du jeudi |
| `fa8bda2` | 12/11/2026 | amine-bouzidi | préparation de l'API pour l'intégration |
| `72a16bf` | 12/11/2026 | amine-bouzidi | dépendances |
| `b0410ce` | 12/11/2026 | Wafi Bouimedj | amélioration du filtre de sucrosité |

Au 30 novembre, `api.py` et `tests/test_conversation_rag.py` présentent des modifications locales non commitées.

## 11. Difficultés rencontrées

| Difficulté | Impact | Solution ou mesure en place |
|---|---|---|
| Données synthétiques | risque de confusion avec un catalogue réel | balisage `is_synthetic=true`, avertissements et limites documentées |
| Champs commerciaux non vérifiés | risque d'offre ou de formulation erronée | les valeurs sont exclues de toute utilisation commerciale |
| Latence Qwen élevée | mauvaise expérience locale sur les 30 appels | latences archivées ; un mécanisme de cache est déjà développé par un camarade et doit être identifié dans la version finale du rapport |
| Jeu de référence limité | faible portée de la mesure | protocole reproductible mais jeu explicitement synthétique |
| Retrieval vectoriel imparfait | cible seulement présente dans 56,7 % du top 4 brut | filtres SQL pour ramener la cible à 100 % du top 4 |
| Modèle sans RAG | aucune cible exacte retrouvée sur les 30 cas | comparaison conservée comme preuve de l'apport du catalogue |
| Résultats non indépendants | possibilité de biais | jeu aveugle et cas réels à constituer |

## 12. Limites actuelles

- aucune validation d'expert métier sur les propriétés aromatiques ;
- aucune preuve de fine-tuning ou de modèle publié ;
- aucun test de charge ;
- aucune mesure réseau depuis une plateforme distante ;
- échantillon limité à 30 demandes synthétiques ;
- tests end-to-end Qwen non exécutés sur les 30 cas dans le livrable du jeudi ;
- latence `/ask` observée sur une seule machine locale ;
- la cible exacte peut manquer dans une réponse malgré une alternative pertinente ;
- les sources synthétiques représentent 100 % du catalogue testé ;
- les résultats peuvent varier avec la version du modèle, Ollama et la configuration locale.

## 13. Prochaines étapes proposées

1. Commiter la nouvelle couverture du détecteur d'applications.
2. Documenter les fichiers, la portée et les règles d'invalidation du cache déjà développé.
3. Ajouter l'origine de la réponse : `cache`, `direct` ou `fallback`.
4. Séparer les latences d'embedding, retrieval, SQL et génération.
5. Tester les garde-fous contre les hallucinations de prix, délais, certifications et formulations.
6. Constituer un jeu de cas indépendant avec des demandes réelles ou saisies par des utilisateurs.
7. Faire relire les familles, applications, sucrosités et arbitrages métier par un expert Givaudan.
8. Remplacer les valeurs synthétiques par des données validées avant toute offre commerciale.
9. Déployer l'API dans un environnement cible et mesurer la latence réseau.
10. Exécuter une évaluation end-to-end réelle sur les 30 cas avec Qwen.

## 14. Méthode de vérification

Les informations de ce rapport ont été vérifiées à partir de :

- l'état Git local ;
- les fichiers source `api.py`, `rag.py`, `ingest.py`, `config.py` ;
- les livrables jeudi et vendredi ;
- les métriques JSON archivées ;
- les fichiers CSV/JSON contenant les réponses ;
- l'exécution locale de la suite unittest ;
- les commits présents sur la branche `main`.

Les chiffres de l'évaluation API et de comparaison V1/V2 proviennent d'exécutions archivées du 13 novembre 2026. Ils ne constituent pas une nouvelle exécution effectuée le 30 novembre.
