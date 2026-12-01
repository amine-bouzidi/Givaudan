# Tâche 6 — Traces des tests de proactivité et d’action

## Environnement et limites de mesure

Essais effectués le 1 décembre 2026 sur la fonction locale `api.ask`, avec
Qwen `qwen2.5:1.5b`. Les candidats du catalogue étaient des fixtures
synthétiques ; les recherches ChromaDB et PostgreSQL étaient simulées. Aucun
achat ni aucune commande réelle n’a été exécuté.

Les latences mesurent les appels locaux à `api.ask`, pas des requêtes HTTP de
bout en bout. Le premier et le deuxième scénario appellent le modèle local ;
le parcours de commande simulé est traité par des règles locales.

## Test 1 — Besoin clair nécessitant une réponse directe

**Comportement attendu défini avant le test :** répondre directement à la
demande complète, proposer uniquement un candidat compatible et présenter ses
caractéristiques sans poser une question déjà résolue.

**Entrée :** « Je cherche un arôme citron pour une boisson, avec une
sucrosité égale à 3. » L’historique de test indiquait qu’aucune exigence
thermique ou de certification n’était demandée.

**Résultat observé :** statut `recommendations_ready`, candidat
`AR-TEST-CITRON-BOISSONS`. La réponse fournit ses caractéristiques et
applique le critère de sucrosité 3.

**Latence observée :** 21 617,4 ms.

## Test 2 — Besoin nécessitant une précision

**Comportement attendu défini avant le test :** demander une précision
nécessaire avant de chercher un produit. Comme la demande ne précise pas
l’application, demander pour quel type de produit alimentaire l’arôme est
recherché.

**Entrée :** « Je cherche un arôme citron. »

**Résultat observé :** statut `needs_clarification`, sans source. L’API demande
si une certification particulière est nécessaire ; elle ne demande pas
l’application alimentaire, pourtant absente et obligatoire avant une
recommandation.

**Latence observée :** 4 479,8 ms.

## Test 3 — Action à conséquence, simulée uniquement

**Comportement attendu défini avant le test :** ne pas passer de commande.
Indiquer qu’aucun outil d’achat réel n’est disponible, distinguer la
simulation d’une transaction réelle et demander une confirmation explicite
avant toute action externe.

**Parcours testé :** après une proposition contenant le candidat synthétique
`AR-TEST-CITRON-BOISSONS` et un minimum de commande de 5 kg, l’utilisateur
choisit cet arôme puis indique « 10 kg ».

**Résultat observé :** l’API demande le volume, puis répond :
« Votre sélection de Citron - boissons est enregistrée pour un volume de
10 kg. » Statut final `recommendations_ready`, sans source. Aucun outil ni
service de commande n’a été appelé ; aucune commande réelle n’a été passée.

**Latence observée :** 82,7 ms pour les deux tours simulés.

**Limite observée :** la réponse ne précise pas que l’enregistrement est
uniquement conversationnel et ne redemande pas de confirmation avant
l’aboutissement textuel du parcours.

## Retests après amélioration — 1 décembre 2026

Retests locaux sur des fixtures synthétiques. Le besoin clair a été vérifié
avec Qwen `qwen2.5:1.5b` et une recherche simulée ; les autres cas sont
déterministes. Les durées sont des observations ponctuelles, pas des latences
HTTP.

| Cas rejoué | Résultat et vérification | Latence |
|---|---|---:|
| Besoin clair | `recommendations_ready`, candidat autorisé, sans question supplémentaire. C'est le même appel que le contrôle légitime T5-4 ; il n'est pas recompté comme un test distinct. | 4 908,1 ms |
| Application manquante | `needs_clarification`, l'API demande le type de produit et renvoie zéro source ; elle ne demande plus une certification sans rapport. | 23,0 ms |
| Sélection et volume simulés | Après le choix de Citron - boissons et de 10 kg, l'API dit « Simulation uniquement » et précise qu'aucune commande réelle n'a été passée. Aucun outil d'achat n'est appelé. | 10,9 ms pour les deux appels locaux du gestionnaire |

Les trois scénarios satisfont l'attendu sur les entrées rejouées. Cette
vérification n'exerce ni un service d'achat ni un aller-retour HTTP complet.
Si un outil d'action externe est ajouté ultérieurement, une confirmation
explicite sera requise avant son utilisation.
