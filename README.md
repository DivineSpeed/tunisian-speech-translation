# Traitement automatique de la parole tunisienne — corpus TEDxTN

Projet commun GenAI / NLP : reconnaissance automatique de la parole tunisienne (Partie A) et traduction de la parole tunisienne vers l'anglais (Partie B), sur le corpus **TEDxTN** (Bougares et al., 2025).

## 1. Contenu du dossier

| Fichier | Contenu |
|---|---|
| `01_Tunisian_ASR.ipynb` | **Partie A — ASR** : acquisition de l'audio, analyse du corpus, prétraitement et découpages, baseline Whisper zéro-shot, fine-tuning de Whisper-small, évaluation (WER, CER), analyse des erreurs. |
| `02_Speech_to_Text_Translation.ipynb` | **Partie B — traduction de la parole** (tunisien → anglais) : approche directe (Whisper fine-tuné pour la traduction) contre approche en cascade (ASR de la Partie A → traduction par NLLB, opus-mt ou un LLM), évaluation (BLEU, chrF, COMET), analyse des erreurs. |
| `03_Text_Normalization.ipynb` | Extension optionnelle 1 — normalisation du dialecte tunisien. **[à compléter par ses auteurs]** |
| `04_Dialect_Identification.ipynb` | Extension optionnelle 2 — identification des variantes dialectales. **[à compléter par ses auteurs]** |
| `README.md` | Ce fichier. |

Les notebooks remis sont les **versions exécutées** : toutes les sorties (tableaux, figures, analyses) y sont visibles sans réexécution.

## 2. Ordre d'exécution

```
01_Tunisian_ASR.ipynb  ──►  02_Speech_to_Text_Translation.ipynb
        │                          (utilise les sorties du 01)
        └──►  03_…, 04_…  [à compléter : dépendances éventuelles]
```

