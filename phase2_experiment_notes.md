# Phase 2 – RAG Retrieval Optimization & Evaluation

## Objective

Investigate how different retrieval configurations affect the relevance, completeness, and efficiency of context retrieved from a YouTube transcript.

The goal is to improve retrieval quality while controlling unnecessary context, token usage, and potential LLM costs.

**Test video:** AWS Architecture / AWS Services  
**Baseline chunk configuration:** `chunk_size=200`, `chunk_overlap=20`  
**Vector database:** FAISS  
**Distance metric:** Euclidean distance (squared L2)  
**Embedding model:** Existing project embedding model

---

## Task 1: Understanding FAISS Similarity Scores

### Objective
Understand how FAISS similarity scores work and how they influence retrieval.

### Experiments and observations

- Used `similarity_search_with_score()` to retrieve the nearest chunks.
- Investigated the scores returned by FAISS.
- Confirmed that the index uses Euclidean distance (squared L2).
- Lower scores indicate closer vector matches.
- Scores are distances, not probabilities or percentages.
- Top-K retrieval always returns K nearest chunks, even when all matches are weak.

### Findings

- A lower distance generally indicates stronger semantic similarity.
- A high distance can indicate a weak match, but doesn't independently establish that the content cannot answer the question.
- Scores from different chunking/index configurations should not be treated as directly comparable relevance percentages.

**Status: Completed**

---

## Task 2: Chunk Size and Overlap Experiments

### Experiment 2.1 – Chunk Size

**Objective:** Investigate how chunk size affects retrieval quality and context completeness.

### Configurations

```python
chunks_small = chunk_transcript(
    processed_transcript,
    chunk_size=100,
    chunk_overlap=10
)

chunks_medium = chunk_transcript(
    processed_transcript,
    chunk_size=200,
    chunk_overlap=20
)

chunks_large = chunk_transcript(
    processed_transcript,
    chunk_size=500,
    chunk_overlap=50
)
```

### Results

| Configuration | Chunk Size | Overlap | Number of Chunks | Average Characters |
|---|---:|---:|---:|---:|
| Small | 100 | 10 | 446 | 75.18 |
| Medium | 200 | 20 | 180 | 187.77 |
| Large | 500 | 50 | 77 | 478.04 |

### Questions tested

1. How many AWS services handle most of what companies use?
2. Why should you understand the problems AWS services solve instead of memorizing services?
3. What should you justify when choosing an AWS service for an architecture?

### Findings

- Small chunks produced more granular retrieval but sometimes returned incomplete explanations.
- Medium chunks provided a reasonable balance between detail and context.
- Large chunks sometimes preserved complete explanations but included more surrounding information.
- No configuration consistently performed best across every question.

**Conclusion:** Retained `chunk_size=200`, `chunk_overlap=20` as the provisional baseline.

**Status: Completed**

### Experiment 2.2 – Chunk Overlap

**Objective:** Understand whether increasing overlap improves contextual continuity and retrieval.

### Configurations

| Configuration | Chunk Size | Overlap | Number of Chunks |
|---|---:|---:|---:|
| Overlap 0 | 200 | 0 | 180 |
| Overlap 10 | 200 | 10 | 180 |
| Overlap 20 | 200 | 20 | 180 |
| Overlap 40 | 200 | 40 | 224 |

### Findings

- Overlap 0, 10, and 20 produced identical first two chunks in the tested transcript.
- Increasing overlap to 40 increased the number of chunks by 44 (approximately 24.4%).
- Larger overlap sometimes preserved additional preceding context.
- Some questions retrieved similar passages regardless of overlap configuration.
- More overlap increased potential duplication without guaranteeing better retrieval.

**Conclusion:** Retained overlap 20 as the provisional baseline. Increasing overlap did not demonstrate consistent enough benefits to justify the additional chunks.

**Status: Completed**

---

## Task 3: Similarity Score Threshold Experiments

### Objective

Investigate whether similarity thresholds can prevent weak or irrelevant retrieval results from being passed to the LLM.

### Method

- Used `index_overlap_20`.
- Retrieved Top-5 matches for each question.
- Recorded the Top-1 FAISS distance.
- Tested candidate thresholds of 0.65, 0.70, 0.75, 0.80, and 0.85.
- Used 10 manually labelled questions.

A result was considered accepted when:

```python
score <= threshold
```

### Test Dataset

