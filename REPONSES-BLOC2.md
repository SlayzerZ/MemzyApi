# Études de cas, bloc 2 — Groupe : Ari Malla Ibrahim

## Cas 1

**Le problème ?**
La route vérifie que le bulletin existe mais pas que l’utilisateur a les droits de cette route

**Ce que l’attaquant peut faire**
Récupérer le bulletin de n’importe quel élève

**Que dit le cours ?**
Être connecté ne suffit pas. L'API doit vérifier que cet objet appartient à cet utilisateur, à chaque requête.

**Notre correction**

```js
app.get('/v1/bulletins/:id', verifierJeton, async (req, res) => {
  const user = getUserbytoken(verifierJeton)
  const bulletin = await db.bulletins.findById(req.params.id);
  if (!bulletin) return res.status(404).end();
  if (user.id != bulletin.userid) res.status(403).end();
  res.json(bulletin);
});
```

**Notre correction part 2**
On renvoie le code 403 car c’est celui qui correspond aux requêtes interdites

---

## Cas 2

**Le problème ?**
On a affaire à un password spraying

**Ce que l’attaquant peut faire**

- Tester un mdp sur plusieurs comptes
- Réduire son champ de recherche grâce aux indices laissés par l’api

**Que dit le cours ?**
On ne laisse jamais essayé à l'infini. On limite et on surveille.

**Notre correction**

- On impose un rate limit par compte et par IP
- On ajoute un second facteur
- On évite les indices de l’api

**Notre correction part 2**
Une fois protégée, le code renvoyé est 401

---

## Cas 3

**Le problème ?**
La fonction ne vérifie pas le date d’expiration ou la signature du token

**Ce que l’attaquant peut faire**
N’importe qui peut créer son propre token

**Que dit le cours ?**
Tout le monde peut le lire. Seul le serveur peut le signer.

**Notre correction**
La fonction doit vérifier :

- la présence du jeton
- la structure
- la signature
- les dates
- l’émetteur et le destinataire
- la révocation
- l’utilisateur et son rôle

---

## Cas 4

**Le problème ?**
Adhérents exposés sans consentement. Va à l'encontre des règles RGPD

**Ce que l’attaquant peut faire**
Voler une clé API et accéder aux données des différents adhérents

**Que dit le cours ?**
L'application reçoit un jeton limité, pas un passe-partout.

**Notre correction**
Utiliser un Oauth 2.0 pour déterminer à quel info l’appli peut avoir accès

---

## Cas 5

**Le problème ?**
La sécurité est assuré côté front mais pas coté back

**Ce que l’attaquant peut faire**
Accéder au données des clients

**Que dit le cours ?**
Chaque route vérifie le rôle de celui qui appelle. Cacher un bouton ne protège rien.

**Notre correction**
On crée un middleware qui vérifie l’identité de la personne

---

## Cas 6

**Le problème ?**
L’API reçoit des données incohérentes et les valident

**Ce que l’attaquant peut faire**
Envoyer les données qu’il souhaite

**Que dit le cours ?**
L'API vérifie tout ce qu'elle reçoit

**Notre correction**
Définir des règles tarifaires et effectuer des vérifications

---

## Cas 7

**Le problème ?**
La query est sensible au injection sql

**Ce que l’attaquant peut faire**
Récupérer l’intégralité de la liste de livre

**Que dit le cours ?**
Une donnée n'est jamais du code

**Notre correction**
Utiliser la donnée comme un paramètre ou utiliser un ORM

---

## Cas 8

**Le problème ?**
La clé secrète est présente dans l’historique ainsi que des données sensibles

**Ce que l’attaquant peut faire**

- Envoyer des messages frauduleux
- Se connecter à la base de données
- Consulter l’historique git pour la clé secrète

**Que dit le cours ?**
Un secret dans le code n'en est plus un

**Notre correction**

- Révoquer les secrets et en faire de nouveaux
- Utiliser un .env
- Utiliser un gestionnaire de secrets pour une appli en production

---

## Cas 9

**Le problème ?**

- JWT décodé sans vérification
- ID utilisateur fourni par le client
- Champs non contrôlés
- Injection SQL
- Exposition excessive de données
- Exposition du secret JWT
- Validation insuffisante

**Ce que l’attaquant peut faire**

- Créer un faux token
- Modifier le profil d'un autre utilisateur
- Modifier des informations sensibles
- Injecter du SQL
- Récupérer des informations confidentielles
- Récupérer le secret dans les journaux
- Envoyer des données malformées

**Que dit le cours ?**

- Connecté ne veut pas dire autorisé
- Un jeton se vérifie à chaque requête
- Le formulaire aide, l'API vérifie
- Une donnée n'est jamais du code
- Un secret dans le code n'en est plus un
- Une route sans règle est fermée

**Notre correction**

```js
const jwt = require("jsonwebtoken");

const CHAMPS_AUTORISES = {
    nom: "name",
    email: "email",
    telephone: "phone"
};

app.patch("/api/updateUser", async (req, res) => {

    // 1. Vérifier la présence du jeton

    // 2. Vérifier cryptographiquement le JWT
    let contenu;

    // 3. Vérifier que l'utilisateur existe et est actif

    // 4. Vérifier le contenu reçu

    // 5. Vérifier les champs autorisés

    // 6. Construire une requête paramétrée

    // 7. Exécuter la modification

    // 8. Journaliser sans exposer de secret
}
```

**Notre correction part 2**
Imposer des contraintes de sécurité à l’IA
