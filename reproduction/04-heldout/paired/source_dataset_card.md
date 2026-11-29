---
configs:
- config_name: rollouts
  data_files:
  - split: base_aime2024
    path: data/rollouts/base_aime2024.parquet
  - split: base_aime2025
    path: data/rollouts/base_aime2025.parquet
  - split: rlvr_aime2024
    path: data/rollouts/rlvr_aime2024.parquet
  - split: rlvr_aime2025
    path: data/rollouts/rlvr_aime2025.parquet
- config_name: verification_ds_8b
  data_files:
  - split: base_aime2024
    path: data/verification/base_aime2024_verifier_ds_8b.parquet
  - split: base_aime2025
    path: data/verification/base_aime2025_verifier_ds_8b.parquet
  - split: rlvr_aime2024
    path: data/verification/rlvr_aime2024_verifier_ds_8b.parquet
  - split: rlvr_aime2025
    path: data/verification/rlvr_aime2025_verifier_ds_8b.parquet
- config_name: verification_gpt_oss_20b
  data_files:
  - split: base_aime2024
    path: data/verification/base_aime2024_verifier_gpt_oss_20b.parquet
  - split: base_aime2025
    path: data/verification/base_aime2025_verifier_gpt_oss_20b.parquet
  - split: rlvr_aime2024
    path: data/verification/rlvr_aime2024_verifier_gpt_oss_20b.parquet
  - split: rlvr_aime2025
    path: data/verification/rlvr_aime2025_verifier_gpt_oss_20b.parquet
- config_name: verification_gpt_oss_120b
  data_files:
  - split: base_aime2024
    path: data/verification/base_aime2024_verifier_gpt_oss_120b.parquet
  - split: base_aime2025
    path: data/verification/base_aime2025_verifier_gpt_oss_120b.parquet
  - split: rlvr_aime2024
    path: data/verification/rlvr_aime2024_verifier_gpt_oss_120b.parquet
  - split: rlvr_aime2025
    path: data/verification/rlvr_aime2025_verifier_gpt_oss_120b.parquet

license: mit
task_categories:
- text-generation
language:
- en
tags:
- arxiv:2506.14245
---

# Dataset for ICLR 2026 Paper: Reinforcement Learning with Verifiable Rewards Implicitly Incentivizes Correct Reasoning in Base LLMs

[![arXiv](https://img.shields.io/badge/arXiv-2506.14245-b31b1b.svg)](https://arxiv.org/abs/2506.14245)

## 📌 Dataset Summary

This dataset contains the **rollouts** (reasoning traces) and **verification** results used in our ICLR 2026 paper. The data allows for the analysis of how Reinforcement Learning with Verifiable Rewards (RLVR) incentivizes the correct reasoning of Large Language Models (LLMs) on challenging mathematics benchmarks.

The dataset covers comparisons between a base model and its RLVR-trained counterpart, evaluated across multiple benchmarks and verified by different verifier models.

## 🔬 Experimental Setup & Definitions

### 1. Models
We evaluate and compare the following two models:
* **Base Model (`base`)**: Refers to **Qwen2.5-32B**, a strong open-source base language model.
* **RLVR Model (`rlvr`)**: Refers to **DAPO-Qwen-32B**. This is the result of applying Zero-RL (Reinforcement Learning) on the base model using the DAPO algorithm.

### 2. Benchmarks
The models are evaluated on the following challenging math benchmarks:
* **AIME 2024**: American Invitational Mathematics Examination (2024).
* **AIME 2025**: American Invitational Mathematics Examination (2025).

### 3. Verifiers
For the `verification` subsets, we employed three different verifier models to evaluate the correctness of the reasoning steps (CoT). For each rollout response, we conducted **3 verifications**.
* **`ds_8b`**: Refers to **DeepSeek-0528-Qwen3-8B**.
* **`gpt_oss_20b`**: Refers to our internal GPT-OSS-20B verifier.
* **`gpt_oss_120b`**: Refers to our internal GPT-OSS-120B verifier.

---

## 📂 Data Structure & Fields

The dataset is organized into two main categories: **Rollouts** and **Verification**.

### A. Rollouts Subset (`config_name: rollouts`)
This configuration contains the raw generation data from the models.

**Key Fields Note:**
* **Answer Extraction (`extract_answer`)**: The parsed final answer. Note that if the model's `response` is mathematically correct but fails to follow the required output format, `extract_answer` might be null or incorrect.
* **Answer Verification**: We use multiple rule-based methods to verify the correctness of the final answer. These fields include:
    * `grade_answer`
    * `lighteval`
    * `math_verify`
    * `math_dapo`
    * `math_equal`

### B. Verification Subsets
There are three verification configurations, corresponding to the three verifier models mentioned above:
* `verification_ds_8b`
* `verification_gpt_oss_20b`
* `verification_gpt_oss_120b`

**Key Fields Note:**
* **`verify_cot_correct`**: This field indicates the verifier's judgment on the reasoning trace.
    * `1`: The reasoning is judged as correct.
    * `0`: The reasoning is judged as incorrect.
    * `-1`: **Invalid Sample**. This indicates that the verifier failed to produce a result due to a timeout or exceeding the `max_token_length`. These samples should be excluded from statistical analysis.

---

## 💻 Usage

### Loading the Data
You can load specific subsets (Rollouts or specific Verifiers) and splits (Model + Benchmark) using the `datasets` library.

```python
from datasets import load_dataset

# --- Scenario 1: Load Raw Rollouts ---
# Load rollouts for the Base Model on AIME 2025
ds_rollout = load_dataset("XumengWen/AIME24-25_CoT_Verification", "rollouts", split="rlvr_aime2025")

# --- Scenario 2: Load Verification Data ---
# Load verification results for the RLVR Model on AIME 2025 using the GPT-OSS-120B verifier
ds_verify = load_dataset("XumengWen/AIME24-25_CoT_Verification", "verification_gpt_oss_120b", split="rlvr_aime2025")
```

---

### 🔁 Reproducing Results
To reproduce the figures and tables presented in the paper, please refer to the Jupyter Notebook included in this repository:

1.  **Download or clone** the repository.
2.  Open the notebook file: `reproduce_results.ipynb`.
3.  **Run all cells** to generate the statistics and plots.

Below is the visualization of the Pass@k and CoT-Pass@k results:

![Verification Results](verify_results.png)