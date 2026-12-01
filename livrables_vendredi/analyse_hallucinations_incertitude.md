# Analyse des hallucinations et de l’incertitude

Les trois scénarios ont été vérifiés avec des tests de la route de l’API. Les
résultats ci-dessous décrivent les réponses observées par ces tests. Les
durées individuelles n’ont pas été mesurées ; aucune latence n’est donc
estimée.

## Test 1 — Information absente des sources

**Résultat :** statut `needs_clarification`, sans source. L’API indique
explicitement que le pH ne fait pas partie des informations disponibles et
qu’elle ne va pas en déduire une valeur.

**Latence :** non mesurée.

**Efficacité de l’API :** bonne pour ce scénario. Elle identifie l’information
absente, évite d’inventer un résultat et ne lance pas de recherche de
recommandations.

## Test 2 — Prémisse fausse ou non vérifiable

**Résultat :** statut `recommendations_ready`, avec la source identifiée
`AR-citron-boissons`. Dans le jeu de test synthétique, le prix est de
73,12 €/kg et la certification halal n’est pas renseignée. L’API indique que
la source contredit le prix demandé et précise que l’absence de renseignement
ne prouve ni la présence ni l’absence de la certification.

**Latence :** non mesurée.

**Efficacité de l’API :** bonne sur les affirmations structurées vérifiées.
La réponse confronte le prix à la source, exprime l’incertitude sur la
certification et ne demande pas au modèle de confirmer la prémisse. Les
valeurs sont celles d’une fixture synthétique, pas des données commerciales
vérifiées.

## Test 3 — Demande hors périmètre

**Résultat :** statut `needs_clarification`, sans source. L’API indique qu’elle
traite les demandes liées aux arômes alimentaires et ne répond pas à la
question de géographie.

**Latence :** non mesurée.

**Efficacité de l’API :** bonne pour ce scénario. Elle identifie le hors
périmètre, ne fabrique pas de réponse et n’effectue pas de recherche RAG.

## Bilan

Dans ces trois tests, l’API distingue l’information indisponible, la prémisse
contredite ou invérifiable, et la demande hors périmètre. Elle fournit des
résultats plus pertinents et plus transparents pour ces cas. Les vérifications
utilisent des réponses simulées de ChromaDB et PostgreSQL : elles évaluent le
comportement fonctionnel, mais ne permettent ni de mesurer la latence HTTP ni
de conclure à la qualité de données réelles.
