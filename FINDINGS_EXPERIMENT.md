# Chunking Experiment - Findings
## 1. Chunk Size Experiment
### What we did:
* Tested three configurations: 100/10, 200/20, and 500/50 (chunk size / overlap).
* Created separate FAISS indexes.
* Compared retrieval results using the same three AWS-related questions.
### Results
| Configuration  | Number of chunks | Avg. Chunk Length |
|:-|:-:|:-:|
|Small (100/10) |446      |75.18     |
|Medium (200/20)|180      |187.77     |
|Large (500/50) |77      |478.04     |

### Retrieval Findings
|Query  | Small | Medium | Large |
|:-|:-:|:-:|:-:|
|Number of AWS Services|Partial|Complete|Complete|
|Why understand services instead of memorizing?|Partial|Partial|Complete|
|What to justify when choosing a service?|Partial|Complete|Complete|

### Conclusion
* Medium (200/20) provides a reasonable balance between retrieval granularity and context completeness. Large chunks performed better on some explanation-based questions but contain more information per chunk.

## 2. Chunk Overlap Experiment
### What we did:
* Kept chunk size constant at 200.
* Tested overlap values of 0, 10, 20, and 40.
* Created separate FAISS indexes and compared retrieval results using the same three questions.

### Results
|Overlap|Chunks|Increase vs Overlap 0|
|:-:|:-:|-:|
|0|180|0%|
|10|180|0%|
|20|180|0%|
|40|224|24.4%|

### Chunk Count Comparision
|Configuration|Chunk Size|Overlap|Number of Chunks|
|:-|:-:|:-:|:-:|
|Overlap 0|200|0|180|
|Overlap 10|200|10|180|
|Overlap 20|200|20|180|
|Overlap 40|200|40|224|

### Retrieval Findings
|Query|Overlap 0|Overlap 10|Overlap 20|Overlap 40|
|:-|:-:|:-:|:-:|:-:|
|Number of AWS Services|Correct|Correct|Correct|Correct + Context|
|Why understand services instead of memorizing?|Partial|Partial|Partial|Better Context|
|What to justify when choosing a service?|Correct|Correct|Correct|Correct + Context|

### Conclusion
* Overlap 40 preserved additional context across chunk boundaries and improved context completeness for one of the three questions. However, it increased the number of chunks by 24.4%. More testing is needed before selecting it as the final configuration.

## 3. Overall Comparision

|Experiment|Best Provisional Oberservation|Main Trade-Off|
|:-|:-:|:-:|
|Chunk Size|200/20 is a balanced baseline|Context vs. retrieval granularity|
|Chunk Overlap|40 showed better context preservation|Context vs. index size|

## 4. Current Configuration

|Parameter|Current Baseline|Alternative|
|:-|:-:|:-:|
|Chunk Size|200|500|
|Chunk Overlap|20|40|

### Decision
* Retain 200/20 as the provisional baseline. Keep 200/40 as a candidate for further testing.

## 5. Next Steps
1. Test additional questions targeting chunk boundaries.
2. Complete overlap comparison.
3. Implement similarity score thresholds.
4. Explore alternative retrieval strategies.
5. Implement reranking and improve context selection.

### Classification
* Phase 2 – Advanced RAG and Retrieval Optimization.

### Visual Comparision
<img src="./Chunk_Configuration_Comparison_Chart.png" alt="Chunks overlap comparison" width="600">
