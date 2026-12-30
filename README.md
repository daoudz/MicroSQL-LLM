# MicroSQL-LLM (`MicroSQL-LM-4.0M-INT8-v2`)

**Ultra-compact 4.0M-parameter multi-dialect SQL language model** trained for **Oracle**, **Teradata**, **Microsoft SQL Server (MSSQL / T-SQL)**, **MySQL**, and **SQLite** — ready for **Ollama**, **LM Studio**, **pure-NumPy Python embedding** (zero PyTorch), and **OpenAI-compatible `/v1` API** serving.

[![Parameters](https://img.shields.io/badge/parameters-4.0M%20(4%2C005%2C136)-blue)](#model-summary--benchmarks)
[![NPZ](https://img.shields.io/badge/INT8%20.npz-3.61%20MB-success)](models/micro_sql_llm.npz)
[![GGUF](https://img.shields.io/badge/GGUF%20v3%20Q8__0-4.12%20MB-success)](models/micro_sql_llm.gguf)
[![Ollama](https://img.shields.io/badge/Ollama-verified%200.23.0-informational)](#quick-start-ollama)
[![License](https://img.shields.io/badge/license-GPLv3%20(Non--Free%20for%20Commercial%20Use)-red)](COMMERCIAL_LICENSE.md)

> [!TIP]
> **Parent Enterprise SQL IDE:** Looking for the full multi-tab SQL editor, autonomous verification agent, connection pool, Fernet vault, and 12-table sandbox DB? Visit **[github.com/daoudz/SQL-Studio](https://github.com/daoudz/SQL-Studio)**. This repository is the standalone model & runtime sub-project for focused model development and easy integration into any tool.

---

## Documentation

- **[Usage Guide: Ollama, LM Studio, Python SDK & OpenAI `/v1` Server](docs/USAGE_AND_OLLAMA_LMSTUDIO_GUIDE.md)** — Complete step-by-step instructions, dialect Modelfiles, LM Studio presets, control-token reference, and Node.js / LangChain / LlamaIndex integration.
- **[Comprehensive Training Log & Benchmark Report](docs/TRAINING_LOG_REPORT.md)** — 3-stage progression (`0.87M -> 4.0M v1 -> 4.0M v2`), 7 Hugging Face dataset sources & SHA-256 zero-leakage audit, Cycle 1–4 / Epoch 1–14 logs, quantization parity, and qualitative SQL probes.
- **[Commercial License Notice](COMMERCIAL_LICENSE.md)** — Free under GPLv3 for non-commercial use; separate paid commercial license required for business/enterprise production use.

---

## Model Summary & Benchmarks

- **Architecture**: 6-layer Llama-style decoder-only micro-transformer (`RMSNorm`, `RoPE`, Grouped-Query Attention `8Q/2KV`, `SwiGLU`, tied embeddings, `vocab=2,560`, `d_model=256`, `d_ff=512`, `max_seq_len=256`) + 3 multi-task heads (`dialect_head`, 10-rule `issue_head`, `validity_head`).
- **Training Data**: **7 public Hugging Face SQL repositories** (`276,346` raw -> `180,233` unique AST-validated rows: `train=148,767`, `val=13,224`, `heldout_test=18,242`; **0** SQL-hash & **0** schema-fingerprint leakage verified in [`data/hf_cache/dataset_manifest.json`](data/hf_cache/dataset_manifest.json)).
- **Training Cycles**: **4 cycles / 14 cumulative epochs** (`115,000` cumulative training samples).

| Metric (Frozen Zero-Leakage Held-Out Eval) | `0.87M` Baseline | `4.0M` v1 | `4.0M` v2 (Final) |
| :--- | ---: | ---: | ---: |
| Parameters | 871,439 | 4,005,136 | **4,005,136** |
| Disk Size (INT8 `.npz`) | 0.81 MB | 3.61 MB | **3.61 MB** (`3,782,960 B`, 4.23x vs FP32) |
| GGUF v3 Export (`Q8_0`) | — | — | **4.12 MB** (`4,318,688 B`) |
| Completion Loss | 12.4671 | 0.6996 | **0.5274** (-24.6% vs v1) |
| Completion Perplexity | 259,657.898 | 2.013 | **1.694** (-0.319 vs v1) |
| Completion Token Accuracy | 6.03% | 84.24% | **87.37%** (+3.13 pp vs v1) |
| AST + Schema Pass Rate | 0.00% | 90.00% | **91.33%** (+1.33 pp vs v1) |
| Basic SQL Pass Rate | 0.00% | 95.41% | **94.90%** (-0.51 pp vs v1) |
| Raw-SQL Dialect Accuracy (5 dialects) | 100.00% | 100.00% | **100.00%** |
| Raw-SQL Anti-Pattern F1 (10 rules) | 100.00% | 100.00% | **100.00%** |
| SQL Validity Accuracy / Macro-F1 | N/A | 98.70% | **99.50%** (+0.80 pp vs v1) |
| FP32-vs-INT8 Cosine Similarity | N/A | 0.99982 | **0.99988** (Top-1 match: `true`) |
| Pure-NumPy CPU Latency (Analyze / Generate) | 4.39 / 27.68 ms | 7.91 / 166.07 ms | **8.06 / 162.60 ms** |

---

## Quick Start: Ollama

```bash
# Default MSSQL Modelfile (from repository root)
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
python -m ruff check micro_llm sql_engine tests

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

## License — GPLv3 (Non-Free for Commercial Use)

Copyright (c) 2026 **daoudz** ([https://github.com/daoudz](https://github.com/daoudz)). All rights reserved.

- **Non-Commercial Use (Free):** Licensed under the **GNU General Public License v3.0 (GPLv3)** for personal, educational, academic research, and non-commercial open-source development — see [`LICENSE`](LICENSE).
- **Commercial Use (Non-Free):** Commercial, corporate, internal enterprise production, SaaS/hosted offerings, bundling inside proprietary products, paid consulting deliverables, or revenue-generating use requires a **separate paid Commercial License** — see [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md).
