# Smart Patent: a RAG system for watchmaking patents

Course project for **MSGAI (Generative AI)**. We build a Retrieval-Augmented Generation (RAG) assistant that answers prior-art questions about **European watchmaking patents**. A user describes an invention idea or asks a technical question. The system should either cite the relevant patents or say that no relevant patent exists.

The project has three stages:

1. **Synthetic evaluation data.** No labelled dataset existed for our patent corpus, so we generated query sets with several LLMs: Gemini, Qwen3-14B/32B, Qwen4-35B and GPT.
2. **Retriever benchmark.** We compared 7 embedding models and several retrieval pipelines (reranking with ColBERT or a cross-encoder, and rank fusion). We looked at both accuracy and latency.
3. **Generation benchmark.** We compared Qwen3-1.7B, Qwen3-8B and Qwen3-14B-AWQ, each served with vLLM, under three prompting strategies. We scored the answers with regex patent accuracy and with RAGAS metrics (GPT-4o-mini as judge).

The final report is in [reports/3_final/smart_patent_report.pdf](reports/3_final/smart_patent_report.pdf).

---

## Pipeline overview

```
patent.json (3,062 EP watchmaking patents)
        │
        ├──► LLM-generated eval queries ──► eval_queries_clean.csv (6,458 queries, 4 eval sets)
        │         (proposal / features / factoid / negative_related / negative_unrelated)
        │
        ├──► Embedding benchmark (7 models)  ──► Retrieval pipeline benchmark (rerank / fusion)
        │                                              │
        │                         selected retriever: nvidia/llama-nemotron-embed-1b-v2 + FAISS
        ▼                                              ▼
   RAG pipeline: top-5 retrieval ─► prompt (basic / advanced "don't know" / similarity threshold)
                                 ─► Qwen3-1.7B / 8B / 14B-AWQ via vLLM ─► answers CSV
                                                       │
                                                       ▼
                                   RAGAS evaluation (patent accuracy, faithfulness,
                                   answer relevancy, negative rejection)
```

## Key results

**Retriever**

| Model | hit@1 | hit@10 |
|---|---|---|
| nvidia/llama-nemotron-embed-1b-v2 | 0.90–0.93 | ≥ 0.99 |
| Qwen/Qwen3-Embedding-4B | 0.88–0.92 | ≥ 0.99 |
| Qwen/Qwen3-Embedding-0.6B | 0.87–0.92 | ≥ 0.98 |
| microsoft/harrier-oss-v1-0.6b | 0.86–0.90 | ≥ 0.98 |
| BAAI/bge-m3 | 0.81–0.86 | ≥ 0.97 |
| BAAI/bge-small-en-v1.5 | 0.71–0.79 | ≥ 0.93 |
| datalyes/patembed-base | 0.45–0.68 | 0.73–0.89 |

We picked **Nemotron-Embed-1B-v2** for the final RAG system because it gives the best balance of accuracy and latency.

**Generation**

| Prompt | Model | Patent acc. | Faithfulness | Answer relevancy | Negative rejection |
|---|---|---|---|---|---|
| Basic | Qwen3-1.7B | 0.92 | 0.74 | 0.66 | 0.84 |
| Basic | Qwen3-8B | 0.98 | 0.76 | 0.70 | 0.94 |
| Basic | Qwen3-14B-AWQ | 0.98 | 0.75 | 0.64 | 0.98 |
| Advanced ("don't know") | Qwen3-1.7B | 0.99 | 0.75 | 0.48 | 0.99 |
| Advanced ("don't know") | Qwen3-8B | 1.00 | 0.78 | 0.65 | 0.85 |
| Advanced ("don't know") | Qwen3-14B-AWQ | 0.99 | 0.79 | 0.63 | 0.91 |
| Threshold | Qwen3-1.7B | 0.89 | 0.85 | 0.68 | 0.86 |
| Threshold | Qwen3-8B | 0.99 | 0.84 | 0.70 | 0.94 |
| Threshold | Qwen3-14B-AWQ | 0.98 | 0.87 | 0.65 | 0.96 |

