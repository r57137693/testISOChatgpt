# Licences, sources et crédits de Sillage OS

Sillage OS est une image expérimentale d’un système Ubuntu 26.04 LTS avec le bureau Xfce. Les noms et les marques d’Ubuntu, Mozilla, Intel, AMD et NVIDIA désignent leurs composants ou plateformes. Sillage OS est un projet indépendant.

| Composant | Origine et conditions |
| --- | --- |
| Recette de construction, configuration, identité Sillage et illustration du Jura | Sources du projet. Les originaux SVG sont dans `rootfs/usr/share/backgrounds/sillage` et `rootfs/usr/share/icons/hicolor/scalable/apps`. L’image ne contient pas de photographie de fond d’écran importée. |
| Xfce, noyau et autres paquets Ubuntu | Archive APT Ubuntu et paquetages upstream. Les textes de licence livrés par les paquets se trouvent dans `/usr/share/doc/<paquet>/copyright`. Les licences GNU communes se trouvent dans `/usr/share/common-licenses`. |
| Micrologiciels Intel, AMD, NVIDIA et réseau | Paquets Ubuntu de micrologiciels. Consulter leurs textes de licence et les listes de fichiers associées. Les conditions varient selon le micrologiciel. |
| Pilote NVIDIA Linux 580 | Paquets signés Ubuntu, module de noyau signé et bibliothèques NVIDIA. Les textes fournis avec les paquets détaillent les droits et limitations. La licence NVIDIA prévoit une exception de redistribution des binaires Linux à condition de les conserver intacts. |
| Firefox et langue française | Paquets du dépôt APT officiel Mozilla. Le code de Firefox est en grande partie sous MPL 2.0. La redistribution sous la marque Firefox doit respecter la politique Mozilla, notamment la distribution gratuite de la version stable la plus récente, livrée sans modification. |
| Polices Noto | Paquets Ubuntu `fonts-noto-*` et notices SIL Open Font License disponibles à côté de la documentation des paquets. |
| Flatpak | Client fourni par Ubuntu. Prism Launcher, Heroic et Steam sont téléchargés depuis Flathub quand l’utilisateur le demande. Leurs conditions respectives s’appliquent aux logiciels téléchargés. |
| Démarrage BIOS, GRUB et Shim | Le candidat conserve les composants de démarrage signés issus du support officiel Lubuntu. Leurs identités et versions doivent correspondre à leurs sources et licences respectives. |

Le manifeste `filesystem.manifest` identifie les binaires installés. L’inventaire d’audit relie chaque paquet à son nom et à sa version source. La distribution publique doit fournir les textes de licence, l’accès aux sources correspondantes selon leurs conditions et la provenance des binaires de démarrage. La présence d’un lien dans un inventaire de travail ne prouve pas la disponibilité permanente de la source.

- [Politique de propriété intellectuelle de Canonical](https://canonical.com/legal/intellectual-property-policy)
- [Précisions de la FSF sur la politique Canonical](https://www.fsf.org/news/canonical-updated-licensing-terms)
- [Politique de redistribution de Mozilla](https://www.mozilla.org/en-US/foundation/trademarks/distribution-policy/)
- [Licence du pilote GeForce NVIDIA](https://www.nvidia.com/en-au/drivers/geforce-license/)
- [Licences des polices Noto](https://github.com/notofonts/notofonts.github.io)

La correction de LightDM provient de la source officielle Ubuntu `1.32.0-6ubuntu4.1` (USN-9263-1). Les binaires Sillage `1.32.0-6ubuntu4.1~sillage1` sont reconstruits sur Ubuntu 26.04. La recette vérifie les empreintes des fichiers source de Canonical et fournit les sources de la reconstruction à côté du média.
