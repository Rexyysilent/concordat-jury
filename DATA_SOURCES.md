# Data sources and reuse

Concordat Jury combines mathematical research notes, analysis programs, derived statistics, and several independent data releases. Each source retains its own terms. The same source information applies to the repository files and the archives embedded in the PDF.

| Source | Material used in this draft | Source and terms |
| --- | --- | --- |
| Kaihua Ding, *When LLMs Agree, Are They Right?* | De-identified answer counts and case results. Chapters III–V compute new tie-aware subset scores, resampling bounds, and held-out predictions from overlapping pools. | [Pinned release](https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy/tree/daa16cf0da38d6a4acb4cc30400959ba9bb41d01) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| clarachen07, MATH500 reproduction audit | Chapter III and the historical pilot use 500 paired correctness counts. Both public packages restore the table locally from the upstream audit and check the input and output SHA-256 hashes. | [Pinned audit](https://github.com/clarachen07/limit-of-rlvr-reproduction/blob/7d4ba4179288953b3b5c7f333a83a3557de5b3f3/audit/results.json). The revision has no explicit repository license. |
| Xumeng Wen and colleagues, AIME 2024–25 | Chapter V uses projected response labels and correctness flags. The release attributes the original rollouts to Wen and colleagues and includes their dataset card. | [Pinned dataset and MIT designation](https://huggingface.co/datasets/XumengWen/AIME24-25_CoT_Verification/tree/9840fc244f739cacebc8eb7be2153322d27b590f) |
| Youngseong Kim, *Mix Your Base and RLVR Weights* | Score files, grading code, and derived comparisons for the base and SimpleRL-Zoo endpoints. The package includes the upstream copyright and MIT notice. Its README identifies the benchmark gold keys separately by Git blob. | [Pinned Kim release](https://github.com/Kim-Ai-gpu/rlvr-interp-passk/tree/789ee694c220a8773d0e0dc210d50c3ed64d2997) · [Benchmark key sources](https://github.com/hkust-nlp/simpleRL-reason/tree/main/examples/simplelr_math_eval/data) |
| Qwen3 frontier, RLVR Selection Experimental Artifacts | Chapter V reports derived comparisons across a shared initialization and six endpoints. The public reproduction package includes the analysis, aggregate results, and a fetcher for the seven compact response tables and seven cell tables. | [Pinned frontier release](https://huggingface.co/datasets/tianyi0216/rlvr-selection-outputs/tree/7894ce4f17f0b2b885cdec405c0d08f82e4af791) · [Upstream mixed-source notice](https://huggingface.co/datasets/tianyi0216/rlvr-selection-outputs/blob/7894ce4f17f0b2b885cdec405c0d08f82e4af791/LICENSES/README.md) |

### Restoring inputs

For the MATH500 audit, run the local `fetch_counts.py` beside the required `counts.csv`. It reconstructs the table using the base and SimpleRL per-question correctness fields from the pinned audit. The source SHA-256 is `527c5a7dfdb0b411110239b875971ec9be0b434d48a2fba7070081adfb34627e`. The output SHA-256 is `59a955070030a9de8b402572c3599510da897de071e832990733a436efe543c1`.

For the Qwen3 frontier study, extract `qwen3_frontier_replication.zip` in package 04 and run `python fetch_records.py` from the extracted directory. It checks the upstream file digests and recreates the analysis inputs. The included `UPSTREAM_NOTICE.md` describes the terms of the source components.

The reversal experiments in Chapter I and the modular-arithmetic experiment in Chapter V use synthetic data. The manuscript identifies AI assistance and the origin of previous results in the chapter acknowledgments and references.
