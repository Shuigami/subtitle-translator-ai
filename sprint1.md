# 8INF887 - Apprentissage profond - Hiver 2026 - 01
## Projet final - Deep Learning 
    27/03/2026
    Professeur : Kévin Bouchard
    Sujet : Sous-titrage et traduction automatique de films/vidéos

## Membres de l'équipe
> Flavien Baron & Ewan Schwaller & Thomas Gourjault & Laure Warlop

## Partie interface utilisateur
J'ai créé la structure HTML de l'interface séparée en 3 sections : upload, traitement, résultat.
Ensuite pour rendre le site attractif, j'ai développé le CSS sur un thème violet assez clair avec une navbar, une upload zone et un lecteur vidéo.
Pour pouvoir naviguer entre les pages, upload un fichier, simuler le pipeline, lire une vidéo, synchroniser les sous-titres, exporter le .srt, j'ai implémenté le JavaScript.
Pour que tout fonctionne correctement, j'ai lié avec le backend via l'API `Post /process-video`
J'ai tester avec une vidéo MP4.

### Captures d'écrans
![upload](interface-upload.png)
![traitement](interface-traitement.png)
![resultat](interface-resultat.png)

### Planification pour le sprint suivant

- Détecter automatiquement la langue original du fichier
- Afficher texte original et traduit
- Mettre à jour le mapping des champs du choix de sélection des langues
- Brancher la langue cible sélectionnée dans l'appel API

### Bilan
Ce qui marchait bien :
- Bonne structure HTML
- Synchronisation des sous-titres donne un résultat propre
- Le branchement avec le backend était pas si compliqué
Ce qui était plus dur :
- Comprendre les erreurs de la console JavaScript 
- Comprendre la structure des données retournées par le backend pour adapter le mapping
Ce que j'ai appris :
- Bien structuré une interface
- Faire des appels API avec fetch en JavaScript
- Travailler en équipe avec un backend développé par d'autres