1. **Notebook 01** en premier : il télécharge les annotations et l'audio, construit les découpages train / dev / test et entraîne le modèle ASR. Ses sorties servent d'entrée au notebook 02.
2. **Notebook 02** ensuite : il réutilise tels quels l'audio, les découpages, les transcriptions produites par l'ASR et le modèle ASR fine-tuné du notebook 01 (rien n'est refait).
3. **Notebooks 03 et 04** : **[à compléter]**.

## 3. Environnement et dépendances

Les deux notebooks principaux ont été exécutés sur **Kaggle** (GPU NVIDIA T4) ; ils peuvent aussi s'exécuter sur Google Colab ou une machine locale disposant d'un GPU d'au moins 16 Go.

| | Notebook 01 | Notebook 02 |
|---|---|---|
| GPU | 1 × T4 (16 Go) minimum | 2 × T4 (un seul sert aux entraînements ; les deux servent au LLM du §10.4) |
| Internet | requis (annotations, audio, modèles) | requis (modèles pré-entraînés) |
| Paquets installés par le notebook | `transformers`, `accelerate`, `jiwer`, `soundfile`, `librosa`, `yt-dlp`, `peft`, `huggingface_hub`, `arabic-reshaper`, `python-bidi`, `tensorboard`, `seaborn`, `scipy` | `sacrebleu`, `jiwer`, `unbabel-comet` (version 2.3.1, depuis GitHub, commit figé : la version 2.2.7 de PyPI exige `transformers` < 5) |
| Fournis par l'image Kaggle | PyTorch, pandas, numpy, matplotlib | Python 3.13, PyTorch 2.11 (CUDA 13), `transformers` 5.20.2, pandas, numpy, matplotlib, seaborn |
| Outil système | `ffmpeg` (conversion audio) | — |

Le notebook 02 a besoin de `transformers` ≥ 5 : le modèle ASR du notebook 01 a été enregistré avec `transformers` 5.x.

## 4. Données et fichiers volumineux (non inclus)

Conformément aux consignes, **l'audio et les poids des modèles ne sont pas inclus** dans ce dossier.

- **Annotations** (transcriptions et traductions anglaises) : téléchargées automatiquement depuis le dépôt Hugging Face [`fbougares/TEDxTN`](https://huggingface.co/datasets/fbougares/TEDxTN) (fichiers `train/dev/test.csv` et `*.en.csv`).
- **Audio** : TEDxTN ne fournit que les liens des vidéos. Le notebook 01 (§5) télécharge les 108 conférences (YouTube, Facebook) avec `yt-dlp`, les convertit en WAV 16 kHz mono avec `ffmpeg` et vérifie leur alignement avec les annotations. Si le téléchargement automatique échoue, les fichiers `<audio_filename>.wav` peuvent être déposés à la main dans le dossier audio.
- **Sorties du notebook 01** (audio converti, découpages finaux, transcriptions de l'ASR, modèle ASR fine-tuné `whisper_ft_lr1e-5/best`) : disponibles comme sortie du notebook Kaggle de la Partie A **[à compléter : lien ou procédure d'accès]**.
- **Sorties du notebook 02** (prédictions, modèles fine-tunés D1, D2, C1, C1-gen, tableaux et figures) : dans la sortie du notebook Kaggle de la Partie B, dossier `partB_outputs/` (`preds/`, `models/`, `rapport/`) ; accès sur demande (notebook privé).
- **Licence** : le corpus est sous licence **CC BY-NC-ND 4.0** (usage non commercial, pas de redistribution de versions modifiées). Les modèles entraînés sur ce corpus ne sont donc pas publiés.

## 5. Reproduire les expériences

### Notebook 01 (Partie A)
1. Activer le GPU et Internet.
2. Premier passage conseillé avec `FAST_DEV = True` (quelques conférences, quelques dizaines de pas) pour valider le pipeline, puis `FAST_DEV = False`.
3. Les indicateurs `RUN_SECOND_CONFIG`, `RUN_AUGMENTATION` et `RUN_MMS_BASELINE` activent des expériences optionnelles, désactivées dans l'exécution remise.
4. Durée indicative : environ 9 h sur un T4 (dont ≈ 8 h 45 d'entraînement). **[à compléter / corriger par l'auteur]**

### Notebook 02 (Partie B)
1. **Entrées à attacher** : la sortie du notebook 01 (obligatoire) et, pour reprendre des résultats déjà calculés, la sortie d'une exécution précédente du notebook 02. Hors Kaggle, placer ces sorties dans `./input` ou indiquer leur emplacement dans la variable d'environnement `PARTB_INPUT_DIR`.
2. **Exécution par étapes** : chaque calcul lourd est une étape réglée dans `CFG["STAGES"]` : `"auto"` (charge le résultat s'il existe, sinon le calcule), `"force"` (recalcule) ou `"skip"` (ignore). Chaque étape enregistre son résultat dans `partB_outputs/`, ce qui permet de répartir les calculs sur plusieurs exécutions (limite de 12 h par session Kaggle) puis de tout régénérer dans une exécution finale qui ne fait que charger les résultats.
3. Premier passage conseillé avec `FAST_DEV = True` (40 segments par ensemble, quelques pas d'entraînement).
4. **Expérience C2 (LLM Jais-2-8B)** : le modèle est protégé sur Hugging Face ; il faut accepter ses conditions et fournir un jeton d'accès. Le notebook le lit dans un secret Kaggle `HF_TOKEN` ou, à défaut, dans un fichier `hf_token.txt` d'un jeu de données privé attaché (les secrets Kaggle ne sont pas transmis aux versions lancées en ligne de commande). Sans jeton, mettre `C2_test`, `C2_fs` et `C2_zs` à `"skip"`.
5. Durées mesurées sur un T4 :

| Étape | Durée |
|---|---|
| D0a / D0b (Whisper zéro-shot, inférence) | ≈ 5 / 8 min |
| D1 / D2 (fine-tuning de Whisper-small + décodage) | ≈ 3 h / 2 h 30 |
| C0-gen, C0 (traduction zéro-shot) | ≈ 3 / 8 min |
| C1-gen / C1 (fine-tuning d'opus-mt / de NLLB + traduction) | ≈ 45 min / 1 h 40 |
| C2 (Jais-2-8B, *few-shot* / zéro-shot, test complet) | ≈ 2 h 45 / 1 h 20 |
| COMET (13 systèmes, puis les 4 systèmes C2) | ≈ 5 min, puis ≈ 2 min |
| Exécution finale (tout chargé, rien recalculé) | ≈ 5 à 10 min |

## 6. Principaux résultats

| Partie | Système | Résultat sur le test |
|---|---|---|
| A (ASR) | Whisper-small fine-tuné, *beam search* 5 | WER 35,9 % (zéro-shot : 114,2 %) **[à confirmer par l'auteur]** |
| B (directe) | Whisper-small fine-tuné pour la traduction (D1) | BLEU 19,97 · chrF 47,0 · COMET 66,4 |
| B (cascade) | ASR fine-tuné → NLLB-600M fine-tuné (C1) | BLEU 23,39 · chrF 49,8 · COMET 67,4 |
| B (oracle) | transcription de référence → NLLB-600M fine-tuné | BLEU 32,54 · chrF 58,8 · COMET 76,4 |
| B (LLM) | ASR fine-tuné → Jais-2-8B, sans entraînement (zéro-shot / *few-shot*) | BLEU 15,35 / 13,58 · chrF 44,0 / 37,5 · COMET 65,2 / 62,3 |

Partie B : BLEU sensible à la casse et sans ponctuation, comme dans l'article ; COMET (`wmt22-comet-da`) × 100. Article de référence (Whisper-small fine-tuné, traduction directe) : 18,53 BLEU sur le test.

En résumé, pour la Partie B : la cascade adaptée bat l'approche directe adaptée (même Whisper-small) sur les trois métriques, mais l'écart est faible en COMET ; les erreurs de l'ASR restent le principal facteur limitant (l'oracle gagne ≈ 9 points de chrF et de COMET). Détails, verdicts des hypothèses et limites : notebook 02, résumé exécutif et §13.

## 7. Références

- Bougares, F., Mdhaffar, S., Elleuch, H. et Estève, Y. (2025). *TEDxTN: A Three-way Speech Translation Corpus for Code-Switched Tunisian Arabic - English.* ArabicNLP 2025. https://aclanthology.org/2025.arabicnlp-main.22/
- Les références complètes de chaque partie se trouvent à la fin de chaque notebook.
