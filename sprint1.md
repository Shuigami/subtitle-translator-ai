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

## Lancement du serveur
```Bash
uvicorn backend.main:app --reload 
```

### Captures d'écrans

![](interface-upload.png){width=50%}

\newpage
![](interface-traitement.png){width=50%}
![](interface-resultat.png){width=50%}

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

## Partie extract_audio et speech_to_text

J'ai développé le module d'extraction audio pour isoler la piste sonore des vidéos uploadées et la convertir dans un format exploitable par le moteur de transcription.

Ensuite, j'ai mis en place l'étape speech_to_text pour transformer l'audio en segments textuels horodatés, afin de préparer la génération des sous-titres.
J'ai testé sur plusieurs extraits vidéo afin de vérifier la qualité de la transcription et la cohérence des timestamps.

### Planification pour le sprint suivant

- Détection automatique de la langue initiale
- Pouvoir gérer d'autres langues que le français et l'anglais
- Ajouter un champ qui conserve le texte initial avant traduction dans le json

### Bilan

Ce qui marchait bien :

- L'extraction audio fonctionne sur les formats testés
- La transcription fournit des segments exploitables pour le sous-titrage

Ce qui était plus dur :

- Gérer les différences de qualité audio entre les vidéos

Ce que j'ai appris :

- Mieux comprendre les limites d'un modèle speech_to_text selon le contexte sonore (c'est plus complique si il y a de la music en fond ou si la prononciation est écorché).

## Partie Traduction
J'ai implémenté le module de traduction en utilisant les modèles `MarianMT` de Hugging Face. Contrairement à une traduction de texte brut, j'ai conçu le module pour qu'il traite des segments (dictionnaires contenant le texte et les timestamps), ce qui permet de traduire tout en conservant la synchronisation temporelle nécessaire pour les sous-titres.

Le script `translate.py` est déjà intégré au pipeline global et permet de traduire du français vers l'anglais (extensible à d'autres langues).

### Planification pour le sprint suivant

- **Sprint 2** : Implémenter la traduction segment par segment de manière plus robuste et optimiser le chargement des modèles.
- **Sprint 3** : Ajouter le support pour de multiples langues cibles et améliorer la gestion des erreurs si un modèle n'est pas disponible.

### Bilan
Ce qui marchait bien :

- L'utilisation de `MarianMT` permet une traduction hors-ligne rapide.
- La structure de données (segments) est compatible avec ce que renvoie Whisper.

Ce qui était plus dur :

- Gérer l'installation des dépendances (`transformers`, `torch`, `sentencepiece`).
- Maintenir la cohérence du texte sur des segments très courts.

Ce que j'ai appris :

- Manipulation des modèles de Deep Learning via la bibliothèque Transformers.
- Gestion du batching pour accélérer le traitement.

## Partie Backend / Pipeline

Dans le cadre du sprint 1, mon rôle a été de mettre en place la logique backend du projet et de connecter les différents modules développés par l’équipe. J’ai créé un backend avec FastAPI permettant de recevoir une vidéo envoyée depuis l’interface web grâce à un endpoint `POST /process-video`.

Le backend sauvegarde le fichier vidéo envoyé, lance l’extraction audio, appelle ensuite le module de transcription, puis le module de traduction. L’objectif du sprint 1 était d’obtenir un pipeline minimal fonctionnel allant de la vidéo jusqu’au texte traduit exploitable par l’interface.

J’ai également utilisé Swagger pour tester l’API et vérifier le bon fonctionnement du traitement de bout en bout. Cette étape m’a permis de valider l’intégration entre les différents composants du projet et de détecter plusieurs problèmes liés à l’environnement technique.

### Planification pour le sprint suivant

- Corriger la structure des segments retournés afin de conserver à la fois le texte original et le texte traduit
- Générer automatiquement un fichier `.srt` côté backend
- Ajouter le passage dynamique de la langue cible depuis le frontend
- Améliorer la gestion des erreurs et la robustesse du pipeline

### Bilan

Ce qui marchait bien :

- Le backend FastAPI fonctionne et permet de lancer le pipeline complet
- L’API communique correctement avec le frontend
- Les tests via Swagger ont permis de valider le traitement de bout en bout

Ce qui était plus dur :

- Comprendre le fonctionnement de Git et du travail sur branche
- Gérer les dépendances nécessaires au pipeline (`ffmpeg`, `openai-whisper`, `sentencepiece`, `transformers`)
- Comprendre et corriger les erreurs d’intégration entre backend et frontend

Ce que j’ai appris :

- Créer une API backend simple avec FastAPI
- Orchestrer plusieurs modules IA dans un pipeline unique
- Tester une API avec Swagger
- Travailler en équipe avec Git/GitHub sur une branche dédiée


