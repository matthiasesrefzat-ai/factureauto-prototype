# Trousseau : cadre légal et sécurité

> Document de travail du prototype. Ce n'est pas un avis juridique : à faire valider par un avocat (droit pénal du numérique, RGPD) avant toute mise en production.

## 1. Le principe directeur

**L'application range ce que vous avez le droit de porter. Elle ne fabrique pas de copies d'accès.**

Concrètement, chaque objet entre dans l'une de ces quatre catégories :

| Verdict | Objets | Ce que fait l'app |
|---|---|---|
| **Copie autorisée** | Cartes de fidélité, cartes d'adhérent, billets et abonnements à QR code | Stocke le numéro (affiché en Code 128) ou une photo |
| **Uniquement via l'émetteur** | Badges d'entreprise, de bâtiment, clés d'hôtel, de location, de voiture | Accepte seulement un identifiant fourni par l'émetteur (code d'activation), révocable à distance |
| **Sous conditions** | Badges de résidence, Vigik, parking, clés physiques | Fiche de référence (numéro, contact, justificatif), sans émulation et sans photo de clé |
| **Refusé** | Pièces d'identité, permis, carte Vitale, cartes bancaires, passes de transport, clonage NFC/RFID | Redirige vers les applications officielles |

## 2. Textes applicables (droit français)

| Texte | Ce qu'il dit | Conséquence pour l'app |
|---|---|---|
| Code pénal, art. 323-1 | Accéder ou se maintenir frauduleusement dans un système de traitement automatisé de données est puni. Un contrôle d'accès électronique peut être qualifié de tel système. | Un badge d'entreprise ou d'hôtel ne peut entrer dans l'app que si l'émetteur le délivre. |
| Code pénal, art. 323-3-1 | Fournir ou mettre à disposition, sans motif légitime, un outil conçu ou adapté pour commettre ces infractions est puni. | **Aucune fonction de lecture ou de clonage RFID/NFC.** C'est le choix structurant : l'app ne doit pas pouvoir être qualifiée d'outil de contournement. |
| Code pénal, art. 441-1 et s. | Faux et usage de faux. | Refus des documents officiels. Redirection vers France Identité. |
| Code pénal, art. 313-6-2 | Revente non autorisée de billets de manifestations. | Avertissement sur les billets nominatifs. |
| Code monétaire et financier | Les moyens de paiement relèvent d'émetteurs agréés. | Refus des cartes bancaires. Redirection vers le wallet du téléphone. |
| RGPD, art. 5 et 25 | Minimisation, protection des données dès la conception. | Stockage local chiffré, pas de serveur, pas de photo de clé, métadonnées EXIF supprimées, export et effacement en un geste. |
| Droit des contrats | Règlement intérieur, règlement de copropriété, CGU des enseignes, contrat de location. | Attestation de l'utilisateur à chaque ajout, datée et conservée dans le journal. |
| Propriété industrielle | Les clés brevetées ne se reproduisent que sur présentation de la carte de propriété. | Jamais de numéro de carte de propriété ni de photo de clé dans l'app. |

### Points à faire trancher par un avocat

1. **Responsabilité de l'éditeur** si un utilisateur ment dans son attestation. Le prototype part du principe que l'attestation, plus l'impossibilité technique de cloner, suffit à écarter l'art. 323-3-1. À confirmer.
2. **Vigik et badges de résidence** : le marché des « copies de badges » existe, mais sa licéité dépend de l'accord du gestionnaire et des clauses de la copropriété. Le prototype reste prudent : fiche de référence seulement.
3. **CGU des enseignes** : certaines interdisent la reproduction de la carte de fidélité. Faut-il une liste d'enseignes exclues ?
4. **Mentions obligatoires** : CGU, politique de confidentialité, mentions légales de l'éditeur. Les textes du prototype sont des ébauches.
5. **Mineurs** : âge minimum d'utilisation.

## 3. Sécurité

### Ce que le prototype implémente

| Mesure | Détail |
|---|---|
| Chiffrement du coffre | AES-GCM 256 bits, IV aléatoire de 96 bits à chaque écriture, données associées liées à la version |
| Dérivation de clé | PBKDF2-SHA256, 600 000 itérations, sel aléatoire de 128 bits (valeur OWASP 2023) |
| Clé en mémoire | `CryptoKey` non exportable, supprimée au verrouillage avec le contenu déchiffré et le DOM |
| Code PIN | 6 chiffres, codes triviaux refusés (000000, 123456…) |
| Anti-force brute | Attente croissante à partir du 3e échec (30 s, 60 s, 120 s…), effacement du coffre au 10e |
| Verrouillage | Automatique après 30 s, 1 min ou 5 min d'inactivité, et dès que l'app passe en arrière-plan |
| Sélecteur d'apps | Contenu flouté quand l'app n'est pas visible |
| Injection | Toute donnée saisie est échappée avant affichage ; politique de sécurité du contenu (CSP) interdisant tout appel réseau |
| Images | Ré-encodées et réduites : les métadonnées EXIF (position GPS, appareil) disparaissent |
| Journal d'audit | Chaque action est horodatée et chiffrée avec le coffre (300 entrées maximum) |
| Sauvegarde | Export du coffre **chiffré** ; il ne s'ouvre qu'avec le code d'origine |

### Limites connues du prototype (navigateur)

- **Le compteur d'échecs n'est pas protégé** : il est stocké en clair, un attaquant avec accès au stockage peut le remettre à zéro et tester les 1 000 000 de codes hors ligne. Un PIN à 6 chiffres ne résiste pas à une attaque hors ligne, quel que soit le nombre d'itérations PBKDF2. **C'est la raison principale de passer en application native.**
- Pas d'élément sécurisé : la clé est en mémoire JavaScript tant que le coffre est ouvert.
- Pas de biométrie.
- Le provisionnement par l'émetteur est simulé : tout code au format `XXXX-XXXX-XXXX` est accepté.
- Pas d'émission NFC : le navigateur ne le permet pas.

### Ce que l'application finale doit faire

1. **Clé protégée par le matériel** : clé de chiffrement générée dans le Secure Enclave (iOS) ou le Keystore StrongBox (Android), utilisable uniquement après Face ID / empreinte / code de l'appareil. Le PIN n'est plus qu'un second facteur, et le compteur d'échecs est géré par le matériel.
2. **Badges via l'émetteur, jamais par copie** : s'appuyer sur les solutions existantes (badges d'entreprise dans Apple Wallet et Google Wallet, identifiants mobiles des fabricants de contrôle d'accès, clés numériques des hôtels et constructeurs automobiles). L'app sert d'agrégateur ou de partenaire, l'identifiant reste signé par l'émetteur et révocable.
3. **Émulation NFC encadrée** : Android permet l'émulation de carte (HCE) mais ne laisse pas choisir l'identifiant UID, ce qui rend le clonage de badges basiques impossible, et c'est tant mieux. Sur iPhone, l'émulation de carte par une app tierce est ouverte dans l'Espace économique européen depuis iOS 17.4, sous autorisation d'Apple et accord commercial. Dans les deux cas, le badge doit être conçu pour le mobile par l'émetteur.
4. **Attestation de l'appareil** (App Attest, Play Integrity) avant tout provisionnement de badge.
5. **Révocation** : notification de l'émetteur, effacement à distance de l'identifiant, et procédure « téléphone perdu ».
6. **Audit externe** : test d'intrusion et revue de code avant lancement ; analyse d'impact (AIPD) si des badges d'entreprise sont gérés à grande échelle.

## 4. Parcours d'ajout, tel que codé

```
Choix du type ──► Verdict + fondements ──► Attestation (2 à 3 engagements cochés)
                         │                         │
                    Refusé : stop            Saisie adaptée au type
                                                    │
                                Copie : numéro ou photo
                                Émetteur : code d'activation
                                Conditions : fiche de référence + justificatif
                                                    │
                                     Enregistrement chiffré + entrée au journal
```
