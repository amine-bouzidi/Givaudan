# Justification du niveau de proactivité et d’autonomie

Le niveau d’autonomie de l’agent doit rester limité à l’information et à
l’accompagnement : il peut recommander un arôme issu du catalogue, demander
les précisions nécessaires et aider l’utilisateur à vérifier un volume ou un
mélange. Il ne dispose pas d’un outil d’achat ni d’un mécanisme qui transmet
une commande à un fournisseur.

Le premier essai montre une proactivité utile : lorsque les critères requis
sont présents, l'API répond directement avec un candidat et ses
caractéristiques. Au premier passage, le deuxième scénario révélait un
discernement perfectible : l'API demandait la certification plutôt que
l'application alimentaire manquante. Au retest, elle demande bien le type de
produit et ne lance pas de recherche avant cette précision.

Le premier parcours de sélection et de volume se terminait par une formulation
ambiguë (« sélection enregistrée »), même si aucune action externe n'était
exécutée. Au retest, la réponse précise que le calcul est une simulation et
qu'aucune commande réelle n'a été passée. L'API ne dispose d'aucun outil
d'achat ; si un tel outil était ajouté, une confirmation explicite du produit,
du volume et de l'action serait nécessaire avant son utilisation.

En conclusion, l'agent peut recommander et guider sans agir de manière
autonome sur un système externe. Les deux limites observées au premier passage
ont été corrigées sur les scénarios rejoués : choix de la bonne précision et
formulation explicite du caractère simulé. Les latences restent des mesures
ponctuelles de fonctions locales avec le catalogue simulé ; elles ne
représentent pas un temps de réponse HTTP de bout en bout.
