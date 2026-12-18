# Trousseau (prototype)

Un « wallet » pour le trousseau du quotidien : cartes de fidélité, billets, badges et fiches de clés, rangés dans un coffre chiffré sur le téléphone, avec un garde-fou juridique pour chaque type d'objet.

## Lancer

Un seul fichier, sans dépendance. Il faut un contexte sécurisé (HTTPS ou `localhost`) pour WebCrypto :

```bash
cd trousseau
python3 -m http.server 8000
# puis ouvrir http://localhost:8000 (mode mobile du navigateur conseillé)
```

## Ce qu'on peut tester

- Premier lancement : engagements à cocher, puis création d'un code à 6 chiffres.
- **Ajouter** : choisir un type d'objet et voir le verdict (copie autorisée, via l'émetteur, sous conditions, refusé) avec ses fondements.
- Carte de fidélité : saisir un numéro, il s'affiche en code-barres Code 128.
- Badge d'entreprise : code d'activation `ABCD-1234-EFGH` (simulé), puis « Simuler une révocation ».
- **Journal** : toutes les actions horodatées.
- **Réglages** : délai de verrouillage, sauvegarde chiffrée, « Mes données » (RGPD), effacement.
- Se tromper de code : attente croissante dès le 3e échec, effacement au 10e.

## Documentation

Voir [CADRE-LEGAL-ET-SECURITE.md](CADRE-LEGAL-ET-SECURITE.md) : textes applicables, mesures de sécurité, limites du prototype et feuille de route vers l'application native.
