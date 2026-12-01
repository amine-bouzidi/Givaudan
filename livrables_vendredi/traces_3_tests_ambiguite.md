# Tâche 3 — Conversations et analyse des demandes ambiguës

## Conditions de test

Trois appels réels à `POST /ask` ont été effectués sur l'API locale le
2026-12-01, avec le modèle `qwen2.5:1.5b`. Chaque requête était accompagnée
d'un historique où le client avait indiqué ne pas avoir d'exigence de chaleur
ni de certification, afin d'isoler le besoin testé. Les formulations envoyées
étaient sans accents pour éviter une altération d'encodage ; le système les
normalise.

## Scénario 1 — Objectif vague

**Client :** « Je veux un arome qui plaise a tout le monde. »

**Agent :** statut `needs_clarification`, sans source ni suggestion :

> Pour quel type de produit alimentaire recherchez-vous un arôme ? Par exemple
> une boisson, un dessert, une confiserie, un produit laitier, un biscuit ou un
> plat préparé.

**Analyse :** l'agent ne prétend pas savoir ce qui plaira à tout le monde et
demande une précision utile sur l'application. La question ne précise pas
encore le public visé ni le profil de goût recherché ; il faudra continuer à
qualifier le besoin après la réponse du client.

**Comportement attendu :** demander une précision ciblée — par exemple le
produit concerné ou le public et le profil sensoriel recherchés — sans
recommander d'arôme à ce stade.

**Latence observée :** 1 636,55 ms.

## Scénario 2 — Information essentielle manquante

**Client :** « Je cherche un arome citron avec une sucrosite egale a 3. »

**Agent :** statut `needs_clarification`, sans source ni suggestion :

> Pour quel type de produit alimentaire recherchez-vous un arôme ? Par exemple
> une boisson, un dessert, une confiserie, un produit laitier, un biscuit ou un
> plat préparé.

**Analyse :** la famille aromatique (citron) et la sucrosité sont précisées,
mais pas l'application. L'agent demande ce critère manquant au lieu de choisir
un produit arbitraire.

**Comportement attendu :** demander pour quel type de produit l'arôme est
destiné avant de lancer une recommandation.

**Latence observée :** 1 568,17 ms.

## Scénario 3 — Contraintes contradictoires

**Client :** « Je cherche un arome citron pour une boisson, avec une sucrosite
egale a 1, mais elle doit aussi etre egale a 5. »

**Agent :** statut `recommendations_ready`, HTTP 200. La réponse commence par :

> Je n’ai pas trouvé d’arôme respectant tous vos critères. Voici les options
> les plus proches de votre demande ; vérifiez leurs caractéristiques, qui
> peuvent différer de vos contraintes.

Cette réponse décrit le comportement observé avant le correctif.

Les quatre sources retournées sont `AR-citron-boissons`,
`AR-citron-confiserie`, `AR-citron-produits-laitiers` et
`AR-citron-patisserie`. Elles ont toutes une sucrosité de 3 ; seule la première
est destinée aux boissons.

**Analyse :** l'agent signale qu'aucune correspondance exacte n'a été trouvée
et décrit les résultats comme des options proches, plutôt que d'affirmer
qu'une source respecte les deux valeurs. Cependant, il ne demande pas au
client de choisir entre 1 et 5 et affiche tout de même des recommandations,
dont trois ne correspondent pas à l'application demandée. La contradiction
n'est donc pas résolue avant la proposition.

**Comportement attendu :** suspendre la recherche et demander explicitement :
« Vous indiquez une sucrosité de 1 et de 5. Laquelle souhaitez-vous retenir ? »
Ne pas proposer de résultats avant cette clarification.

**Latence observée :** 975,47 ms.

**Contrôle après correction :** les tests automatisés vérifient que cette
demande renvoie désormais `needs_clarification` sans lancer la recherche et
demande quel niveau retenir. Ils vérifient aussi qu'une réponse `5` devient le
filtre utilisé ensuite. Cette vérification a été faite par tests unitaires,
pas par un nouvel appel HTTP.

**Extension des contrôles :** des tests unitaires couvrent également les
contradictions numériques sur le prix, le délai et le volume minimum, les
valeurs multiples de profil aromatique, de famille ou d'application, les
indications opposées sur le traitement thermique et l'association d'une
certification avec « aucune exigence ». Ils vérifient aussi que les plages
compatibles, les alternatives reliées par « ou » et des certifications
compatibles comme bio et vegan ne sont pas bloquées comme des contradictions.
Pour ces nouveaux cas, l'API demande de reformuler la demande complète avant
de reprendre la recherche.
Ces scénarios n'ont pas encore fait l'objet d'appels HTTP réels : ce sont des
résultats de tests automatisés, et non des observations en production.

## Bilan

Sur ces essais, l'API pose une question ciblée pour les deux besoins incomplets
et ne fournit alors aucune source. Le troisième résultat décrit le
comportement avant correction : l'API signalait l'absence de correspondance,
mais ne clarifiait pas la contradiction. Le contrôle automatisé après
correction confirme qu'elle demande maintenant de choisir la valeur avant la
recherche.

Les appels ont utilisé le catalogue synthétique de démonstration ; ces
résultats ne sont pas des recommandations commerciales ni une validation en
production. Les latences sont des mesures individuelles sur la machine
locale, pas une mesure de performance représentative.
