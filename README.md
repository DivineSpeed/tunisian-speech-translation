<p align="center">
  <img src="app/frontend/assets/kelma_logo.png" alt="Kelma" width="260">
</p>

<h1 align="center">Tunisian Speech Translation</h1>

<p align="center"><strong>Speech recognition and English translation for the Tunisian dialect, with Kelma, a web app to try it.</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/PyTorch-fine--tuning-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch">
  <img src="https://img.shields.io/badge/Hugging_Face-Whisper_·_NLLB-FFD21E?logo=huggingface&logoColor=black" alt="Hugging Face">
  <img src="https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Streamlit-frontend-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Kaggle-T4_GPU-20BEFF?logo=kaggle&logoColor=white" alt="Kaggle">
</p>

![Kelma transcribes a Tunisian recording, then translates it into English with both approaches](docs/images/demo.gif)

<p align="center"><em>The waiting times are shortened in this recording.</em></p>

## Highlights

- **Three fine-tuned models:** one Whisper-small writes down Tunisian speech, another translates it directly, and NLLB-200 translates the written text.
- **Word error rate from 114% to 36%** after fine-tuning Whisper-small on 25 hours of TEDx talks.
- **Two approaches compared fairly:** same recordings, same test set, three metrics, confidence intervals and a manual review of the errors.
- **Better than the published score for the same model:** 19.97 BLEU for our direct Whisper-small, against 18.53 in the [TEDxTN paper](https://aclanthology.org/2025.arabicnlp-main.22/).
- **Kelma, the web app:** record or upload up to 30 seconds of speech, then read the transcription and both translations side by side.

## Two approaches

![The cascade transcribes the speech then translates the text, the direct approach uses a single model](docs/images/approaches.svg)

## Results

Measured on 839 test segments from 6 talks that the models never saw during training. Higher is better.

| System | BLEU | chrF | COMET |
|---|---:|---:|---:|
| Whisper-small, not fine-tuned | 8.7 | 29.1 | 54.1 |
| Whisper-large-v3, not fine-tuned | 14.9 | 38.5 | 62.9 |
| Fine-tuned Whisper-small, then Jais-2-8B (an LLM), not fine-tuned | 15.4 | 44.0 | 65.2 |
| **Direct:** fine-tuned Whisper-small | 20.0 | 47.0 | 66.4 |
| **Cascade:** fine-tuned Whisper-small, then fine-tuned NLLB-200 | **23.4** | **49.8** | **67.4** |
| *Cascade with a perfect transcription* | *32.5* | *58.8* | *76.4* |

**What we learned**

- **The cascade wins on all three metrics**, but the gap is small in COMET, which looks at meaning.
- **Fine-tuning matters more than size:** the small fine-tuned Whisper beats the large one used as is.
- **Transcription errors cost the most:** with a perfect transcription, the cascade would gain 9 points in both chrF and COMET.

## Run it

### Notebooks

The notebooks are written in French and include all their results, so you can read them without running anything.

To run them again, use a GPU with 16 GB of memory, such as the free T4 on Kaggle. Start with notebook 01, then attach its output to notebook 02. The recordings are downloaded by the first notebook.

### Web app

The trained models are not published, because the [TEDxTN corpus](https://huggingface.co/datasets/fbougares/TEDxTN) is shared under CC BY-NC-ND 4.0. Train them with the notebooks, then copy these folders into the app:

| Notebook output | Copy to |
|---|---|
| Notebook 01: `whisper_ft_lr1e-5/best/` | `app/models/best/` |
| Notebook 02: `partB_outputs/models/D1/best/` | `app/models/D1/` |
| Notebook 02: `partB_outputs/models/C1/best/` | `app/models/C1/` |

You also need Python 3.10 or later, and FFmpeg for MP3 and M4A files.

```bash
cd app
pip install -r backend/requirements.txt -r frontend/requirements.txt

python -m uvicorn backend.app.main:app        # API: http://localhost:8000/docs
python -m streamlit run frontend/app.py       # in a second terminal: http://localhost:8501
```

It also runs without a GPU: the 2.5-second recording in the demo took 7 seconds with the direct model and 16.5 seconds with the cascade.

## Project structure

```
├── notebooks/
│   ├── 01_Tunisian_ASR.ipynb                  speech recognition: data, training, error analysis
│   └── 02_Speech_to_Text_Translation.ipynb    translation: both approaches, comparison, error analysis
└── app/
    ├── backend/                               FastAPI: audio checks, transcription, translation
    └── frontend/                              Streamlit interface
```

## Team

Built by [Mohamed Said Chbinou](https://github.com/DivineSpeed) and [Khalifa Ben Hassine](https://github.com/KhalifaBh03).

## References

Bougares et al. (2025), [TEDxTN: A Three-way Speech Translation Corpus for Code-Switched Tunisian Arabic - English](https://aclanthology.org/2025.arabicnlp-main.22/).
