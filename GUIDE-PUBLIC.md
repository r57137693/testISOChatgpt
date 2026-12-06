# Essayer Sillage OS

Sillage OS est un système expérimental créé avec une intelligence artificielle pour la vidéo « J’ai forcé deux IA à créer leur propre système d’exploitation ». Utilise-le pour des essais. Il n’est pas destiné à un usage quotidien en production.

## Configuration de départ

| Élément | Minimum pratique pour un essai | Recommandation |
| --- | --- | --- |
| Processeur | x86-64, 2 cœurs ou 2 vCPU | 4 cœurs ou 4 vCPU |
| Mémoire | 4 Gio | 8 Gio |
| Support USB | 8 Go | USB 3.0, 8 Go ou plus |
| Démarrage | BIOS pour Essayer ou UEFI | UEFI |
| Stockage | Aucun disque interne nécessaire en Live | Si tu testes Calamares, utilise un disque virtuel séparé de 30 Go ou plus |

Les ressources matérielles ci-dessus servent de repères de test. L’accélération 3D, la mise en veille, le Wi-Fi et le Bluetooth dépendent du matériel et du micrologiciel. L’installation Calamares depuis ce média exige un démarrage UEFI. La chaîne de démarrage UEFI Secure Boot dépend des clés et révocations propres à chaque machine.

## Créer une clé USB

1. Télécharge l’ISO et son fichier `.sha256` depuis la même version GitHub validée. Compare l’empreinte avant de graver la clé.
2. Branche une clé USB que tu peux effacer. Si plusieurs clés sont branchées, débranche celles que tu ne veux pas modifier.
3. Avec [Rufus](https://rufus.ie/), sélectionne la clé par son nom et sa capacité, puis choisis l’ISO. Clique sur **Démarrer**. Si Rufus propose les modes ISO et DD, sélectionne **DD**. La clé sélectionnée sera effacée.
4. Redémarre et ouvre le menu de démarrage de l’ordinateur. Sélectionne la clé en UEFI si disponible. Choisis **Essayer Sillage**.
5. Pour contrôler le mode Live, ouvre un terminal et exécute `lsblk -o NAME,MODEL,SIZE,RO,TRAN,MOUNTPOINTS`. Les disques internes et leurs partitions doivent indiquer `RO=1`. Arrête la session si tu observes autre chose.

Vérification sous Windows.

```powershell
Get-FileHash -Algorithm SHA256 .\sillage-0.1.2-amd64.iso
```

Sous Linux, dans le dossier contenant l’ISO et son fichier d’empreinte, exécute `sha256sum -c sillage-0.1.2-amd64.iso.sha256`. Sous macOS, utilise `shasum -a 256 sillage-0.1.2-amd64.iso` puis compare les valeurs. Si une version fournit des fichiers `.part-*`, reconstitue d’abord l’ISO et vérifie l’empreinte du fichier complet.

## Mode Live et installation

Le mode **Essayer Sillage** utilise une session temporaire. Par défaut, il masque les disques physiques dans le bureau, les place en lecture seule et ne recherche pas de partition de persistance. Le compte du mode **Essayer** dispose des applications et du réseau. Les actions d’administration et le montage des disques depuis le bureau sont restreints. Une personne qui modifie les paramètres de démarrage ou obtient les droits administrateur peut changer cette configuration.

**Installer Sillage** active un mode séparé qui rend les disques accessibles à l’installateur. Il faut ouvrir l’installateur puis confirmer les étapes de partitionnement. Un formatage ou une installation peut effacer tes données. Teste d’abord Calamares sur un disque jetable en VM.

## Connexions externes

Les mises à jour utilisent les archives Ubuntu et le dépôt officiel Mozilla. Les lanceurs de jeux ajoutent Flathub lors d’une installation demandée par l’utilisateur. Firefox conserve les paramètres livrés par Mozilla et dispose de ses propres réglages de collecte de données, de suggestions et de mises à jour de sécurité. Consulte **Paramètres → Vie privée et sécurité** dans Firefox pour modifier tes choix. [Documentation Mozilla](https://support.mozilla.org/fr/kb/partager-donnees-telemetrie-mozilla-aider-ameliorer-firefox)

La résolution locale LLMNR est désactivée. Les vérifications DNS en QEMU ont relevé des requêtes vers les services Mozilla de configuration, leur CDN et le service qui détecte les portails captifs lors de l’ouverture de Firefox. Les captures audio en QEMU concernent la sortie HDA émulée. Le son réel, la capture micro, les sorties HDMI et Bluetooth restent à vérifier selon le matériel.
