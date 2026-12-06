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

## Candidats 0.1.2

Le premier candidat 0.1.2 a été téléchargé sous forme de deux fichiers depuis son brouillon GitHub. Son SHA‑256 reconstitué est `86f1faf0ea2d04c5382bd50f06def5ef99f42795acee281cff07288befd93ddc`. Son inventaire confirme la présence de Firefox 161.0.1, d’OpenSSL 3.5.5-1ubuntu3.8 et du pilote NVIDIA 580.196.07 empaqueté par Ubuntu.

Les essais indépendants ont atteint le noyau en BIOS, en UEFI et en UEFI Secure Boot sur une clé USB émulée. Dans les trois modes d’essai, quatre tentatives d’écriture par session ont été refusées par le noyau sur les deux disques témoins et leurs partitions. Les deux partitions contenaient un fichier témoin. Le DHCP, le DNS, le HTTPS et le démarrage de Xfce ont été observés. Le scénario complet est resté en échec avant le contrôle final de l’empreinte des disques et les tests applicatifs. Le contrôle NetworkManager s’exécutait sous l’identité graphique de test hors de la session d’ouverture de XFCE.

Le mode Installer a été sélectionné depuis le menu GRUB UEFI. Il a atteint Xfce et les disques sont restés démontés. La première boîte d’avertissement a échoué avec `This option is not available. Please see --help for all possible usages.`. Les journaux n’ont enregistré aucun démarrage de Calamares et le test du parcours est resté en échec.

La recette suivante corrige le contrôle des autorisations sur le processus de la vraie session graphique, reconnaît les fins de ligne de la console série et exige la sélection explicite d’**Ouvrir Calamares**. Le nouveau dialogue a été ouvert et annulé sous Xvfb avec Zenity 4.2.1. La recette compacte aussi le média en conservant une seule copie de l’initramfs Live et en prévoyant sa recréation dans le système installé. Un candidat intermédiaire est descendu à 2 130 313 216 octets et a pu être joint sous forme d’un seul fichier GitHub. L’image issue du dernier correctif doit passer sa propre validation.

La collecte des sources du premier candidat a traité 606 versions, vérifié l’empreinte de 1 874 fichiers de source et inventorié cinq références externes exactes. Les archives sont jointes au brouillon GitHub en deux parties. Elles ne seront associées à l’image corrigée qu’après comparaison des manifestes réels.

