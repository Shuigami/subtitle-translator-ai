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

## Partie Traduction
Conformément à la planification du sprint 1, j'ai optimisé le module de traduction pour le rendre plus robuste et performant. 

J'ai également intégré les modifications nécessaires pour l'affichage bilingue demandé dans la partie interface.

### Travail réalisé
- **Support du GPU (CUDA)** : Ajout de la détection automatique de CUDA pour accélérer la traduction via la carte graphique si elle est disponible.
- **Traduction segmentée et robuste** : Le script traite désormais les segments de manière groupée (batching) pour une meilleure performance tout en conservant scrupuleusement les métadonnées de temps.
- **Support bilingue** : Modification de la structure de retour pour inclure le champ `original_text`. Chaque segment contient maintenant à la fois le texte source et le texte traduit, permettant à l'interface de les afficher simultanément.
- **Gestion des erreurs** : Ajout de blocs try/except lors du chargement des modèles et du traitement pour éviter de faire planter le pipeline complet si une langue n'est pas supportée.
- **Correction d'intégration** : Mise à jour de `backend/pipeline.py` pour s'adapter à la nouvelle signature de la fonction de traduction qui accepte l'objet complet de transcription de Whisper.

### Bilan
Ce qui marchait bien :
- L'optimisation avec `lru_cache` a considérablement réduit le temps de réponse lors de traductions successives.
- L'ajout de `original_text` a simplifié le travail de l'interface pour l'affichage bilingue.

Ce qui était plus dur :
- Gérer les dépendances de `torch` et `transformers` selon les environnements (CPU vs GPU).
- S'assurer que les codes de langue détectés par Whisper correspondent bien aux noms des modèles sur Hugging Face.

Ce que j'ai appris :
- Optimisation des performances de modèles de Deep Learning en production.
- Gestion de la mémoire et accélération matérielle.


## Partie extract_audio et speech_to_text
J'ai implémenté un module de détection automatique de la langue afin d’identifier la langue originale des segments transcrits. Cela permet d’adapter dynamiquement les étapes de traitement suivantes.

En parallèle, j’ai modifié la structure du fichier JSON généré pour ajouter un champ conservant le texte original avant traduction. Cette amélioration permet de garder une trace de la transcription initiale et facilite les comparaisons ou corrections futures.

J’ai effectué plusieurs tests pour valider la détection de langue sur différents extraits et vérifier la bonne intégration du nouveau champ dans le JSON.

### Bilan  
Ce qui marchait bien :  
- La détection automatique de la langue fonctionne correctement sur des cas simples  
- Le champ de texte original est bien intégré et exploitable  

Ce que j'ai appris :  
- L’importance de conserver les données brutes pour garantir la traçabilité et améliorer le résultat final