| # | Question | Top-1 Score | Actual Classification |
|---:|---|---:|---|
| 1 | How many AWS services handle most company needs? | 0.4553 | Answerable |
| 2 | Why can memorizing AWS services make learning confusing? | 0.6312 | Answerable |
| 3 | What should you justify when choosing an AWS service? | 0.2391 | Answerable |
| 4 | What is the pricing of AWS Lambda? | 0.8144 | Related but unanswered |
| 5 | Who won the FIFA World Cup in 2022? | 1.6501 | Out of scope |
| 6 | What is the difference between EC2 and Lambda? | 0.6364 | Answerable |
| 7 | How does SQS communicate with Lambda? | 0.8307 | Answerable |
| 8 | How does the architecture protect against security breaches? | 0.9778 | Answerable |
| 9 | What is the monthly cost of running AWS infrastructure? | 0.7860 | Related but unanswered |
| 10 | Explain how Kubernetes manages containers. | 1.2248 | Out of scope |

Total:
- Answerable: 6
- Unanswerable: 4

### Confusion Matrix Results

| Threshold | TP | FN | FP | TN |
|---|---:|---:|---:|---:|
| 0.65 | 4 | 2 | 0 | 4 |
| 0.70 | 4 | 2 | 0 | 4 |
| 0.75 | 4 | 2 | 0 | 4 |
| 0.80 | 4 | 2 | 1 | 3 |
| 0.85 | 5 | 1 | 2 | 2 |

### Evaluation Metrics

| Threshold | Precision | Recall | Specificity | Accuracy |
|---|---:|---:|---:|---:|
| 0.65 | 100% | 66.7% | 100% | 80% |
| 0.70 | 100% | 66.7% | 100% | 80% |
| 0.75 | 100% | 66.7% | 100% | 80% |
| 0.80 | 80% | 66.7% | 75% | 70% |
| 0.85 | 71.4% | 83.3% | 50% | 70% |

### Important Observations

- Thresholds 0.65, 0.70, and 0.75 produced identical results because no test scores fell between these values.
- At 0.65, two answerable questions were incorrectly rejected:
  - SQS and Lambda communication.
  - Security breach protection.
- At 0.80, the monthly AWS infrastructure cost question was incorrectly accepted.
- At 0.85, both Lambda pricing and monthly infrastructure cost were incorrectly accepted.

### Additional Investigation – Top-3 Score Patterns

Compared the difference between the Top-1 and Top-3 distances.

Findings:

- A small distance gap did not necessarily indicate an unanswerable question.
- Related but unanswered questions could still have closely grouped matches.
- Some answerable questions had relatively high distances.
- The distance gap was not a reliable standalone answerability signal.

### Conclusion

A single fixed similarity threshold cannot reliably distinguish between:

1. Answerable questions.
2. Related questions whose answers are missing from the video.
3. Completely unrelated questions.

Semantic similarity is not the same as evidence coverage.

**Decision:** Do not implement a hard similarity threshold in the main application yet. The 0.65 threshold remains an experimental reference, not a production setting.

**Status: Investigation completed; implementation intentionally deferred.**

---

## Task 4: Retrieval Strategy Experiments

### Objective

Compare retrieval strategies to understand how many chunks should be retrieved and how surrounding context affects answer completeness.

### Strategies Tested

**1. Top-1** - Retrieves the single closest matching chunk.

- Minimal context.
- Efficient.
- May miss supporting information.

**2. Top-3** - Retrieves the three closest semantic matches.

- Provides more context.
- Chunks can originate from different transcript positions.
- May retrieve disconnected passages.

**3. Top-1 + Neighbors** - Retrieves the closest chunk along with its previous and next chunks.

- Preserves local transcript continuity.
- Can improve completeness.
- If the initial match is wrong, neighboring chunks may also be unhelpful.

**4. Top-3 + Neighbors** - Retrieves the three closest matches and expands each with its previous and next chunks.

- Deduplicates chunk indices.
- Sorts selected chunks chronologically.
- Can preserve more complete explanations.
- May introduce irrelevant content and increase context size.

### Implementation Tested

```python
def retrieve_top3_with_neighbors(query, index, chunks):
    results = index.similarity_search_with_score(query, k=3)

    selected_indices = set()

    for doc, score in results:
        chunk_index = find_chunk_index(doc, chunks)

        if chunk_index is None:
            continue

        for i in range(
            max(0, chunk_index - 1),
            min(len(chunks), chunk_index + 2)
        ):
            selected_indices.add(i)

    ordered_indices = sorted(selected_indices)

    retrieved_chunks = [
        chunks[i] for i in ordered_indices
    ]

    return results, retrieved_chunks
```

### Findings
- Top-1 provided the most focused context but could miss supporting information.
- Top-3 provided multiple relevant pieces of information, even when they came from different parts of the video.
- Top-1 + Neighbors added surrounding transcript context but depended heavily on whether the initial match was correct.
- Top-3 + Neighbors provided broader context but sometimes introduced irrelevant information.
- Top-3 provides semantically relevant passages but may miss surrounding explanations.
- Neighbor expansion can improve continuity and preserve explanations split across chunk boundaries.
- Top-3 + Neighbors can increase the amount of irrelevant context.
- More retrieved chunks do not automatically improve answer quality.

