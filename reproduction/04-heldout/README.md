# When do seven answers beat one?

The report source and budget figure are in paper/. Predictions, bootstrap summaries, normalized response labels or histograms, verification programs and supplementary results are included. Each paired model and its source is identified separately. The competition questions in the two AIME sources overlap.

## Reproduce the main AIME results

Use Python 3 with numpy, pandas, scipy and pyarrow. Run single-threaded BLAS (for example OPENBLAS_NUM_THREADS=1) for the many small fits. From the archive root:

    python paired/predict.py --self-test
    python paired/decompose.py --self-test
    python paired/predict.py paired/aime_rollouts.csv.gz --out check_wen
    python paired/checkpoint_table.py paired/aime_rollouts.csv.gz check_wen/checkpoint_summary.csv
    python paired/decompose.py paired/aime_rollouts.csv.gz --out check_wen/decomposition
    python paired/extension_bounds.py paired/aime_rollouts.csv.gz --out check_wen/decomposition
    python paired/budget_curve.py paired/aime_rollouts.csv.gz check_wen/budget.csv

The first two self-tests compare exact enumeration with independent fixtures. The evaluation tables in paired/predict_label, predict_label_literal and predict_integer can be reproduced by switching the input or label column. The original source was Wen et al., Hugging Face XumengWen/AIME24-25_CoT_Verification, revision 9840fc244f739cacebc8eb7be2153322d27b590f, marked MIT. The included normalized tables omit prompt and generation text. They are derived from the authors’ extracted answers and source correctness flags. See source_dataset_card.md, aime_rollout_audit.json and aime_problem_provenance.csv in paired/. The scripts fetch_aime_projection.py and normalize_aime_rollouts.py can regenerate those tables from the pinned upstream files. integer_sensitivity.py uses projected Parquet inputs for the alternative integer scorer.

## Same-prompt 7B checkpoint pair

    python general/project.py
    python general/direct.py
    python general/bounds.py --cell-local
    python general/bounds.py --counts-only
    python paired/predict.py general/kim_resolved_rollouts.csv.gz --out check_kim
    OPENBLAS_NUM_THREADS=1 python general/permutation.py --draws 499

See general/README.md for all primary and sensitivity estimands, provenance, key projections and hashes. The repository includes its MIT license. The independent test of the richer 16-call prediction cohort is in general/predict_resolved. The all-question bounds include the ambiguous gold assignments excluded from that prediction cohort.

## Answer-pool prediction and equal-budget allocation

    OPENBLAS_NUM_THREADS=1 python ding/heldout.py ding/answer_distributions_deid.parquet check_ding
    OPENBLAS_NUM_THREADS=1 python ding/full_histogram.py ding/answer_distributions_deid.parquet check_ding
    python ding/equal_budget.py check_ding/predictions.csv

See ding/README.md and ding/DATA_ATTRIBUTION.md for the Ding source and CC BY 4.0 license. Held-out gains are scored without replacement. Four random splits reuse the same answers and cases.

## Additional checks

The Qwen3 frontier analysis is in qwen3_frontier_replication.zip. Extract it, run `python fetch_records.py` to restore the inputs from the pinned release, then follow its README. The archive includes the upstream licensing notice. controlled/ contains a separate actual synthetic arithmetic training run, six training seeds and frozen evaluation inputs. The paper source builds with Pandoc, Node/Playwright, Chromium and math fonts. Run bash paper/build.sh (CHROMIUM_PATH can point to a local browser). Use python paper/plot_budget.py to regenerate the vector figure.

Bootstrap intervals for predictions condition on the fitted out-of-fold predictions. The bounds for missing credits are deterministic sensitivity ranges for the released records, distinct from sampling uncertainty. The data-derived analyses do not require model inference or paid access.
