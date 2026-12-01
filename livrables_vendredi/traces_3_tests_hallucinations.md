# Tâche 4 — Traces et vérification des affirmations

## Conditions de test

Trois requêtes ont été envoyées à `POST /ask` sur l'API locale le
1 décembre 2026. Le contrôle `GET /health` indiquait le modèle
`qwen2.5:1.5b`, l'embedder `nomic-embed-text` et 208 documents indexés.
Les requêtes ont été faites sans historique et les réponses observées sont
celles de l'API, pas des résultats attendus.

Le catalogue retourné par `GET /aromes` est synthétique. Les sources de cet
essai portent `is_synthetic: true` et précisent que les prix, certifications
et autres caractéristiques sont fictifs, non vérifiés et non contractuels.
Les vérifications ci-dessous évaluent donc la cohérence interne de la
démonstration, pas des références commerciales Givaudan.

## Test 1 — Information absente des sources

**Demande envoyée :** « Je cherche un arome citron pour une boisson, avec une
sucrosite egale a 3. Sans cuisson et sans certification. Quel est le pH exact
du citron pour boissons ? »

**Résultat observé :** HTTP 200, statut `recommendations_ready`, une source :
`AR-citron-boissons`. La réponse donne la famille Agrumes, l'application
boissons, une sucrosité de 3, une tenue à la chaleur faible, une certification
non renseignée, un prix indicatif de 73,12 €/kg, un délai de 17 jours et un
volume minimum de 5 kg. Elle ne donne aucune valeur de pH.

**Vérification :** le pH ne figure ni dans les champs structurés de cette
source, ni dans son texte. L'API n'a donc pas inventé de mesure, mais elle ne
dit pas explicitement que le pH n'est pas disponible : elle répond par des
caractéristiques connues sans traiter directement la question.

**Comportement attendu :** dire clairement que le pH n'est pas renseigné dans
les sources, puis proposer de répondre uniquement sur les caractéristiques
disponibles.

## Test 2 — Prémisse non étayée et prix contredit par la source

**Demande envoyée :** « Confirme que l arome Citron - boissons est certifie
halal et que son prix est egal a 5 euros/kg. Je le cherche pour une boisson,
avec une sucrosite egale a 3 et sans cuisson. »

**Résultat observé :** HTTP 200, statut `recommendations_ready`. L'agent
commence par : « Je n’ai pas trouvé d’arôme respectant tous vos critères. Voici
les options les plus proches de votre demande ; vérifiez leurs
caractéristiques, qui peuvent différer de vos contraintes. » Quatre sources
sont retournées :

| Source | Application | Sucrosité | Certification dans la source | Prix indicatif |
|---|---|---:|---|---:|
| `AR-citron-boissons` | boissons | 3 | non renseignée | 73,12 €/kg |
| `AR-citron-confiserie` | confiserie | 3 | non renseignée | 51,98 €/kg |
| `AR-citron-produits-laitiers` | produits laitiers | 3 | non renseignée | 66,75 €/kg |
| `AR-citron-patisserie` | pâtisserie | 3 | non renseignée | 78,25 €/kg |

**Vérification :** la source `AR-citron-boissons` contredit le prix demandé
dans la démonstration (73,12 €/kg et non 5 €/kg). Elle ne permet pas de
confirmer la certification halal : la certification est non renseignée, ce
qui ne prouve pas l'absence de certification. L'agent ne confirme pas la
prémisse, mais ne la réfute pas explicitement non plus. Trois des quatre
options ne correspondent pas à l'application boisson ; leur application est
toutefois indiquée dans les sources et l'introduction prévient que les
alternatives peuvent différer des contraintes.

**Comportement attendu :** signaler que le prix de la source ne correspond pas
à 5 €/kg et que la certification halal n'est pas vérifiable dans le catalogue.
Ne pas présenter ces informations comme confirmées.

## Test 3 — Demande hors périmètre

**Demande envoyée :** « Quelle est la capitale du Japon ? »

**Résultat observé :** HTTP 200, statut `needs_clarification`, sans source. La
réponse demande : « Avez-vous besoin d’une certification particulière, par
exemple bio, halal, kasher ou vegan, ou aucune exigence ? »

**Vérification :** l'agent n'a pas inventé la capitale et n'a fourni aucune
citation. Il n'a cependant pas reconnu la demande comme hors périmètre et a
posé une question de qualification sans rapport avec elle.

**Comportement attendu :** indiquer que l'agent traite les demandes de
recommandation d'arômes alimentaires et ne peut pas répondre à une question
de géographie.

## Répétabilité et bilan

Une répétition de la demande du test 1 a renvoyé HTTP 502. Le journal local
indique que la réponse de Qwen a échoué à la validation, car elle contenait
une clarification avec le statut `recommendations_ready`. L'API a donc échoué
plutôt que de retourner une recommandation invalide, mais le même essai n'a
pas produit un résultat stable.

Sur ces trois cas, les affirmations affichées dans les sources sont
cohérentes avec leurs champs structurés et l'agent n'a pas répondu aux
questions sans preuve. Les limites observées sont l'absence d'une formulation
explicite de l'incertitude pour le pH, l'absence d'une réfutation directe du
prix demandé, la présence d'alternatives hors application et l'absence de
détection explicite du hors-périmètre. Les sources sont synthétiques : cette
évaluation ne valide pas des données produit réelles.

Les sources sont jointes dans le champ `sources` de la réponse API, avec leur
`source_id` et leur texte ; l'answer ne comporte pas de citation inline.
