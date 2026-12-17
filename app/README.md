# Kelma — ASR et traduction de la parole tunisienne

Prototype de transcription de l’audio tunisien et de traduction vers l’anglais, organisé
selon l’architecture du plan :

- `backend/app/` : API FastAPI, prétraitement, services ASR et traduction, registre des modèles.
- `frontend/` : interface Streamlit.
- `models/best/` : modèle de transcription (Partie A), téléchargé depuis Kaggle.
- `models/D1/` et `models/C1/` : modèles de traduction (Partie B), voir
  [Traduction vers l’anglais](#traduction-vers-langlais).
- `backend/tests/` : tests du prétraitement audio et des fonctions de traduction.

## Pré-requis

- Python 3.10 ou plus récent.
- Les fichiers Kaggle dans `models/best/` : `model.safetensors`, `config.json`,
  `generation_config.json` et `tokenizer.json`.
- Pour la traduction, les poids `model.safetensors` de `models/D1/` et `models/C1/`
  (voir plus bas).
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
py -3.12 -m venv .venv   # ou : python -m venv .venv si le lanceur py n’est pas installé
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
- Traduction vers l’anglais selon deux approches, directe et en cascade, et comparaison
  côte à côte des deux.
- Affichage RTL, durée, temps de traitement, lecteur audio et téléchargement du texte.
- Les fichiers audio ne sont pas conservés après le traitement.

L’API est exposée sur `POST /api/asr` (transcription), `POST /api/translate` (traduction)
et l’état des modèles sur `GET /api/health`. L’évaluation et le déploiement restent prévus
pour les phases suivantes du plan.

## Traduction vers l’anglais

Les deux systèmes de traduction de la Partie B (notebook 02) sont intégrés :

| Approche | Modèle | Dossier |
|---|---|---|
| Directe | D1 : un seul modèle, de l’audio à l’anglais (Whisper-small affiné sur TEDxTN) | `models/D1/` |
| Cascade | modèle de transcription de la Partie A (`models/best/`), puis C1 : traduction du texte (NLLB-200 600M affiné sur TEDxTN) | `models/C1/` |

**Poids des modèles.** Les fichiers de configuration et les tokenizers sont versionnés ;
seuls les poids `model.safetensors` (exclus par le `.gitignore`) sont à récupérer dans la
sortie Kaggle du notebook 02 (`partB_outputs/models/D1/best/` : 461 Mo ;
`partB_outputs/models/C1/best/` : 1,2 Go) et à placer dans `models/D1/` et `models/C1/`.
Les poids restent privés (licence CC BY-NC-ND du corpus TEDxTN). Pour placer les modèles
ailleurs, définir `KELMA_E2E_DIR` et `KELMA_MT_DIR` avant de lancer l’API.

**API.** `POST /api/translate` reçoit `file` (audio) et `mode` (`e2e`, `cascade` ou `both`,
par défaut `both`) et renvoie :

```json
{
  "mode": "both",
  "target_lang": "en",
  "duration_s": 3.7,
  "cascade": {
    "transcription": "...",
    "translation": "...",
    "timings_ms": {"asr": 8700, "mt": 3400, "total": 12100}
  },
  "e2e": {"translation": "...", "timings_ms": {"total": 6900}}
}
```

Les modèles sont chargés à la première requête qui en a besoin. Sur CPU, compter quelques
secondes à quelques dizaines de secondes par clip selon la durée et l’approche.

## Tests

```powershell
python -m unittest discover -s backend/tests -v
```
