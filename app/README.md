# Kelma — ASR tunisien

Prototype de transcription de l’audio tunisien organisé selon l’architecture du plan :

- `backend/app/` : API FastAPI, prétraitement, service ASR et registre des modèles.
- `frontend/` : interface Streamlit.
- `models/best/` : fichiers du modèle téléchargés depuis Kaggle.
- `backend/tests/` : tests du prétraitement audio.

## Pré-requis

- Python 3.10 ou plus récent.
- Les fichiers Kaggle dans `models/best/` : `model.safetensors`, `config.json`,
  `generation_config.json` et `tokenizer.json`.
- FFmpeg installé et disponible dans le `PATH` pour décoder les fichiers MP3 et
  M4A. WAV et les formats compatibles avec libsndfile n’en ont pas besoin.

Le service lit localement la configuration et le tokenizer du dossier `models/best/`;
aucun téléchargement depuis Hugging Face n’est nécessaire au démarrage.
`processor_config.json` et `tokenizer_config.json` sont conservés avec les artefacts.
Le tokenizer est construit à partir de `tokenizer.json`, car l’export Kaggle ne
contient pas les fichiers séparés `vocab.json` et `merges.txt`.

## Installation (Windows PowerShell)

À la racine du projet :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip install -r frontend/requirements.txt
```

L’installation standard de PyTorch convient à une exécution CPU. Pour utiliser un
GPU NVIDIA, installer d’abord la version de PyTorch adaptée à la version CUDA de la
machine en suivant la page officielle PyTorch.

## Lancement

Dans un premier terminal, depuis la racine :

```powershell
python -m uvicorn backend.app.main:app --reload
```

Dans un second terminal :

```powershell
python -m streamlit run frontend/app.py
```

L’interface est disponible par défaut à `http://localhost:8501`; l’API et sa
documentation OpenAPI sont disponibles à `http://localhost:8000` et
`http://localhost:8000/docs`. Le frontend appelle `http://127.0.0.1:8000`; pour
changer cette adresse, définir la variable d’environnement `KELMA_API_URL`.
Le modèle est chargé à la première requête ASR et réutilisé ensuite.

Pour placer les artefacts ailleurs, définir `KELMA_MODEL_DIR` avant de lancer
l’API. Le dossier indiqué doit contenir les fichiers de configuration et le
tokenizer, ainsi que `model.safetensors`.

## Fonctionnalités actuelles

- Import WAV, MP3, M4A, OGG ou FLAC et enregistrement depuis le navigateur.
- Conversion en mono 16 kHz, validation du silence, limite de 30 secondes et limite
  d’upload de 25 Mo.
- Transcription en arabe avec le checkpoint et le tokenizer Kaggle.
- Affichage RTL, durée, latence, lecteur audio et téléchargement du texte.
- Les fichiers audio ne sont pas conservés après le traitement.

L’API est exposée sur `POST /api/asr` et l’état du modèle sur `GET /api/health`.
Les fonctionnalités MT, E2E, évaluation et déploiement restent prévues pour les
phases suivantes du plan.

## Tests

```powershell
python -m unittest discover -s backend/tests -v
```
