# Journal de prompts — Groupe : Ari Malla Ibrahim

## Étape 1
**Ce qu'on a demandé à l'IA :**
> (Contrat API) Maintenant qu'on a le contrat il est temps d'initialiser tout ça
  Je souhaite que mes routes soit conforme à mon contrat et que la base contient
  20 restaurants et 5000 commandes au départ

**Ce qu'elle a bien fait :**
> models | routes | services | scripts | tests | migrations

**Ce qu'on a dû corriger, et pourquoi :**
> schemas (validation des entrées et sorties API) : Fuite de données

## Étape 4
**Ce qu'on a demandé à l'IA :**
> Je souhaite qu'un paiement ne puisse débiter qu'une fois, fais moi un système d'Idempotence

**Ce qu'elle a bien fait :**
> models | routes | services | tests | migrations | headers

**Ce qu'on a dû corriger, et pourquoi :**
> scripts : la modification des services a entrainer des erreurs dans 
            le scripts seed que l'IA a omis

## Étape 6
**Ce qu'on a demandé à l'IA :**
> Je veux un rate limit selon l'IP de 60 requêtes/min et qui l'affectera pas la db

**Ce qu'elle a bien fait :**
> tests | headers | middleware | http | redis

**Ce qu'on a dû corriger, et pourquoi :**
> Rien à corriger ici

## Étape 7
**Ce qu'on a demandé à l'IA :**
> J'aimerais rajouter des codes promo qui applique
  une réduction en pourcentage du prix total 
  Fais le nécessaire pour que cela deviennent possible

**Ce qu'elle a bien fait :**
> models | routes | schémas | services | tests | migrations

**Ce qu'on a dû corriger, et pourquoi :**
> tests : A cause des modifications dans les modèles et les services 
          certains tests ne fonctionnait plus correctement

## Étape 8
**Ce qu'on a demandé à l'IA :**
> Fais moi un README qui explique comment lancer l'API et les tests

**Ce qu'elle a bien fait :**
> README

**Ce qu'on a dû corriger, et pourquoi :**
> readme : On a enlever la configuration du .env 
           car il contient des données secretes
           On a rajouter l'application du scripts seed que l'IA a omis
           On a completer l'arborescense