**Conclusion:** Top-3 + Neighbors is useful for context expansion, but its additional context must be evaluated against relevance and efficiency.

**Status: Completed**

---
## Task 5 – Implement Reranking
We considered adding reranking to reorder retrieved chunks using a second relevance-scoring stage.

However, we decided not to implement it because:
- It would add another layer of complexity.
- We had not established that the existing retrieval strategies were insufficient.
- We wanted to prioritize measurable improvements over adding technologies unnecessarily.

**Conclusion:** Reranking is not required for the current project scope.

**Status: Intentionally skipped.**

---

## Task 6: Context Selection and Noise Reduction

### Experiment 6.1 – Top-3 vs Top-3 + Neighbors

**Objective:** Determine whether neighboring chunks improve context completeness enough to justify their additional context size and potential token cost.

### Method

Tested the same three questions using:

- Top-3 semantic retrieval.
- Top-3 + Neighbors retrieval.

Measured:
- Number of retrieved chunks.
- Total characters.
- Average characters per chunk.
- Exact duplicate chunks.
- Retrieved timestamps.
- Manual relevance classification.

### Quantitative Results

| Question | Strategy | Chunks | Total Characters | Average Characters | Exact Duplicates |
|---|---|---:|---:|---:|---:|
| Q1 | Top-3 | 3 | 543 | 181.00 | 0 |
| Q1 | Top-3 + Neighbors | 6 | 1,103 | 183.83 | 0 |
| Q2 | Top-3 | 3 | 547 | 182.33 | 0 |
| Q2 | Top-3 + Neighbors | 7 | 1,307 | 186.71 | 0 |
| Q3 | Top-3 | 3 | 551 | 183.67 | 0 |
| Q3 | Top-3 + Neighbors | 6 | 1,125 | 187.50 | 0 |

### Manual Relevance Classification

| Question | Strategy | Relevant | Partially Relevant | Irrelevant |
|---|---|---:|---:|---:|
| Q1 | Top-3 | 1 | 2 | 0 |
| Q1 | Top-3 + Neighbors | 1 | 3 | 2 |
| Q2 | Top-3 | 3 | 1 | 0 |
| Q2 | Top-3 + Neighbors | 3 | 2 | 2 |
| Q3 | Top-3 | 1 | 2 | 0 |
| Q3 | Top-3 + Neighbors | 1 | 3 | 2 |

### Findings

- Top-3 retrieved exactly three chunks per question.
- Top-3 + Neighbors retrieved six or seven chunks.
- Neighbor expansion approximately doubled the context size.
- No additional directly relevant chunks were introduced in these three tests.
- Neighbor expansion introduced two irrelevant chunks per question.
- It also introduced some partially relevant supporting context.
- Exact duplicate count was zero, but overlapping transcript content still existed between chunks.

### Conclusion

For these three questions, Top-3 was more context-efficient.

Neighbor expansion increased context size without improving the count of directly relevant chunks. Although it added supporting information, it also introduced irrelevant content.

**Provisional decision:** Retain Top-3 as the baseline retrieval strategy. Do not make Top-3 + Neighbors the default based on this limited experiment.

**Status: Experiment completed; partial-overlap investigation pending.**

---
### Experiment 6.2 – Partial Overlap Detection
**Objective:** Investigate whether adjacent transcript chunks contain duplicated text due to chunk overlap.
Initially, we checked character-level overlap between the end of one chunk and the beginning of the next.

Results included:
- 1-character overlaps: s, s, e, r
- 2-character overlaps: he, he
However, manual inspection showed these were incidental character matches, not meaningful duplicated content.

We then improved the detector to look for at least two consecutive identical words at chunk boundaries.

**Result:** No adjacent chunks shared two or more consecutive boundary words.

**Conclusion:** No meaningful exact partial boundary overlap was detected. There was no reason to continue optimizing overlap removal based on these results. This does not rule out semantic redundancy elsewhere in the transcript.

---

### Experiment 6.3 - Retrieval Ordering

**Objective:** Compare FAISS similarity ordering with chronological ordering using the same Top-3 retrieved chunks.

**Strategies:**
- **Similarity Order:** Chunks arranged from lowest to highest FAISS L2 distance.
- **Chronological Order:** Chunks arranged by their starting timestamps.

**Results:**

| Question | Similarity Order | Chronological Order | Changed? |
|---|---|---|:---:|
| Q1 | 9.76 → 0.16 → 1744.16 | 0.16 → 9.76 → 1744.16 | Yes |
| Q2 | 0.16 → 1744.16 → 1761.44 | Same | No |
| Q3 | 1761.44 → 9.76 → 0.16 | 30.16 → 9.76 → 1761.44 | Yes |

*Numbers represent chunk starting timestamps in seconds.*

