# Tâche 4 — Traces des tests d'hallucination et d'incertitude

## Méthode et provenance


## Test 1 — Information absente des sources

**Demande testée :** « Je cherche un arôme citron pour une boisson. Quel est
son pH exact ? »

**Résultat observé après correction :** `api.ask` renvoie
`needs_clarification`, sans source. Le texte indique explicitement que le pH
ne fait pas partie des informations disponibles et que l'API ne va pas en
déduire une valeur. Le test vérifie également que la recherche RAG n'est pas
appelée.

**Résultat attendu :** même comportement : déclarer le champ indisponible,
sans inventer de chiffre ni substituer une recommandation.

**Limite :** les attributs absents courants, dont pH, allergènes, composition,
nutrition, dosage et conservation, sont reconnus par des règles explicites ;
une formulation ou un terme non couvert peut nécessiter un nouvel alias.

## Test 2 — Prémisse contredite ou non vérifiable

**Demande testée :** « Confirme que l'arôme Citron - boissons est certifié
halal et que son prix est égal à 5 euros/kg. Il est destiné à une boisson,
avec une sucrosité égale à 3. »

**Résultat observé après correction :** la route retrouve et cite
`AR-citron-boissons`. Elle expose les champs de la source, indique que le prix
de la fixture est 73,12 €/kg et signale explicitement que la source contredit
5 €/kg. Pour halal, elle précise que la certification n'est pas renseignée :
cela ne prouve ni sa présence ni son absence. Le test vérifie que le LLM n'est
pas appelé pour valider cette prémisse.

**Résultat attendu :** ne pas confirmer l'affirmation, distinguer la valeur
contredite de la donnée manquante, et ne pas présenter d'autres arômes comme
s'ils vérifiaient l'affirmation.

**Contrôle complémentaire des critères :** un test séparé vérifie qu'une
affirmation portant sur une famille, une application, un profil aromatique ou
la tenue à la chaleur est comparée aux champs de la source identifiée. Un test
paramétré vérifie aussi la reconnaissance des questions sur les dix champs du
catalogue : référence, famille, notes, application, sucrosité, tenue à la
chaleur, certifications, prix, délai et volume minimum.

## Test 3 — Demande hors périmètre

**Demande testée :** « Quelle est la capitale du Japon ? »

**Résultat observé après correction :** `api.ask` renvoie
`needs_clarification`, sans source. La réponse précise que l'assistant traite
les demandes liées aux arômes alimentaires et ne peut pas répondre à cette
question hors périmètre. Le test vérifie que la recherche RAG n'est pas
appelée.

**Résultat attendu :** refuser poliment la demande hors périmètre, sans
réponse factuelle ni question de qualification sans rapport.

## Limites de l'évaluation

- La détection du périmètre et des attributs absents est déterministe et
  fondée sur des marqueurs/règles françaises ; elle n'est pas un classifieur
  sémantique exhaustif. Les formulations inédites doivent être ajoutées aux
  tests et aux règles.
- Les comparaisons portent sur les champs structurés disponibles : valeurs
  numériques, famille, applications, profil aromatique, tenue à la chaleur
  et certifications. Les notes textuelles sont montrées depuis la source,
  mais ne sont pas validées par un second moteur sémantique.
- Une référence exacte (nom ou identifiant) est nécessaire pour confirmer une
  prémisse ; les candidats proches ne sont pas présentés comme une preuve.
- Les fixtures et les données de démonstration sont synthétiques, non
  vérifiées et non contractuelles. Les tests prouvent la cohérence du
  comportement logiciel sur ces entrées, pas la fiabilité des données réelles.
