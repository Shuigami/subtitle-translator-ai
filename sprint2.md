# 8INF887 - Apprentissage profond - Hiver 2026 - 01
## Projet final - Deep Learning 
    27/03/2026
    Professeur : Kévin Bouchard
    Sujet : Sous-titrage et traduction automatique de films/vidéos

## Membres de l'équipe
> Flavien Baron & Ewan Schwaller & Thomas Gourjault & Laure Warlop

## Interface

### Captures d'écran 
![upload](upload-sprint2.png)
![resultat](resultat-sprint2.png)

### Travail réalisé
Par rapport au sprint 1, j'ai apporté les améliorations suivantes :

- Affichage du texte original et du texte traduit dans le lecteur vidéo et dans la liste des segments
- Mise à jour du mapping des champs pour correspondre au format retourné par le backend
- Branchement de la langue cible sélectionnée dans l'appel API
- Détection automatique de la langue source — le sélecteur de langue source a été retiré de l'interface car Whisper détecte maintenant la langue automatiquement
- Correction d'un bug dans translate.py et pipeline.py pour que le pipeline complet fonctionne

### Planification pour la fin du projet
- Afficher le nom du fichier et la langue détectée dans la page résultat
- Surligner automatiquement le segment courant dans la liste 
  pendant la lecture de la vidéo
- Permettre de cliquer sur un segment pour sauter à ce moment 
  dans la vidéo
- Améliorer l'indicateur de chargement avec les vraies étapes 
  du pipeline en temps réel
- Ajouter un bouton plein écran au lecteur vidéo
- Afficher la durée totale et le nombre de segments dans 
  la page résultat
- Limiter les langues disponibles aux langues supportées 
  par le backend

### Bilan
Ce qui a bien marché :
- L'affichage bilingue fonctionne correctement avec le texte original en blanc et la traduction en violet
- Le pipeline complet fonctionne de bout en bout — upload vidéo, transcription, traduction, affichage

Ce qui était difficile :
- Déboguer les erreurs du backend sans connaître le code des autres membres
- Comprendre le format exact des données retournées pour adapter le mapping

Ce que j'ai appris :
- Comment déboguer une API avec la console du navigateur
- L'importance de bien définir le format des données échangées entre les membres d'une équipe dès le début du projet
