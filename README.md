# MSGAI - Project

## Idées

### Retriever

On veut d'abord évaluer plusieurs modèles de embeddings avec une datatbase plus
grande que celle qu'on a actuellement. Tout simplement de manière binaire (patent retrouvé ou pas).

#### Modèles

| # | Model | Role | Patent benchmark, nDCG@10 | License |
| --- | --- | --- | --- | --- |
| 1 | BM25 | Keyword baseline | 0.153 | none |
| 2 | [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Fine-tuning candidate | 0.167 | Apache 2.0 |
| 3 | [microsoft/harrier-oss-v1-0.6b](https://ai.azure.com/catalog/models/microsoft-harrier-oss-v1-0.6b) | Fine-tuning candidate | not tested | MIT |
| 4 | [nvidia/llama-nemotron-embed-1b-v2](https://huggingface.co/nvidia/llama-nemotron-embed-1b-v2) | Fine-tuning candidate | 0.181 (assumed same model) | NVIDIA Open Model License |
| 5 | [datalyes/patembed-base](https://huggingface.co/datalyes/patembed-base/blob/main/README.md) | Patent-specific reference | 0.167 | CC BY-NC-SA 4.0 |
| 6 | [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | Classic multilingual reference | 0.132 | MIT |
| 7 | [Qwen/Qwen3-Embedding-4B](https://huggingface.co/Qwen/Qwen3-Embedding-4B) | Ceiling, evaluation only | 0.187 | Apache 2.0 |
| 8 | [nvidia/Nemotron-3-Embed-8B-BF16](https://huggingface.co/nvidia/Nemotron-3-Embed-8B-BF16) | Optional ceiling, evaluation only | not tested | commercial use allowed per its card |

si la flemme tester seulement 1, 2, 3 ,4 et 7

### Génération de réponses

On peut faire jouer une sorte de "temperature" sur les top-k patents retrouvés
comme les LLMs font avec le vocabulaire.

On peut aussi prendre en compte plusieurs patents.
Tester plusieurs manière de génération de réponses (exemple: "prend plus en compte
le patent le top 1 patent")

### Attention

Ne pas oublier de générer des questions réponses rien à voir avec avec les patents pour vérifier.

### Sources

model embedding retrieval:
- https://arxiv.org/abs/2605.24297
- https://arxiv.org/html/2510.22264v1
- https://arxiv.org/abs/2506.05176v3

### modèles pour la génération

Qwen 3.5-9B (Alibaba)
Ministral 3 8B (Mistral AI)
IBM Granite 4.2 8B (IBM)
Olmo 3 7B Instruct (Ai2)

# TODO:

- [ ] Générer réponses donc créer la pipeline
- [ ] RAG de base (top-k)
- [ ] RAG avec reranking
- [ ] RAG avec fusion d'embeddings
- [ ] Tester avec différentes tailles de modèles.

- [x] Combiner les datasets q_random q_related qa_clean queries_clean pour QWEN 32B
- [x] Benchmark les modèles d'embeddings listés


### Idée eval de la pipeline

Filtrer les patents pris en compte dans le contexte avec un treshlod,<br>
en utilisant la similarité cosinus.

Comparer notre solution RAG avec un template de réponse.<br>
VS Gemini + search avec le meme template de réponse.<br>
ChatGPT<br>
Claudio<br>


# refs

nemotron reranking: https://arxiv.org/html/2612.02850v1#S5