The full breakdowns (clean rejection, overreach, false match, and accuracy per query type) are in the same folders.

---

## Repository structure

```
.
├── README.md                  ← this file
├── articles/                  Reference papers (patent retrieval, PatentGPT, Self-Knowledge RAG, EPO OPS docs, …)
├── datasets/
│   ├── patent.json            The patent corpus: id, title, description, categories, publication_date
│   ├── description.md         Notes on the data (patent kind codes A1/A2/A3, duplicate patents, ID matching rules)
│   ├── dump/                  Raw LLM outputs used to build the eval sets, one folder per generation method
│   ├── retriever_eval/
│   │   ├── dump/              One eval set per generation method (CSV + JSONL)
│   │   └── eval_queries_clean.csv   ← the merged, cleaned evaluation set used everywhere downstream
│   ├── answers/               Generated RAG answers for the 3 Qwen3 models, one CSV per prompting strategy
│   └── OUTPUT/
│       ├── embedding_benchmark_results/   Per-query and aggregated embedding benchmark results
│       └── ragas/{basic,advanced,threshold}/   RAGAS scores, summaries and per-model checkpoints
├── src/
│   ├── rag_pipeline.ipynb     Main RAG pipeline: retrieval + prompting + vLLM generation → datasets/answers/
│   ├── ragas_evaluation.ipynb Evaluation of the generated answers → datasets/OUTPUT/ragas/
│   ├── rag/
│   │   ├── eval_sets/         Synthetic evaluation set generation and cleaning
│   │   │   └── Archive/       Earlier experiments (7B Q/A generation, first critique, first RAG test)
│   │   └── retrieve_benchmark/
│   │       ├── 1_embedding_model_benchmark.ipynb
│   │       ├── 2_retrieval_pipeline_benchmark.ipynb
│   │       └── archive/       Older versions of the benchmarks
│   ├── pyproject.toml, uv.lock, requirements.txt, .python-version   Local Python environment
│   └── README.md              uv setup instructions
├── reports/
│   ├── 1_proposal/            Project proposal (LaTeX + PDF)
│   ├── 2_intermediate/        Intermediate presentation (Beamer + PDF)
│   ├── 3_final/               Final report (ICML 2025 template, LaTeX + PDF + bib)
│   ├── 3b_presentation/       Final presentation slides
│   └── project.md             Course project instructions and grading rubric
└── final_report/              ICML 2025 LaTeX style files (template)
```

### Evaluation sets

Every eval set has five query types:

| Type | Meaning | Expected patent |
|---|---|---|
| `factoid` | Factual question answerable from one patent | patent ID |
| `proposal` | Description of an invention idea, as a user would write it | patent ID |
| `features` | Short list of technical features | patent ID |
| `negative_related` | Watchmaking-related query with no matching patent | `NONE` |
| `negative_unrelated` | Query outside the domain | `NONE` |

The four generation methods (the `eval_set` column of `eval_queries_clean.csv`):

| `eval_set` | How it was generated | Notebook |
|---|---|---|
| `Gemini_Neon` | Gemini Neon generated all five types from the corpus | (external, then `build_eval_set.ipynb`) |
| `Qwen32B_Gemini` | Qwen3-32B-AWQ wrote the positive queries; Gemini Hydrogen wrote the negatives | `qwen-32B-generate-dataset.ipynb` |
| `Qwen3_14B` | Qwen3-14B-AWQ wrote the positives; Qwen3-32B-AWQ critiqued them (groundedness, relevance, standalone) and only the best were kept; GPT wrote the negatives | `qwen-32B-generate-dataset.ipynb` (set `MODEL_ID` to 14B), `critique-qwen32b-kaggle.ipynb` |
| `Qwen4_35B` | Qwen4-35B-A3B (Q4_K_M GGUF, llama.cpp): 300 patents × 3 positive types, plus 150 + 150 negatives | `qwen4b-35b-evalset-llamacpp-kaggle.ipynb` |

