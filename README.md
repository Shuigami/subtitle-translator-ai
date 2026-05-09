# Subtitle Translator AI

Pipeline **vidéo → audio → transcription (Whisper)** → **traduction (MarianMT / Helsinki-NLP)** avec interface web (**FastAPI** + frontend statique) et export **SRT**.

## Fonctionnalités

- Détection automatique de la langue parlée (Whisper)
- Traduction hors ligne vers plusieurs langues cibles (pairs `opus-mt`, pivot anglais si besoin)
- Génération d’un fichier `.srt` et téléchargement depuis l’UI
- Prévisualisation vidéo avec sous-titres bilingues

## Arborescence

```
subtitle-translator-ai/
├── subtitle_translator/    # Backend Python (API, pipeline, STT, traduction, SRT)
├── frontend/               # UI statique (HTML / CSS / JS)
├── uploads/               # Vidéos reçues (gitignored)
├── outputs/               # Fichiers .srt générés (gitignored, .gitkeep conservé)
└── docs/                  # Rapports de sprint (cours)
```

## Prérequis

- **Python 3.13+**
- **ffmpeg** disponible dans le `PATH`
- Dépendances listées dans `pyproject.toml` / `requirements.txt`

### ffmpeg

```bash
# Debian / Ubuntu
sudo apt update && sudo apt install -y ffmpeg
```

## Installation

### Avec [uv](https://github.com/astral-sh/uv) (recommandé)

```bash
uv sync
```

### Avec pip

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

## Lancement

À la racine du dépôt :

```bash
uv run uvicorn subtitle_translator.api:app --reload --host 127.0.0.1 --port 8000
```

Puis ouvrir **http://127.0.0.1:8000** dans le navigateur.

- API interactive : http://127.0.0.1:8000/docs  
- Santé du service : `GET /health`

## Endpoints principaux

| Méthode | Chemin           | Description                          |
|---------|------------------|--------------------------------------|
| `POST`  | `/process-video` | Form : fichier vidéo + `target_language` (code ISO, ex. `en`, `fr`) |
| `GET`   | `/download-srt/{filename}` | Téléchargement du SRT produit |

## Limitations

- Premiers lancements : téléchargement des **poids Whisper** et des modèles **MarianMT** (stockage Hugging Face / cache local).
- Certains couples de langues peuvent être indisponibles selon les modèles `opus-mt` ; le pipeline retombe alors sur une chaîne ou sur le texte source.
- Performance et VRAM dépendent de la taille du modèle Whisper (`small` par défaut dans le code).

## Équipe (8INF887 – apprentissage profond)

Flavien Baron · Ewan Schwaller · Thomas Gourjault · Laure Warlop  
Enseignant : Kévin Bouchard

## Licence

Usage dans le cadre du projet universitaire sauf indication contraire.
