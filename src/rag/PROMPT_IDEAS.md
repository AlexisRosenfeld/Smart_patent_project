For your goal, I'd change what you generate. This is my recommendation, not something I can source: it's a method choice for your project.

## Why factoid Q&A doesn't match your goal

Your real use case is: **"Here is my invention proposal. Is there an existing patent that matches it?"** That's prior-art search. The input is a description of an invention, and the expected output is **one or more patent IDs**.

A factoid question like "What sensing method does the touch-controlled timer switch use?" tests something else: whether the model can **read a patent it has already found** and pull out a detail. That's useful later, to explain why a patent matches, but it doesn't test the hard part, which is **finding** the right patent from a proposal.

So for evaluation, the "answer" in each pair should be **the patent `id`**, not a sentence. You then measure whether your system returns that ID in its top results (Recall@5, Recall@10, MRR).

## The query types I'd generate

| Type | What it simulates | Example (for a touch timer switch) |
|---|---|---|
| **1. Proposal** (main one) | Someone describing their own invention, in their own words | "I'm developing a wall switch that turns a light off after a set time, controlled by touching a panel instead of pressing a button." |
| **2. Problem → solution** | Searching by the problem being solved | "How can a light switch automatically turn off after a delay without mechanical parts?" |
| **3. Key features** | The combination of technical features, close to how claims are written | "Switch combining capacitive touch sensing, a programmable countdown timer and a relay output." |
| **4. Factoid** (your current prompt) | Checking details once a patent has been found | "What sensing method does the programmable touch timer switch use?" |

Types 1 to 3 test **finding** the patent. Type 4 tests **reading** it. If you have limited GPU time, prioritize type 1, then 3.

## Three pitfalls to avoid

1. **Queries that copy the patent's wording.** If the model reuses the patent's exact phrases, any keyword search will find it, and your results will look much better than real use. A real inventor doesn't know the patent's vocabulary. The prompt below explicitly asks for different terminology. You can also measure word overlap between each query and its patent, and set aside the ones that copy too much.
2. **No "no match" cases.** Your system also has to be able to say that nothing matches. One way to test this: **keep 10–20% of the patents out of the index**, and use their queries as cases where the correct answer is "no exact match". The system may still find similar patents, which is normal for prior art, but it shouldn't return them as an exact match.
3. **Near-misses.** In patents, novelty often depends on **one** different feature. A more advanced test is a query that describes a patent with one key feature changed. The system should find the patent as "close" but flag the difference. These are harder to label, so I'd add them only once the basics work.

## A prompt for types 1 to 3 in a single call

With one call per patent, the patent text is only processed once for all three queries. Since there are several fields, JSON is simpler to parse here:

```python
QUERY_SYSTEM_PROMPT = """You are generating evaluation queries for a prior-art patent search system.
Users of the system describe their own invention idea and want to know whether an existing patent already covers it.

Given a patent, write three search queries that a different inventor, who has NOT read this patent, could write about the same invention.

Rules for all queries:
- Use your own words. Do not copy distinctive phrases, names or invented terms from the patent; prefer common or more general technical vocabulary.
- Do not mention the patent, the document, or any patent ID.
- Each query must only contain information supported by the patent.

Query types:
1. "proposal": 2-4 sentences, written in the first person, describing the invention as the user's own idea (what it is, how it works, what it is for).
2. "problem": one question describing the technical problem and asking how to solve it, without revealing the full solution.
3. "features": one sentence listing the 3-5 essential technical features that, combined, characterize the invention.

Reply ONLY with JSON:
{"proposal": "...", "problem": "...", "features": "..."}"""
```

Each patent then produces 3 rows in your dataset, with `id`, `query_type` and `query`. The ground truth is the `id`. Your current `parse_qa` (the JSON version) works with a small change: check for these three keys instead of `question` and `answer`.

## How I'd organize the project

1. **Generate types 1 to 3** with the prompt above. Optionally keep your factoid prompt as a second dataset.
2. **Set 10–20% of the patents aside** before building your index (vector store or BM25), for the "no match" cases.
3. **Measure retrieval:** for each query, is the right `id` in the top 5 or top 10? Compare results by query type. "Proposal" queries are usually the hardest, and the closest to real use.
4. **Then evaluate the final answer:** does the LLM, given the retrieved patents, correctly say "match / partial match / no match", and explain the differences? This is where factoid-style questions become useful.