- [Tests du candidat intermédiaire](https://github.com/r57137693/testISOChatgpt/actions/runs/47654339279)
- [Contrôle du dialogue sous Xvfb](https://github.com/r57137693/testISOChatgpt/actions/runs/47656064954)
- [Provenance et collecte des sources](https://github.com/r57137693/testISOChatgpt/actions/runs/47654930837)
- [Compilation de l’image corrigée](https://github.com/r57137693/testISOChatgpt/actions/runs/47655900149)
- [Contrôle des fichiers téléchargés depuis GitHub](https://github.com/r57137693/testISOChatgpt/actions/runs/47655952505)
- [Matrice QEMU du candidat corrigé](https://github.com/r57137693/testISOChatgpt/actions/runs/47655952459)

### Locale graphique et avis résiduels

Sur un autre candidat, le verrouillage de l’administration sans authentification et l’autorisation NetworkManager de la vraie session Xfce ont été observés. Le terminal a produit le résultat attendu et les fenêtres de Thunar et de Mousepad se sont ouvertes. Firefox a créé une fenêtre et interrogé ses services Mozilla. La locale de test ASCII empêchait de lire correctement le titre UTF‑8 de la fenêtre. Elle empêchait aussi Zenity de décoder le texte accentué de l’avertissement. L’erreur de Zenity a été reproduite sous Xvfb en locale `C`. Le même dialogue est visible et annulable sous `C.UTF-8`.

L’audit de sécurité du candidat après mises à jour a relevé trois avis Ubuntu encore applicables. Les deux avis Qt concernent des dénis de service. L’avis LightDM USN-9263-1 concerne une élévation locale de privilèges depuis le compte du greeter. L’image suivante applique le correctif Ubuntu provenant de l’archive signée, avec des binaires recompilés pour Ubuntu 26.04. L’installation des paquets et l’effet du correctif doivent être vérifiés sur le candidat correspondant.

- [Capture des modes UEFI, Secure Boot et Installer du candidat avant correction de la locale](https://github.com/r57137693/testISOChatgpt/actions/runs/47655952459)
- [Reproduction de l’erreur de locale](https://github.com/r57137693/testISOChatgpt/actions/runs/47658238635)
- [Vérification de la source officielle du correctif LightDM](https://github.com/r57137693/testISOChatgpt/actions/runs/47658699136)
- [Avis Ubuntu LightDM](https://ubuntu.com/security/notices/USN-9263-1)
- [Avis Ubuntu Qt5Compat et Qt](https://ubuntu.com/security/notices/USN-9189-1)
- [Avis Ubuntu Qt sur le traitement XML](https://ubuntu.com/security/notices/USN-9223-1)

### Appareils, audio et réseau observés

L’inventaire réel confirme les firmwares `iwlwifi-7265-17.ucode.zst` et `iwlwifi-7265D-29.ucode.zst`. La présence de ces fichiers atteste qu’ils sont livrés. Le Wi-Fi de la carte Intel 7265 doit être éprouvé sur le matériel.

Le diagnostic depuis XFCE en VM a rapporté le moteur Mesa llvmpipe et une sortie HDA gérée par PipeWire. La capture WAV produite par QEMU contenait 68 050 échantillons dépassant le seuil de silence à 44,1 kHz. Ce résultat porte sur un candidat intermédiaire. Le contrôle automatisé suivant utilise le client natif WirePlumber et conserve l’enregistrement de la carte virtuelle après avoir joué le fichier de test.

Lors du premier lancement de Firefox, le relevé DNS de la VM a vu `firefox.settings.services.mozilla.com`, `firefox-settings-attachments.cdn.mozilla.net` et `firefox-portal-detection.com`. Firefox est livré avec ses réglages Mozilla. Le relevé DNS ne décrit que les requêtes observées pendant le scénario.

- [Inventaire et sécurité du candidat intermédiaire](https://github.com/r57137693/testISOChatgpt/actions/runs/47655952505)
- [Sortie OpenGL, périphérique ALSA et enregistrement sonore](https://github.com/r57137693/testISOChatgpt/actions/runs/47660287329)
- [Reconstruction du correctif LightDM](https://github.com/r57137693/testISOChatgpt/actions/runs/47659024880)
- [Construction de l’image avec LightDM corrigé et capture audio](https://github.com/r57137693/testISOChatgpt/actions/runs/47660190920)

## Résultats de l’ISO 0.1.2 retenue pour diffusion

Le fichier testé mesure 2 130 313 216 octets. L’image a été retéléchargée depuis GitHub et chaque exécution indépendante a vérifié l’empreinte ci-dessous avant son utilisation.

```text
1b5eb662ad10c7c24b2c46bbd0761f8c044bcc79bbb3d3feecc8bbd0e77e6228  sillage-0.1.2-amd64.iso
```

| Contrôle | Résultat observé |
| --- | --- |
| BIOS, UEFI et UEFI Secure Boot | Les trois sessions **Essayer** ont démarré. Le test Secure Boot a lu l’état actif dans le micrologiciel virtuel et confirmé le support USB émulé. |
| Protection effective des disques | Deux disques témoins GPT contenant des fichiers, un en ext4 sur VirtIO et un en EFI/FAT sur SATA. Les deux disques et leurs partitions sont restés en lecture seule et démontés en mode **Essayer**. Les quatre tentatives d’écriture par scénario ont été refusées. Les deux empreintes après l’arrêt correspondaient aux empreintes initiales. |
| Mode Installer | Entrée réellement sélectionnée dans GRUB UEFI. Disques disponibles sur demande, sans montage. L’avertissement a été affiché puis annulé. Aucun processus Calamares n’a été lancé. Les deux disques sont restés identiques octet pour octet après l’arrêt. |
| Interface et applications | Session Xfce ouverte, même processus de panneau après l’intervalle de contrôle, Terminal capable d’exécuter une commande, fenêtres de Thunar et Mousepad visibles, page locale ouverte dans Firefox. |
| Graphiques et audio | Rendu OpenGL 4.6 via Mesa llvmpipe sur la carte virtuelle sans NVIDIA. Le test a joué un fichier WAVE par PipeWire et enregistré 68 050 échantillons dépassant le seuil de silence à 44,1 kHz sur la sortie HDA émulée. |
| Réseau et mises à jour | Ethernet virtuel en NAT, DHCP, route, DNS, HTTPS. `apt-get update` a récupéré les index signés Ubuntu et Mozilla. La simulation de mise à jour n’a proposé aucun nouveau paquet lors de cette exécution. Le relevé du test n’a montré aucune écoute TCP hors boucle locale. |
| Intégrité et secrets | SHA‑256 de la pièce jointe GitHub, extraction stricte de SquashFS et de l’initramfs. Aucune correspondance détectée dans 2 802 fichiers contrôlés. Le dernier passage Gitleaks n’a signalé aucune fuite dans l’historique scanné. Une adresse d’auteur personnelle reste présente dans les métadonnées historiques du dépôt. |
| Avis Ubuntu | LightDM est corrigé par reconstruction de la source officielle pour Ubuntu 26.04. L’analyse retient deux avis Qt de sévérité moyenne, 650 définitions non satisfaites et 45 indéterminées. Une définition positive supplémentaire identifie la plateforme Ubuntu. |
| Paquets et licences | Versions et sources correspondantes comparées. Les sources libres de l’archive Ubuntu et celles du paquet LightDM reconstruit accompagnent le média. Les références externes identifient les sources Mozilla aux versions correspondantes et le pilote propriétaire NVIDIA. |

La chaîne Secure Boot se sert d’un Shim signé par Microsoft UEFI CA 2011. Lors du démarrage UEFI USB émulé, GRUB a aussi émis un message concernant `/boot/` avant de poursuivre jusqu’au bureau. À l’arrêt, Casper a affiché l’invite de retrait du média. Le test a attendu cette invite, envoyé Entrée puis vérifié l’extinction et les deux empreintes. Ce réglage se trouve dans le test sur l’hôte. L’ISO est restée identique.

Les essais graphiques et audio portent sur le matériel émulé. La GTX 950M et PRIME, l’accélération graphique Intel et AMD, le Wi-Fi et le Bluetooth, le son et la veille sur matériel physique, ainsi qu’une installation complète sur un disque dédié restent à éprouver. Les deux avis Qt concernent des dénis de service. Les correctifs correspondants sont signalés par Canonical comme étant disponibles via Ubuntu Pro.

- [Compilation de l’image et calcul de l’empreinte](https://github.com/r57137693/testISOChatgpt/actions/runs/47660190920)
- [Contrôles BIOS, UEFI, Secure Boot et empreintes des disques](https://github.com/r57137693/testISOChatgpt/actions/runs/47662784596)
- [Essai Installer jusqu’à l’arrêt confirmé](https://github.com/r57137693/testISOChatgpt/actions/runs/47663463180)
- [Audit du média re-téléchargé et sources correspondantes](https://github.com/r57137693/testISOChatgpt/actions/runs/47662558846)
- [Analyse de l’historique du dépôt](https://github.com/r57137693/testISOChatgpt/actions/runs/47662888031)
