# TODO

### Evaluation datasets

We created several independent evaluation datasets with different LLMs in order to avoid relying on a single synthetic benchmark.

- [x] Combine the old `q_random`, `q_related`, `qa_clean` and `queries_clean` datasets for Qwen 32B
- [x] Create multiple evaluation sets with:
  - `proposal`
  - `features`
  - `factoid`
  - `negative_related`
  - `negative_unrelated`
- [x] Normalize the evaluation datasets to use the same format

### Retrieval benchmark

We benchmarked several embedding models on the same patent corpus and compared both retrieval quality and inference time.

- [x] Benchmark multiple embedding models
- [x] Measure:
  - Hit@1
  - Hit@5
  - Hit@10
  - MRR@10
  - nDCG@10
  - inference time
- [x] Compare the results across several evaluation datasets
- [x] Select `Llama-Nemotron-Embed-1B-v2` as the main retriever because it provides the best accuracy / latency trade-off

### Retrieval improvements

We tested several strategies to improve the first-stage retrieval results.

- [x] Test ColBERT reranking
- [x] Test Nemotron 3.5 reranking
- [x] Test embedding fusion with Nemotron + Qwen3-Embedding-0.6B
- [x] Compare the accuracy and latency of the different retrieval pipelines
- [x] Analyze the effect of reranking on the original top-50 candidates
- [x] Investigate the poor ColBERT results on long queries
- [x] Test a longer ColBERT query length on a targeted sample

Main conclusion so far:

- `Llama-Nemotron-Embed-1B-v2` is the preferred retriever for the final RAG pipeline
- Nemotron 3.5 + reranking gives slightly better accuracy, but with much higher inference time
- ColBERT reranking does not provide a good enough accuracy / latency trade-off for our use case
- Dense embedding fusion did not improve over Nemotron alone

### RAG generation pipeline

The next step is to build the complete RAG system using the selected Nemotron retriever.

- [ ] Retrieve the top-k patents with Nemotron
- [ ] Build the context sent to the generation model
- [ ] Generate an answer based only on the retrieved patents
- [ ] Include the relevant patent IDs in the generated answer

### Generation model comparison

We want to compare a few generation models while keeping the retrieval pipeline fixed.

- [ ] Select 2-3 generation models with different sizes
- [ ] Compare answer quality
- [ ] Compare generation time
- [ ] Compare total end-to-end RAG inference time

### Prompt and context strategies

We will first use a simple baseline prompt, then test a confidence-aware version based on the retrieval similarity score.

- [ ] Basic RAG prompt using the top-k retrieved patents
- [ ] Similarity-aware prompt
  - strong match: answer mainly with the strongest patent
  - uncertain match: mention the most relevant top-k patents
  - low similarity: indicate that no sufficiently relevant patent was found
- [ ] Calibrate the similarity thresholds using the positive and negative Nemotron score distributions

### Generation evaluation

The generated answers will be evaluated with both deterministic metrics and RAGAS.

Deterministic evaluation:

- [ ] Correct patent identification accuracy
- [ ] Negative query rejection accuracy
- [ ] False positive rate
- [ ] Separate results for `negative_related` and `negative_unrelated`

RAGAS evaluation:

- [ ] Faithfulness
- [ ] Response Relevancy
- [ ] Context Utilization

### Final comparison

The final objective is to compare both quality and efficiency.

- [ ] Compare generation models
- [ ] Compare the basic and similarity-aware prompts
- [ ] Compare answer quality and end-to-end inference time
- [ ] Select the final RAG configuration
- [ ] Prepare the final report and presentation