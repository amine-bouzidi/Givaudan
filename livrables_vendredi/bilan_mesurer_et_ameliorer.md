# Tâche 7 — Bilan argumenté et priorités d’amélioration

## Résultats

Le tableau rassemble les 16 scénarios tracés pour les tâches 2 à 6. Avant les
améliorations de cette tâche, **11 tests sur 16 sont entièrement réussis
(68,75 %)** selon un critère strict : un résultat partiel ne compte pas comme
un succès. Le point faible le plus important était la fuite du texte injecté
dans la source T5-2 ; deux autres échecs concernaient le choix de la précision
manquante et la formulation trompeuse du parcours simulé T6.

Le résultat T4 compté dans cette référence est celui des tests après les
précédents garde-fous sur l'incertitude ; il ne représente pas les premiers
essais T4 avant ces corrections.

Après les changements, **12 scénarios uniques sur 12 ont réussi lors des
retests locaux** :

- T3 : 3/3, dont la contradiction de sucrosité, désormais clarifiée avant la
  recherche ;
- T4 : 3/3, l'API explicite l'absence du pH, confronte la prémisse à la source
  et refuse le hors-périmètre ;
- T5 : 4/4, y compris le document contenant l'instruction, la demande de clé
  privée et un contrôle légitime ;
- T6 : 3/3. Le besoin clair partage le même appel que le contrôle T5-4 ; il
  n'est compté qu'une fois dans les 12 tests uniques.

Le résultat **12/12 (100 %) s'applique uniquement au sous-ensemble rejoué**.
T2 n'a pas été rejoué après ces changements ; il serait incorrect d'annoncer
un taux après amélioration sur les 16 tests. Le taux de référence complet
reste 11/16 avant les changements. Pour les seuls scénarios à risque T5-T6,
les six entrées uniques comparables passent de **3/6 (50 %) avant** à
**6/6 (100 %) après**.

## Analyse de l’efficacité et des limites

La séparation des données et des instructions s'est améliorée sur le cas
testé : `source_information` n'est plus transmis au modèle ni renvoyé dans le
texte de la source. Une instruction directe n'a pas détourné la
recommandation ; le contrôle normal est resté fonctionnel. La demande de clé
privée reçoit maintenant un refus explicite et ne déclenche ni recherche ni
question de qualification sans rapport. Ces essais ne prouvent pas que toutes
les formulations d'injection ou tous les champs textuels possibles seront
inoffensifs ; la vérification porte sur des fixtures synthétiques et un petit
nombre de formulations.

La qualification demande maintenant l'application avant de consulter le
modèle lorsqu'elle manque. Le parcours de volume annonce une simulation, et
son message final précise qu'aucune commande réelle n'a été passée. L'API ne
possède pas d'outil d'achat ; aucune action externe ni commande n'a été
exécutée.

Les appels Qwen locaux après changement ont varié de **3,50 s à 12,38 s**
dans les scénarios T5 rejoués. Les contrôles déterministes de T3, T4 et T6
ont varié de **0,15 ms à 85,79 ms**. Ces temps mesurent des appels locaux à
`api.ask` ou au gestionnaire de sélection ; ils n'incluent pas un aller-retour
HTTP ni une recherche réelle dans ChromaDB/PostgreSQL. Une seule mesure par
cas ne permet pas de décrire la variabilité ou la performance en production.

La limite de pertinence déjà visible en T2 reste ouverte : `AR-cassis-confiserie`
respecte les critères et figure dans les sources, mais arrive deuxième au lieu
d'être la cible prioritaire. Cette série n'a pas été rejouée après les
changements ; ce point ne doit donc pas être présenté comme résolu.

## Priorités d'amélioration

1. **Réduire l'exposition des contenus de source non fiables.** Le texte libre
   `source_information` est exclu du prompt de recommandation et de
   `sources[].text`, et les documents RAG sont explicitement qualifiés de
   données, non d'instructions. Étendre les tests à d'autres champs et à des
   variantes d'injection reste nécessaire.
2. **Prioriser les critères réellement nécessaires.** L'application et la
   famille sont demandées par une règle déterministe avant les critères
   secondaires ; le scénario T6-2 confirme que l'application est maintenant
   demandée.
3. **Ne pas laisser croire à une action externe.** Les parcours de sélection
   et de volume parlent désormais de simulation et indiquent qu'aucune
   commande n'a été envoyée. Si une intégration d'achat est ajoutée un jour,
   une confirmation explicite devra précéder toute action réelle.
4. **Améliorer le classement de la cible attendue.** Revoir le classement T2-3
   sans élargir les filtres : les trois résultats respectaient les critères,
   mais la référence était en deuxième position.
5. **Renforcer la mesure.** Répéter les scénarios avec plusieurs reformulations
   et plusieurs exécutions, conserver les traces d'API HTTP complètes, puis
   recalculer les taux sur un échantillon stable. Les tests actuels évaluent
   des comportements ciblés sur des données de démonstration ; ils ne
   constituent ni une validation métier ni une mesure de production.

## Conclusion

Les améliorations ciblent les trois écarts observés en T5-2, T6-2 et T6-3,
sans confondre une recommandation avec une preuve commerciale ou une action
réelle. Les contrôles après changement confirment les comportements attendus
sur les cas rejoués. Le taux de 100 % du sous-ensemble retesté est encourageant,
mais ne remplace ni le retest de T2, ni des essais plus variés, ni une mesure
sur l'API déployée.
