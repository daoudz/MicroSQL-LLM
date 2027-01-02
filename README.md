# MicroSQL-LLM (`MicroSQL-LM-4.0M-INT8-v2`)

**Ultra-compact 4.0M-parameter multi-dialect SQL language model trained from scratch** for **Oracle**, **Teradata**, **Microsoft SQL Server (MSSQL / T-SQL)**, **MySQL**, and **SQLite** — ready for **Ollama**, **LM Studio**, **pure-NumPy Python embedding** (zero PyTorch), and **OpenAI-compatible `/v1` API** serving.

[![Parameters](https://img.shields.io/badge/parameters-4.0M%20(4%2C005%2C136)-blue)](#model-summary--benchmarks)
[![NPZ](https://img.shields.io/badge/INT8%20.npz-3.61%20MB-success)](models/micro_sql_llm.npz)
[![GGUF](https://img.shields.io/badge/GGUF%20v3%20Q8__0-4.12%20MB-success)](models/micro_sql_llm.gguf)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-daoud88%2FMicroSQL--LLM-yellow)](https://huggingface.co/daoud88/MicroSQL-LLM)
[![Demo Space](https://img.shields.io/badge/Hugging%20Face-Demo%20Space-yellow)](https://huggingface.co/spaces/daoud88/microsql-lm-demo)
[![Ollama](https://img.shields.io/badge/Ollama-verified%200.23.0-informational)](#quick-start-ollama)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

> **Naming:** The repository is **`MicroSQL-LLM`** ([`daoudz/MicroSQL-LLM`](https://github.com/daoudz/MicroSQL-LLM) on GitHub, [`daoud88/MicroSQL-LLM`](https://huggingface.co/daoud88/MicroSQL-LLM) on Hugging Face Hub) and the checkpoint is **`MicroSQL-LM`** (`MicroSQL-LM-4.0M-INT8-v2`, kept unchanged to match the GGUF metadata and citation).

> [!TIP]
> **Parent Enterprise SQL IDE:** Looking for the full multi-tab SQL editor, autonomous verification agent, connection pool, Fernet vault, and 12-table sandbox DB? Visit **[github.com/daoudz/SQL-Studio](https://github.com/daoudz/SQL-Studio)**. This repository is the standalone model & runtime sub-project for focused model development and easy integration into any tool.

---

## Documentation & Live Demo

- **[Hugging Face Model Hub (`daoud88/MicroSQL-LLM`)](https://huggingface.co/daoud88/MicroSQL-LLM)** — Published model card, `Q8_0` GGUF v3 weights (`ollama run hf.co/daoud88/MicroSQL-LLM`), INT8 `.npz` weights, frozen held-out eval set, and `MicroSQLClient.from_hub("daoud88/MicroSQL-LLM")` download target.
- **[Interactive Demo Space (Hugging Face)](https://huggingface.co/spaces/daoud88/microsql-lm-demo)** — In-Browser Pyodide Pure-NumPy Static Space (zero install) running `MicroSQL-LM-4.0M-INT8-v2` across Oracle, Teradata, MSSQL, MySQL, and SQLite (source + local Gradio `app.py` in [`deploy/hf_space/`](deploy/hf_space/)).
- **[Usage Guide: Ollama, LM Studio, Python SDK & OpenAI `/v1` Server](docs/USAGE_AND_OLLAMA_LMSTUDIO_GUIDE.md)** — Complete step-by-step instructions, dialect Modelfiles, LM Studio presets, control-token reference, and Node.js / LangChain / LlamaIndex integration.
- **[Comprehensive Training Log & Benchmark Report](docs/TRAINING_LOG_REPORT.md)** — 3-stage progression (`0.87M -> 4.0M v1 -> 4.0M v2`), 7 Hugging Face dataset sources & SHA-256 zero-leakage audit, Cycle 1–4 / Epoch 1–14 logs, quantization parity, and qualitative SQL probes.
- **[Licensing & Enterprise Support](COMMERCIAL_LICENSE.md)** — Permissive Apache-2.0 license summary and optional enterprise support contact.

---

## Model Summary & Benchmarks

- **Trained from Scratch**: There is **no base model** and **no fine-tuned checkpoint** behind `MicroSQL-LM-4.0M-INT8-v2` — all `4,005,136` parameters, the custom `2,560`-token SQL trie tokenizer, and the 3 multi-task heads were initialized randomly and trained end-to-end.
- **Intended Use**: Offline SQL drafting, explanation, review, and dialect translation inside an IDE, CLI, or embedded tool; air-gapped and CPU-only environments; a drafting aid whose output is validated before it runs.
- **Out of Scope**: No execution guarantees, `256`-token context window, single- and few-table queries only, no DDL/DCL, English only, and not a substitute for a full-size model on complex enterprise schemas.
- **Training Hardware & Wall-Clock Time**: `AMD Ryzen 7 5800H CPU (CPU-only PyTorch, ~29 GB RAM)` — **`5,584.45s (~93.1 min)`** across **4 cycles / 14 cumulative epochs** (`115,000` cumulative training samples; `1,987.42s` Cycle 1 + `3,597.03s` Cycles 2–4).
- **Architecture**: 6-layer Llama-style decoder-only micro-transformer (`RMSNorm`, `RoPE`, Grouped-Query Attention `8Q/2KV`, `SwiGLU`, tied embeddings, `vocab=2,560`, `d_model=256`, `d_ff=512`, `max_seq_len=256`) + 3 multi-task heads (`dialect_head`, 10-rule `issue_head`, `validity_head`).
- **Training Data**: **7 public Hugging Face SQL repositories** (`276,346` raw -> `180,233` unique AST-validated rows: `train=148,767`, `val=13,224`, `heldout_test=18,242`; **0** SQL-hash & **0** schema-fingerprint leakage verified in [`data/hf_cache/dataset_manifest.json`](data/hf_cache/dataset_manifest.json)).

| Metric (Frozen Zero-Leakage Held-Out Eval) | `0.87M` Baseline | `4.0M` v1 | `4.0M` v2 (Final) |
| :--- | ---: | ---: | ---: |
| Parameters | 871,439 | 4,005,136 | **4,005,136** |
| Disk Size (INT8 `.npz`) | 0.81 MB | 3.61 MB | **3.61 MB** (`3,782,960 B`, 4.23x vs FP32) |
| GGUF v3 Export (`Q8_0`) | — | — | **4.12 MB** (`4,318,688 B`) |
| Completion Loss | 12.4671 | 0.6996 | **0.5274** (-24.6% vs v1) |
| Completion Perplexity | 259,657.898 | 2.013 | **1.694** (-0.319 vs v1) |
| Completion Token Accuracy | 6.03% | 84.24% | **87.37%** (+3.13 pp vs v1) |
| Parses & Matches Schema (not execution accuracy) | 0.00% | 90.00% | **91.33%** (+1.33 pp vs v1) |
| Basic Parses & Matches Schema (not execution accuracy) | 0.00% | 95.41% | **94.90%** (-0.51 pp vs v1) |
| FP32-vs-INT8 Cosine Similarity | N/A | 0.99982 | **0.99988** (Top-1 match: `true`) |
| Pure-NumPy CPU Latency (Analyze / Generate) | 4.39 / 27.68 ms | 7.91 / 166.07 ms | **8.06 / 162.60 ms** |

*Checkpoint release note: `MicroSQL-LM-4.0M-INT8` (`v1`) was an intermediate checkpoint that was never released; its metrics are kept in [`models/training_metrics.json`](models/training_metrics.json) and [`models/baseline_v1_4m_eval.json`](models/baseline_v1_4m_eval.json).*

*Definition: **Parses & Matches Schema (not execution accuracy)** checks only whether the output parses, passes the schema validator, and names a table that exists in the provided schema — not semantic correctness or execution equivalence. **Basic Parses & Matches Schema (not execution accuracy)** uses the same check restricted to `complexity == "basic"` (`basic SQL`).*

### Auxiliary Classification & Validation Heads (`1,500` Held-Out Samples)

The two `100.00%` scores below measure **5-way dialect classification** and **10-label anti-pattern detection** over the `1,500`-sample held-out classification/validation set (`500` raw-SQL dialect/anti-pattern samples + `1,000` validity samples) — keyword-separable classification tasks, not SQL generation quality (the `0.87M` baseline also hits `100.00%` on both despite `0.00%` generation pass rate):

| Model / Baseline | Raw-SQL Dialect Accuracy (5-way) | Raw-SQL Anti-Pattern Micro-F1 (10 labels) | SQL Validity Accuracy / Macro-F1 (binary) |
| :--- | ---: | ---: | ---: |
| *Majority-Class Baseline (Floor)* | *20.00%* | *0.00% F1* *(91.80% neg-class label acc)* | *50.00% / 33.33%* |
| `0.87M` Baseline | 100.00% | 100.00% | N/A |
| `4.0M` v1 | 100.00% | 100.00% | 98.70% / 98.70% |
| **`4.0M` v2 (Final)** | **100.00%** | **100.00%** | **99.50% / 99.50%** |

### Execution Accuracy (SQLite, Deduplicated vs. Training Manifest)

Evaluated in pure-neural mode (`MicroSQLInferenceEngine`, greedy `temperature=0.0`, `max_new_tokens=96`) via [`micro_llm/execution_eval.py`](micro_llm/execution_eval.py). Both benchmarks were deduplicated against [`data/hf_cache/dataset_manifest.json`](data/hf_cache/dataset_manifest.json) by normalized SQL hash and question hash (`0` rows dropped on both). **Spider 1.0 dev is intentionally excluded**: `dataset_manifest.json` lists `richardr1126/spider-context-validation` (`1,034` rows = Spider 1.0 dev reformatted), so Spider dev is training data here and would be contaminated.

| Dataset | Dropped vs. Manifest | N (after dedupe) | Valid-Execution Rate | Execution Match |
| :--- | ---: | ---: | ---: | ---: |
| `birdsql/bird_mini_dev` *(BIRD dev, disjoint from BIRD train)* | 0 | 500 | **9.80%** (`49/500`) | **0.00%** (`0/500`) |
| `KaggleDBQA` *(unseen source — zero-shot generalization)* | 0 | 185 | **13.51%** (`25/185`) | **0.00%** (`0/185`) |

> Both benchmarks sit deliberately outside this model's stated scope: long multi-table questions and schemas far beyond the 256-token window, which the Out of Scope section above rules out. They are published to keep this page honest about what a 4M-parameter model can and cannot do, not as a production accuracy claim. The in-scope numbers are the held-out generation results above.

*Scope note: This table covers pure-neural mode only; hybrid mode (neural plus AST grounding) is not measured by it.*

*Definitions: **Valid-execution rate** — generated SQL ran without error against the shipped SQLite file. **Execution match** — predicted and gold result sets are equal as multisets, compared order-sensitively only when the gold query has a top-level `ORDER BY`.*

```bash
# Optional on a fresh clone: hydrate data/hf_cache/ first for full manifest deduplication (install pyarrow for raw .parquet files)
python -m micro_llm.public_datasets --cache-dir data/hf_cache
python -m micro_llm.execution_eval --dataset birdsql/bird_mini_dev --model-dir models --limit 500
python -m micro_llm.execution_eval --dataset kaggledbqa --model-dir models
```

### Reproduce These Numbers (Torch-Free Pure-NumPy Eval)

Reproduce the exact frozen held-out benchmark numbers from [`data/hf_cache/frozen_eval.json`](data/hf_cache/frozen_eval.json) in a clean environment with **only `numpy` and `huggingface_hub`** (no PyTorch, no FastAPI):

```bash
python -m venv /tmp/v && source /tmp/v/bin/activate
pip install numpy huggingface_hub
python -m micro_llm.evaluate --bench data/hf_cache/frozen_eval.json --model-dir models
```
*(Pass `--limit N`, e.g. `--limit 20`, for a quick smoke check across both splits.)*

Expected output *(exact same JSON keys and deterministic metric values as [`models/training_metrics.json`](models/training_metrics.json) `heldout_benchmark`; CPU latencies vary by host)*:
```json
{
  "model_name": "MicroSQL-LM-4.0M-INT8-v2",
  "parameters": 4005136,
  "quantized_disk_bytes": 3782960,
  "generate_eval_count": 300,
  "classify_validate_eval_count": 1500,
  "generate_completion_loss": 0.5274,
  "generate_completion_perplexity": 1.694,
  "generate_completion_token_accuracy": 0.8737,
  "Parses & Matches Schema (not execution accuracy)": 0.9133,
  "Basic Parses & Matches Schema (not execution accuracy)": 0.949,
  "generate_ast_schema_pass_rate": 0.9133,
  "generate_basic_sql_pass_rate": 0.949,
  "raw_dialect_accuracy": 1.0,
  "raw_issue_f1": 1.0,
  "validity_head_present": true,
  "validity_accuracy": 0.995,
  "validity_f1": 0.995,
  "raw_validity_accuracy": 0.994,
  "conditioned_validate_accuracy": 0.996,
  "avg_analyze_latency_ms": 8.06,
  "avg_generate_latency_ms": 162.6
}
```

---

### Phase 2: Execution-Verified Data, Cycle 5, Constrained Decoding & Hard Mining (Prompts 8–13)

- **Verified data & licence manifest** ([`data/MANIFEST.md`](data/MANIFEST.md)): `20,000` original synthetic SQL rows (Apache-2.0) + `14,950` train-only real rows (`BIRD/Spider/CoSQL train`, CC BY-SA 4.0, `formula_1` excluded, raw JSONLs gitignored).
- **Constrained decoding** (`micro_llm/constrained_decoding.py`, default ON in hybrid): pure-NumPy schema/dialect/date/balance masking (`<+20%` overhead).
- **Hard-example mining loop** (`micro_llm/hard_mining.py`, `data_gen/hard_mine_job.py`): opt-in local logging, weekly verified conversion, `failure_class_counts` in eval output.
- **12.6M / 1024-ctx experiment** (`DO_NOT_SHIP`): `11.23 MB` INT8 (`<25 MB`), CPU-undertrained (`PPL 15.942`); **`4.0M / 256` kept as embedded tier**.

| Model / Mode | INT8 Size | `KaggleDBQA` (`N=185`, neural) | `BIRD mini-dev` (`N=500`, neural) | Fixture CI Gate (`hybrid`) |
| :--- | ---: | :--- | :--- | :--- |
| **`models` (`4.0M` v2)** | `3.61 MB` | valid `13.51%`, match **`0/185` (`0.00%`)** | valid `9.80%`, match `0/500` (`0.00%`) | `36/43` (`83.72%`) |
| `models/cycle5` (`4.0M` c5, unconstrained) | `3.61 MB` | valid `18.38%`, match **`6/185` (`3.24%`)** | valid `15.00%`, match `0/500` (`0.00%`) | `37/43` (`86.05%`) |
| **`models/cycle5` (`4.0M` c5 + constrained)** | `3.61 MB` | valid **`38.38%`**, match **`8/185` (`4.32%`)** | valid **`34.60%`**, match `0/500` (`0.00%`) | **`38/43` (`88.37%`)** |
| `12.6M / 1024` exp (`DO_NOT_SHIP`) | `11.23 MB` | valid `20.54%`, match `1/185` (`0.54%`) | valid `11.60%`, match `0/500` (`0.00%`) | `41/43` (`95.35%`) |

*(Full JSON evidence in `data/generated/`: `cycle5_eval_comparison.json`, `prompt11_constrained_eval.json`, `prompt13_capacity_comparison.json`.)*

---

## Quick Start: Ollama

```bash
# Direct from Hugging Face Hub
ollama run hf.co/daoud88/MicroSQL-LLM "top 5 completed orders in 2025"

# Or build local Modelfiles from repository root
ollama create microsql-lm -f Modelfile
ollama run microsql-lm "top 5 completed orders in 2025"

# Or create dialect-pinned Ollama models
ollama create microsql-oracle -f deploy/Modelfile.oracle
ollama create microsql-teradata -f deploy/Modelfile.teradata
ollama create microsql-mssql -f deploy/Modelfile.mssql
ollama create microsql-mysql -f deploy/Modelfile.mysql
```

Verified live on **Ollama 0.23.0**: `0.32s` CPU load, `4.06 MiB` model buffer, **4/4 exact character-for-character match** vs. native NumPy across Oracle, Teradata, MSSQL, and MySQL.

---

## Quick Start: LM Studio

1. Copy `models/micro_sql_llm.gguf` into LM Studio's models folder:
   - **Windows (PowerShell):**
     ```powershell
     $dest = "$env:USERPROFILE\.lmstudio\models\local\microsql-lm"
     New-Item -ItemType Directory -Force -Path $dest | Out-Null
     Copy-Item "models\micro_sql_llm.gguf" "$dest\micro_sql_llm.gguf"
     ```
   - **macOS / Linux:**
     ```bash
     mkdir -p ~/.lmstudio/models/local/microsql-lm
     cp models/micro_sql_llm.gguf ~/.lmstudio/models/local/microsql-lm/micro_sql_llm.gguf
     ```
2. Load `local/microsql-lm/micro_sql_llm.gguf` in LM Studio using the settings in [`deploy/lmstudio-preset.json`](deploy/lmstudio-preset.json) (`n_ctx=256`, `temperature=0.0`, `stop=["<|eos|>", "<|pad|>"]`, prompt template `<|task:generate|><|dialect:mssql|><|in|>{prompt}<|out|>`).
3. **For full hybrid AST grounding & classification heads (`dialect`, `issue`, `validity`)**, run the local OpenAI-compatible `/v1` server below instead of raw GGUF.

---

## Quick Start: Python SDK / CLI (Pure NumPy — Zero PyTorch)

```bash
pip install .          # numpy only!
# or: pip install -e ".[server,dev]"
```

```python
from micro_llm import MicroSQLClient

# mode="hybrid" (default) combines neural heads with deterministic SQL AST engine;
# mode="neural" runs only the pure-NumPy Transformer weights.
client = MicroSQLClient.from_pretrained("models", mode="hybrid")
# Or download directly from Hugging Face Hub:
# client = MicroSQLClient.from_hub("daoud88/MicroSQL-LLM", mode="hybrid")

res = client.generate(
    prompt="Show top 5 completed orders by total_amount descending",
    dialect="oracle",
    schema_tables={"orders": ["order_id", "customer_id", "status", "total_amount", "order_date"]},
)
print(res["sql"])
```

CLI:
```bash
python -m micro_llm.sdk generate --dialect oracle --schema "orders(order_id,status,total_amount)" --prompt "Show top 5 completed orders by total_amount descending"
python -m micro_llm.sdk --json analyze --sql "SELECT * FROM orders WHERE ROWNUM <= 5 ORDER BY total_amount DESC"
```

---

## Quick Start: Standalone OpenAI-Compatible `/v1` Server

```bash
pip install -r requirements.txt
python -m micro_llm.openai_server --host 127.0.0.1 --port 8080
```

Exposes `GET /v1/models`, `POST /v1/chat/completions` (JSON + SSE `stream=true`), and `POST /v1/completions` with aliases `microsql-lm`, `microsql-oracle`, `microsql-teradata`, `microsql-mssql`, `microsql-mysql`, `microsql-sqlite`, and `microsql-lm-neural`. Works directly with the OpenAI Python/JS SDKs, LangChain, LlamaIndex, Continue, Open WebUI, and cURL.

---

## Control-Token Prompt Format

```text
<|task:TASK|><|dialect:DIALECT|>[<|schema|>table(col1,col2,...)]<|in|>INPUT<|out|>
```

| Field | Supported Values |
| :--- | :--- |
| `TASK` | `generate`, `understand`, `review`, `optimize`, `translate`, `validate` |
| `DIALECT` | `oracle`, `teradata`, `mssql`, `mysql`, `sqlite` |
| `schema` *(optional)* | Compact `orders(order_id,status,total_amount);customers(customer_id,region)` |
| Stop tokens | `<|eos|>`, `<|pad|>` |

---

## Verification & Development

```bash
# Run standalone tests (no app/ or db_connectors/ required)
python -m pytest -v

# Verify GGUF v3 binary header, metadata, tensor shapes & alignment
python -m micro_llm.export_gguf --verify-only models/micro_sql_llm.gguf

# Lint
python -m ruff check micro_llm sql_engine evals tests

# Team golden-query eval & CI regression gate
python -m evals.runner --mode hybrid --ci-gate

# Offline read-only team workflows (PR review, Oracle<->Teradata migration, slow-query explainer)
python -m micro_llm.workflows --help
# Or after `pip install .`: microsql-workflows --help

# Refresh online datasets & continue multi-cycle training (requires PyTorch)
pip install -r requirements-train.txt
python -m micro_llm.public_datasets
python -m micro_llm.train --multicycle --output-dir models --cache-dir data/hf_cache
python -m micro_llm.export_gguf
```

### Roadmap (Sub-Project Development)
- Larger context window (`512`–`1024`) with expanded multi-table Oracle PL/SQL, Teradata BTEQ/FASTLOAD, and T-SQL stored procedure corpora.
- Direct-preference / execution-feedback tuning against sandboxed SQL execution plans.
- Native `Q4_K_M` / `Q8_0` GGUF benchmarks and ONNX Runtime / WebGPU exports for in-browser SQL IDE inference.
- Expanded strict-dialect transpilation and optimizer rewrite rules.

---

## License — Apache-2.0

Copyright 2026 **daoudz** ([https://github.com/daoudz](https://github.com/daoudz)).

Licensed under the **Apache License, Version 2.0** for both source code and trained `MicroSQL-LM` model weights (`.npz`, `.gguf`). Commercial, proprietary, SaaS, academic, and open-source use are permitted under the terms of [`LICENSE`](LICENSE). For optional custom dialect fine-tuning or enterprise support, see [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md).