Patent IDs in the eval set have **no kind-code suffix** (`EP-4073595`, not `EP-4073595-A1`). Some patents share the exact same description, so a query can have several correct IDs, joined with `|`. See [datasets/description.md](datasets/description.md).

---

## How to reproduce

### 0. Compute environment

Most notebooks were written to run on **Kaggle (2× T4 GPUs)** or **Google Colab**:

- Generation notebooks (eval sets and `rag_pipeline.ipynb`) use **vLLM** or llama.cpp, on Kaggle's 2× T4.
- `ragas_evaluation.ipynb` runs locally. It only needs CPU and an OpenAI API key.

### 1. Local environment (for the evaluation notebooks)

The local environment is managed with [uv](https://docs.astral.sh/uv/) and needs Python ≥ 3.14 (see `src/.python-version`).

```bash
brew install uv
```

```bash
cd src && uv sync
```

### 2. Build the evaluation set

1. Generate queries with one of the notebooks in `src/rag/eval_sets/`, as listed in the table above.
2. Run `build_eval_set.ipynb` once per generation method. Set `DATASET_MODEL_ID` and `INPUT_MODE` at the top. It strips kind codes, removes duplicates, and writes `datasets/retriever_eval/dump/eval_queries_<name>.csv`.
3. Run `create_clean_eval_set.ipynb` to merge the four sets into `datasets/retriever_eval/eval_queries_clean.csv`.

### 3. Benchmark the retriever

1. `src/rag/retrieve_benchmark/1_embedding_model_benchmark.ipynb` encodes the corpus and every query with each of the 7 embedding models and computes hit@1/5/10, MRR@10 and nDCG@10, overall, per eval set and per query type. 

### 4. Run the RAG pipeline (Kaggle, 2× T4)

Open `src/rag_pipeline.ipynb` on Kaggle with `patent.json` and `eval_queries_clean.csv` attached as inputs. The notebook:

1. Builds a FAISS index of the patents with `nvidia/llama-nemotron-embed-1b-v2`.
2. Samples 20 queries per (eval set × query type). That gives 400 queries.
3. Retrieves the top-5 patents, either plainly or with **similarity tiers**:  cosine > 0.6 is high, 0.6 >= cosine > 0.3 is medium, 0.3 > cosine is low.
4. Builds the prompts with one of three strategies:
   - `SYSTEM_PROMPT_BASIC`: answer from the documents and cite patent IDs.
   - `SYSTEM_PROMPT_ADVANCED`: fixed answer template, with an explicit "The patent data is not useful to answer this" option.
   - `SYSTEM_PROMPT_TRESH` with `prepare_promtps_similarity`: documents are split into primary and secondary by similarity tier.
5. Generates answers with vLLM for `Qwen/Qwen3-1.7B`, `Qwen/Qwen3-8B` and `Qwen/Qwen3-14B-AWQ` (greedy decoding, 256 new tokens, thinking off).

### 5. Evaluate the answers with RAGAS

1. Create a `.env` file with your OpenAI key. It can live next to the notebook or in `src/rag/.env`:
   ```text
   OPENAI_API_KEY=your_key_here
   ```
2. In `src/ragas_evaluation.ipynb`, set `FILE_PATH` to one of the three answer files. Only for the threshold file, keep the `parse_retrieved` line and the `threshold_contexts` filter.
3. Run all cells. The notebook computes:
   - **Patent accuracy** (regex): does the answer contain the expected patent ID?
   - **Faithfulness** and **Answer relevancy** (RAGAS, judge `gpt-4o-mini`) on positive queries.
   - **Negative rejection**: a custom RAGAS `DiscreteMetric` that labels each negative answer as `clean_rejection`, `overreach` or `false_match`.

Results and checkpoints go to `datasets/OUTPUT/ragas/<strategy>/`.

---

## Notes and caveats

- The same application can appear under several kind codes (A1/A2/A3), and some patents with different IDs have identical descriptions. The evaluation counts a retrieval as correct if it returns any ID from that group (see `datasets/description.md`).

- Notebooks in the `Archive/` and `archive/` folders are earlier iterations, kept for reference only. They are not needed to reproduce the results.
