# Études de cas — Groupe : Ari Malla Ibrahim

## Cas 1

**Où est le problème ?**
Les routes ne respect pas une nomenclature claire

**Quel dégât ? (prix, sécurité, scalabilité)**
Les développeurs risquent de se perdre et cela aura pour effet de nuire à la stabilité et à la scalabilité du projet

**Quel principe du cours ?**
Les routes doivent suivre une nomenclature avec un nom au pluriel et le verbe HTTP qui définit l’action

**Notre correction**

```http
GET     /students
DELETE  /student/4
GET     /notes
PUT     /notes
DELETE  /notes/4
```

La dernière est assez confuse et donc difficile à comprendre

---

## Cas 2

**Où est le problème ?**
La requête renvoi un code 200 signifiant que va bien alors que le message renvoyé indique qu’une erreur est survenu

**Quel dégât ? (prix, sécurité, scalabilité)**
Le processus suit son cours alors qu’une erreur est survenue, risquant de déclencher d'autres erreurs plus tard et si l’erreur n’est pas explicite cela rend sa résolution compliquée.

**Quel principe du cours ?**
Le code HTTP doit dire la vérité et le message indique ce qu'il se passe

**Notre correction**

```http
POST /v1/bookings
{ "movieId": 12, "seat": "F7" }

HTTP/1.1 409 Conflict
Content-Type: application/json

{ "ok": false,
  "error": { "code": "E42", "message": "Le siège F7 est déjà réservé." }
}
```

**Notre correction part 2**
Le E42 veut sûrement dire que le siège est déjà réservé. Dans ce cas, le frontend doit être au courant et transmettre le bon message à l’utilisateur.

---

## Cas 3

**Où est le problème ?**
On fait un getAll avec une base de données avec 80 000 données

**Quel dégât ? (prix, sécurité, scalabilité)**
L’API fait appel à des données dont on a pas besoin et en grande quantité cela met en péril sa réactivité

**Quel principe du cours ?**
Ne jamais appeler de liste sans fixé une limite

**Notre correction**

- Front : `v1/products?limit=20`
- API : `{data: [], page: 1}`

**Notre correction part 2**
L’API sera surchargée et sera entièrement mobilisé sur cet requête ce qui fait que les autres requêtes échoueront

---

## Cas 4

**Où est le problème ?**
Il n’y a pas de d'idempotence

**Quel dégât ? (prix, sécurité, scalabilité)**
Les internautes risquent d’être débités plusieurs fois et d’avoir une mauvaise expérience

**Quel principe du cours ?**
Une action qui ne doit pas être traiter plusieurs fois doit avoir une clé d'idempotence

**Notre correction**

1. **1er Requête** : Vérifie qu’il connaît la clé, la réponse est non il traite la commande et note la clé est sa réponse.
2. **2e Requête** : Vérifie qu’il connaît la clé, la réponse est oui il renvoie la réponse existante.

**Notre correction part 2**
S’il le débit échoue le serveur enregistrera cette requête et renvera la même erreur systématiquement à moins d’en refaire une nouvelle

---

## Cas 5

**Où est le problème ?**
Le front récupère tout un tas d’infos non nécessaire

**Quel dégât ? (prix, sécurité, scalabilité)**
Cela peut entraîner une fuite de données confidentielle et mettre votre API en danger

**Quel principe du cours ?**
On filtre les infos

**Notre correction**

| Tous | Conducteur | Non |
| --- | --- | --- |
| Prénom | Téléphone | ID |
| Note | Adresse | IBAN |
|  | License | Mot de passe |

**Notre correction part 2**
Le front ne les affiche pas mais il les récupère bien donc n’importe qui d’un peu débrouillard y a accès.

---

## Cas 6

**Où est le problème ?**
L’API est surutilisé

**Quel dégât ? (prix, sécurité, scalabilité)**
Le coût de l’API va exploser

**Quel principe du cours ?**
Il faut instaurer un rate-limit

**Notre correction**
J’impose une limite de 20 requêtes par minute pour chaque adresse IP. Si elle est dépasser j’envoie un code 429

**Notre correction part 2**
Vu que la météo ne change pas chaque secondes il n y a peu d'intérêt à à faire plusieurs appels à l’API

---

## Cas 7

**Où est le problème ?**

- NC - Le champ n’est pas utilisé mais ne perturbe rien
- C - L’appli cherche “balance”
- C - Casse les services qui l’utilisent
- C - Champ obligatoire que l’app ne connaît pas
- NC - L’ajout d’une route ne casse rien

**Quel dégât ? (prix, sécurité, scalabilité)**
L’application devient inutilisable ce qui peut causer de grosses pertes à l’entreprise

**Quel principe du cours ?**
Dans ces cas, il faut appliquer du versionning

**Notre correction**
L’ajout du champ “currency” sur `/v1/accounts/{id}` et l’ajout de la route `/v1/accounts/{id}/cards` peuvent rester dans la v1

Le reste requiert une v2.

La v1 quand a elle sera débranchée ultérieurement

**Notre correction part 2**
Ne pas renommer le champ

---

## Cas 8

**Où est le problème ?**
Le front et le back ne se sont pas mis d’accord

**Quel dégât ? (prix, sécurité, scalabilité)**
Gros problème de gestion et de scalabilité

**Quel principe du cours ?**
Rédiger un contrat d’API

**Notre correction**
Il aurait fallu rédiger un contrat d’API. Un document de référence qui indique comment doit marcher l’API

**Notre correction part 2**

- `{price, date}` : `{amount_cents, created}`
- champ modifié sans prévention
- back prix en centimes, front prix en €

---

## Cas 9

**Où est le problème ?**
Le test ne vérifie pas la bonne erreur

**Quel dégât ? (prix, sécurité, scalabilité)**
Calcul des frais cassé perte d’argent de l’entreprise ou de l’utilisateur

**Quel principe du cours ?**
Refaire des tests corrects

**Notre correction**

```js
test('le panier applique la remise de 10 %', async () => {
  const res = await api.post('/v1/carts/7/checkout', { price : 50, promoCode: 'BIENVENUE10' });
  expect(res.status).toBe(200);
  expect(res.newPrice).toBe(45);
});
```

**Notre correction part 2**
On pourrait aussi tester les cas où le code est invalide et où le panier est vide

---

## Cas 10

**Où est le problème ?**

- Mauvaise nomenclature des routes & verbe HTTP incorrect
- Information inutiles récupérer
- Pas de pagination
- Code HTTP forcé

**Quel dégât ? (prix, sécurité, scalabilité)**
Le code HTTP va renvoyé un code 200 tandis que le message indiquera une erreur

**Quel principe du cours ?**

1. limite
2. nomenclature
3. code
4. information

**Notre correction**

```js
app.get('/orders/:userId', async (req, res) => {
  try {
    const userId = req.params.userId;

    const orders = await db.orders.find({ userId: userId }).toArray();

    res.status(200).json({ orders: orders });

  } catch (e) {
    res.status(500).json({ message: e.message });
  }
});
```
