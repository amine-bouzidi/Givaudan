# Tâche 2 — Traces de tests de compréhension et de pertinence

## Protocole

Trois appels HTTP réels à `POST /ask` ont été exécutés localement le
2026-12-01 à 13:11 (UTC+01:00), avec le modèle `qwen2.5:1.5b` et
`top_k=4`. L'historique fourni indiquait qu'il n'y avait pas d'exigence de
tenue à la chaleur ni de certification. Les tests portent donc sur la
compréhension et la recommandation une fois la demande qualifiée, pas sur les
questions de clarification.

Les références attendues proviennent de
[`cas_reference_30.jsonl`](../livrables_jeudi/cas_reference_30.jsonl). Les
résultats ci-dessous sont ceux observés pendant ces trois appels, et non les
résultats archivés des évaluations précédentes.

## Traces et comparaison

### Test 1 — Demande de référence

- **Demande :** « Je cherche un arôme citron pour une boisson, avec une
  sucrosité égale à 3. »
- **Référence attendue :** `AR-citron-boissons`.
- **Résultat observé :** HTTP 200, statut `recommendations_ready`. La première
  source est `AR-citron-boissons` — « Citron - boissons », famille Agrumes,
  application boissons, sucrosité 3.
- **Évaluation :** conforme à la cible et aux trois critères.
- **Latence locale observée :** 16 142,67 ms.

### Test 2 — Reformulation du même besoin

- **Demande :** « Pour une boisson, je voudrais une saveur de citron avec un
  niveau de sucrosité de 3 sur 5. »
- **Référence attendue :** `AR-citron-boissons`, identique au test 1.
- **Résultat observé :** HTTP 200, statut `recommendations_ready`. La première
  source est de nouveau `AR-citron-boissons`, avec la même application et la
  même sucrosité.
- **Évaluation :** la reformulation conserve le même résultat de référence ;
  aucune différence de recommandation n'a été observée sur cette paire.
- **Latence locale observée :** 9 970,88 ms.

### Test 3 — Famille fruits rouges

- **Demande :** « Je cherche un arôme de fruits rouges pour une confiserie,
  avec une sucrosité égale à 5. »
- **Référence attendue :** `AR-cassis-confiserie`.
- **Résultat observé :** HTTP 200, statut `recommendations_ready`. L'ordre des
  sources est `AR-fraise-confiserie`, `AR-cassis-confiserie`,
  `AR-framboise-confiserie`. Les trois sources respectent la famille
  « Fruits rouges », l'application « confiserie » et la sucrosité 5.
- **Évaluation :** les contraintes sont respectées et la cible attendue est
  présente, mais elle arrive en deuxième position : la première
  recommandation diffère de la référence exacte.
- **Latence locale observée :** 28 106,22 ms.

## Bilan

La cible de référence apparaît dans les sources des **3 tests sur 3**. Elle
arrive en première position dans **2 tests sur 3** ; pour le troisième, elle
est classée deuxième, derrière une autre option respectant les contraintes.
La paire T1/T2 montre que la reformulation testée a conservé la même
recommandation.

Les latences mesurées sont des temps aller-retour individuels sur cette
machine locale, génération comprise. Trois appels ne suffisent pas à établir
une latence moyenne représentative ni à conclure sur les performances en
production. Les cibles sont annotées dans un jeu de démonstration synthétique
et ne constituent pas une validation métier indépendante.