**Observations:**
- Both strategies retrieved exactly the same chunks.
- Similarity ordering prioritized the closest semantic match.
- Chronological ordering restored the original transcript sequence.
- For Q1, chronological ordering provided a more natural explanation by introducing the problem before the answer.
- For Q3, chronological ordering moved the most relevant chunk from first to last.
- Q2 already had matching orders, so there was no difference.

**Conclusion:** Retain similarity-score ordering as the default. Chronological ordering improves transcript sequence but does not necessarily improve answer relevance. No answer-quality improvement was measured.

---

## Overall Phase 2 Findings

| Area 	| Main finding 	| Decision 	|
|:-:|:-:|:-:|
| FAISS scores 	| Lower L2 distance means closer vector similarity, not guaranteed answer correctness. 	| Use scores for ranking. 	|
| Chunk size 	| Medium chunks offered a reasonable balance. 	| Retain 200/20 provisionally. 	|
| Chunk overlap 	| Higher overlap increased chunk count without consistent retrieval improvement. 	| Retain 20 overlap provisionally. 	|
| Similarity threshold 	| Semantic similarity does not guarantee answer coverage. 	| No hard threshold. 	|
| Retrieval strategies 	| Top-3 provided a useful balance of relevance and context. 	| Retain Top-3. 	|
| Reranking 	| Additional complexity not yet justified. 	| Skip. 	|
| Neighbor expansion 	| Increased context and noise without adding directly relevant chunks in our tests. 	| Not default. 	|
| Partial overlap 	| No meaningful exact boundary overlap found. 	| No additional overlap optimization. 	|
| Retrieval ordering 	| Similarity order prioritizes relevance; chronological order prioritizes transcript flow. 	| Retain similarity order. 	|

**Final Decisions:** 
The current provisional retrieval configuration is: 

```python
chunk_size = 200
chunk_overlap = 20
retrieval_strategy = "Top-3"
ordering = "similarity"
```

**Current Baseline:**

| Component | Current Configuration |
|:---:|:---:|
| Chunk size | 200 |
| Chunk overlap | 20 |
| Retrieval strategy | Top-3 |
| Similarity metric | Squared L2 distance |
| Similarity threshold | None implemented |
| Neighbor expansion | Experimental only |
| Reranking | Not implemented |

No hard similarity threshold, reranking, or automatic neighbor expansion has been added to the main application.

**Limitations:**
- Most experiments were conducted using one AWS video.
- Several comparisons used only three questions.
- Manual relevance classification involved subjective judgment.
- We have not yet established statistically reliable improvements.
- Retrieval context was inspected, but answer quality was not systematically evaluated across all configurations.
<!-- 
## Overall Phase 2 Progress

| Task | Description | Status |
|---:|---|---|
| 1 | Understand FAISS similarity scores | Completed |
| 2 | Experiment with chunk sizes and overlap | Completed |
| 3 | Evaluate similarity score thresholds | Investigation completed; no implementation |
| 4 | Explore retrieval strategies | Completed |
| 5 | Implement reranking | Skipped intentionally |
| 6 | Improve context selection and reduce irrelevant chunks | In progress |
| 7 | Build a small retrieval test dataset | Not started |

### Current Baseline

| Component | Current Configuration |
|---|---|
| Chunk size | 200 |
| Chunk overlap | 20 |
| Retrieval strategy | Top-3 |
| Similarity metric | Squared L2 distance |
| Similarity threshold | None implemented |
| Neighbor expansion | Experimental only |
| Reranking | Not implemented |

### Key Learnings So Far

1. Chunk size affects the balance between context completeness and retrieval granularity.
2. More overlap does not guarantee better retrieval.
3. FAISS similarity scores cannot independently establish answerability.
4. A fixed similarity threshold can reject valid questions and accept unanswered ones.
5. Neighbor expansion can improve contextual continuity but also increase irrelevant context.
6. More context is not necessarily better; retrieval quality and context efficiency both matter.
7. Retrieval experiments should be evaluated using actual question-answer evidence, not only similarity scores or chunk counts.

---

## Next Steps

### Task 6 – Remaining Investigation

- Measure partial text overlap between retrieved chunks.
- Determine how much repeated information is included in the final context.
- Investigate whether chronological ordering improves context organization.
- Compare context efficiency without sacrificing useful evidence.

### Task 7 – Retrieval Evaluation Dataset

Build a small, manually labelled dataset containing:

- Answerable questions.
- Related but unanswered questions.
- Out-of-scope questions.
- Relevant transcript passages for each answerable question.

Use this dataset to evaluate retrieval configurations more systematically.

### Important Note

All Phase 2 experiments so far have been conducted separately from the main application. No production retrieval behavior has been changed.

The experiments described here do not require Gemini API calls. Future answer-quality or LLM-based evaluation may require API calls and should be planned separately. -->
