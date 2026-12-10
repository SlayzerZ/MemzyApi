# Journal de décisions — Groupe : Ari Malla Ibrahim

**Langage et framework choisis :** Python / FastApi

**Base de données choisie :** Postgres

---

## Étape 0

**Ce qu'on a décidé**
Python / FastApi / Postgres / Pytest

**Pourquoi**
Léger, Rapide pour dev et base relationnelle

**Ce qu'on a écarté**
MongoDB, Redis, Docker

---

## Étape 1

**Ce qu'on a décidé**
Les urls se devinent facilement. Les commandes sont générées via un script.

**Pourquoi**
Facile et Rapide

---

## Étape 2

**Ce qu'on a décidé**

- `GET /orders` : 422 Paramètres de pagination invalides │ 500 Erreur interne du serveur
- `GET /orders/{order_id}` : 404 Commande inexistante │ 422 Identifiant invalide │ 500 Erreur interne du serveur
- `POST /restaurants/{restaurant_id}/orders` : 404 Restaurant, utilisateur ou plat inexistant │ 409 Restaurant fermé ou plat indisponible │ 422 Quantité invalide ou données manquantes │ 500 Erreur interne du serveur
- `POST /orders/{order_id}/payments` : 404 Commande inexistante │ 409 Commande déjà payée ou non payable │ 422 Moyen de paiement invalide │ 500 Erreur interne du serveur
- `GET /users/{user_id}` : 404 Utilisateur inexistant │ 422 Identifiant invalide │ 500 Erreur interne du serveur

Format d'erreur :

```json
{
  "error": {
    "code": "error_code",
    "message": "error_message"
  }
}
```

---

## Étape 3

**Ce qu'on a décidé**

- 20 par défaut
- limit 100 sinon on refuse la requête
- error 422 Unprocessable Entity
- Curseur

**Pourquoi**
Facile à comprendre, à implémenter, à documenter

**Ce qu'on a écarté**
Pas de page car le curseur est suffisant pour les besoins de notre API

---

## Étape 4

**Ce qu'on a décidé**

- Le client fabrique la clé
- Elle est stocké dans la db pour 24h
- Au deuxième envoi on obtient la même réponse
- Sans clé pas de paiement

**Pourquoi**
Il connaît la demande de paiement et peut identifier une nouvelle tentative.

---

## Étape 5

**Ce qu'on a décidé**

- id │ first_name │ last_name │ email │ phone │ address │ password
- password ne sort jamais

**Pourquoi**
On se servant d’un schéma ou d’un dto on choisit quel champs sont retourné

---

## Étape 6

**Ce qu'on a décidé**

- Addrese IP
- 60 requêtes/min
- Middleware avant la db
- Avec 3 serveur avec leurs propres mémoire on aurait 60 requêtes par serveur soit un total de 180

**Pourquoi**
Adresse IP car c’est le plus simple. On le place avant car une requête rejeté ne doit pas affecter la db

---

## Étape 7

**Ce qu'on a décidé**

- On ajoute un champ promo_code
- Nous n’avons pas besoin de v2

**Pourquoi**
Aucun changement n’est cassant vu qu’on ne fait que rajouter des champs sans les modifier ou les supprimer

---

## Étape 8

**Ce qu'on a décidé**

- **Création de commande :** on peut créer une commande
- **Profil :** on récupère l’utilisateur mais pas son mot de passe chiffré
- **Idempotence :** la même clé ne crée pas plusieurs achats
- **Rate limit :** limiter le nb de requête/minute
- **Promo :** les code promo altère le prix et sont facultatifs
- **List order :** On récupère une liste de commandes limités

---

## Étape 9

*(Section vide.)*
