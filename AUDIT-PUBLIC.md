# Audit de Sillage OS pour une diffusion publique

## Version conservée 0.1.1

Le brouillon GitHub et ses deux parties ont été conservés. Après téléchargement et assemblage, l’ISO a donné l’empreinte SHA‑256 suivante.

```text
92e6197e40b814c12eb319880da1d832815c369f33bd8ac8a4dc246b49a2fe78
```

| Contrôle | Résultat observé |
| --- | --- |
| ISO, SquashFS et initramfs | Empreinte vérifiée, extraction intégrale de SquashFS en mode strict et décompression de l’initramfs. |
| Recherche d’identifiants | Gitleaks sans alerte sur huit commits lors du contrôle initial. Aucun motif de clé privée ou de jeton dans 2 808 fichiers contrôlés de l’ISO et de l’initramfs. Ce contrôle par signatures comporte des limites. |
| Données personnelles | Une adresse d’auteur hors alias GitHub apparaît dans les métadonnées de l’historique. Elle n’est pas reproduite dans ce rapport. |
| Comptes persistants de l’image | Aucun compte avec un mot de passe non verrouillé dans l’arbre de départ. Le compte Live est créé par Casper au démarrage. |
| Chaîne Secure Boot | Shim 15.8 signé par la chaîne Microsoft UEFI CA 2011. GRUB EFI signé par Canonical. Démarrage effectif en QEMU avec Secure Boot et support USB émulé. |
| Disques | Un disque ext4 et sa partition en lecture seule et sans montage en amorçage UEFI de référence. Le contrôle 0.1.1 vérifiait l’état du disque et son empreinte. Les tentatives d’écriture sur deux disques contenant des fichiers font partie du contrôle renforcé. |
| Réseau et bureau | DHCP en NAT, route, DNS, HTTP 200 via HTTPS et processus de session Xfce observés. |
| Sécurité Ubuntu | 27 avis USN applicables au 6 décembre 2026 dans le relevé OpenSCAP, dont OpenSSL et LightDM. Le scan a aussi renvoyé 45 définitions indéterminées et 625 non satisfaites. Une définition positive supplémentaire identifie la version Ubuntu. |
| Firefox | La 0.1.1 contient Firefox 160.0.1. Mozilla a depuis publié Firefox 161 avec des correctifs de sécurité et indique 161.0.1 comme version stable le 6 décembre. |
| Démarrage et provenance | La somme du gabarit d’origine correspond à celle signée par la clé officielle Ubuntu CD Image (2012). L’ancien média conservait l’identifiant Lubuntu et des paquets hors du système Live dans `/pool` et `/dists`. |
| Confidentialité réseau | La recette utilise les dépôts Ubuntu et Mozilla. Les jeux téléchargent leurs clients via Flathub quand l’utilisateur le demande. Mozilla documente la collecte de données de Firefox. |

L’ancienne image est conservée pour l’archive du projet et les comparaisons avec la vidéo. Les paquets de sécurité et les éléments de redistribution ci-dessus rendent sa diffusion en l’état inadaptée.

### Journaux

- [Extraction et redémarrage de l’image 0.1.1](https://github.com/r57137693/testISOChatgpt/actions/runs/47652239194)
- [Inventaires, signatures et avis Ubuntu](https://github.com/r57137693/testISOChatgpt/actions/runs/47652869326)
- [Vérification de la signature Canonical et des sources OpenSSL](https://github.com/r57137693/testISOChatgpt/actions/runs/47653266174)
- [Avis de sécurité Firefox 161](https://www.mozilla.org/en-US/security/advisories/mfsa2026-131/)
- [Avis concernant OpenSSL](https://ubuntu.com/security/notices/USN-9466-1)

## Limites matérielles

Secure Boot dépend des clés et révocations propres à la machine. La réussite du profil QEMU avec Microsoft UEFI CA 2011 ne valide pas les machines qui ne font confiance qu’aux nouvelles clés. Secure Boot vérifie la chaîne de démarrage et le noyau signé. Vérifie le SHA‑256 de l’ISO pour contrôler aussi l’initramfs et le système Live.

Le test de la GTX 950M, de PRIME, du rendu Intel et AMD natif, du Wi-Fi, du Bluetooth, de la sortie audio et de la veille exige du matériel physique. Le rendu logiciel et le réseau NAT de QEMU servent de tests distincts. Consulte [le guide d’essai](GUIDE-PUBLIC.md) et [l’inventaire des licences](LICENCES.md).

## Candidat 0.1.2

Le [workflow de construction et de validation](https://github.com/r57137693/testISOChatgpt/actions/runs/47652792028) et la préparation des sources correspondantes sont en cours. Les modifications de cette recette concernent les paquets de sécurité, la protection des disques, le compte Live, la confirmation de Calamares, les fichiers de démarrage hérités et l’outillage de vérification. La diffusion dépend des résultats réels.
