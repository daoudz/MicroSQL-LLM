# MicroSQL-LM Usage Guide: Ollama, LM Studio, Python SDK & OpenAI `/v1` API

Complete guide for running and embedding **`MicroSQL-LM-4.0M-INT8-v2`** (`4,005,136` parameters, `3.61 MB` INT8 `.npz`, `4.12 MB` GGUF v3 `Q8_0`) in **Ollama**, **LM Studio**, **Python**, **Node.js/TypeScript**, **LangChain**, **LlamaIndex**, and **cURL**.

---

## 1. Choosing the Right Runtime Mode

| Deployment Path | Dependencies | Auxiliary Heads (`dialect`, `issue`, `validity`) | Deterministic AST Grounding & Rewrites | Best For |
| :--- | :--- | :---: | :---: | :--- |
| **Ollama Native GGUF** (`Modelfile` / `deploy/Modelfile.*`) | Ollama (`llama.cpp`) | No *(causal LM only)* | No | Zero-Python local CLI/API workflows |
| **LM Studio Native GGUF** (`models/micro_sql_llm.gguf`) | LM Studio (`llama.cpp`) | No *(causal LM only)* | No | Desktop GUI experimentation with raw GGUF |
| **Python SDK (`mode="hybrid"`)** (`micro_llm/sdk.py`) | `numpy` + `micro_llm/` + `sql_engine/` | Yes (`~8 ms` CPU) | Yes | Embedding inside Python apps, ETL, BI & agents |
| **Python SDK (`mode="neural"`)** (`micro_llm/sdk.py`) | **`numpy` only** | Yes (`~8 ms` CPU) | No (raw Transformer) | Minimal-footprint neural classification & drafting |
| **Standalone OpenAI `/v1` Server** (`micro_llm/openai_server.py`) | FastAPI + Uvicorn + NumPy | Yes | Yes (via aliases) | Node.js, Go, Java, LangChain, LlamaIndex, Open WebUI, Continue |

---

## 2. Running Locally on Ollama

### 2.1 Create & Run the Default Model

From the `MicroSQL-LLM` repository root (`Modelfile` references `./models/micro_sql_llm.gguf`):

```bash
# Optional: verify GGUF binary integrity first
python -m micro_llm.export_gguf --verify-only models/micro_sql_llm.gguf

# Register in Ollama (default template: generate / mssql)
ollama create microsql-lm -f Modelfile

# Run single-shot generation
ollama run microsql-lm "top 5 completed orders in 2025"
```

### 2.2 Dialect-Pinned Ollama Models

Pre-built Modelfiles are included in `deploy/` for each major enterprise SQL engine:

```bash
ollama create microsql-oracle   -f deploy/Modelfile.oracle
ollama create microsql-teradata -f deploy/Modelfile.teradata
ollama create microsql-mssql    -f deploy/Modelfile.mssql
ollama create microsql-mysql    -f deploy/Modelfile.mysql

ollama run microsql-oracle   "top 5 completed orders in 2025"
ollama run microsql-teradata "top 5 completed orders in 2025"
ollama run microsql-mysql    "top 5 completed orders in 2025"
```

### 2.3 Passing Schemas & Switching Tasks via Ollama HTTP API (`raw: true`)

To pass compact table schemas (`table(col1,col2,...)`) or switch between `generate`, `understand`, `review`, `optimize`, `translate`, and `validate`, send `raw: true` to `http://127.0.0.1:11434/api/generate`:

```bash
# Generate Oracle SQL with schema context
curl http://127.0.0.1:11434/api/generate -d '{
  "model": "microsql-lm",
  "raw": true,
  "stream": false,
  "prompt": "<|task:generate|><|dialect:oracle|><|schema|>orders(order_id,customer_id,status,total_amount,order_date)<|in|>List top 5 orders by total_amount descending<|out|>",
  "options": {"temperature": 0.0, "num_predict": 96, "num_ctx": 256, "stop": ["<|eos|>", "<|pad|>"]}
}'

# Review an Oracle query for anti-patterns
curl http://127.0.0.1:11434/api/generate -d '{
  "model": "microsql-lm",
  "raw": true,
  "stream": false,
  "prompt": "<|task:review|><|dialect:oracle|><|in|>SELECT * FROM orders WHERE ROWNUM <= 10 ORDER BY total_amount DESC<|out|>",
  "options": {"temperature": 0.0, "num_predict": 96, "num_ctx": 256, "stop": ["<|eos|>", "<|pad|>"]}
}'

# Optimize an MSSQL query
curl http://127.0.0.1:11434/api/generate -d '{
  "model": "microsql-lm",
  "raw": true,
  "stream": false,
  "prompt": "<|task:optimize|><|dialect:mssql|><|schema|>employees(emp_id,full_name,salary,hire_date)<|in|>SELECT TOP 5 emp_id, salary FROM employees WITH (NOLOCK) WHERE YEAR(hire_date) = 2024<|out|>",
  "options": {"temperature": 0.0, "num_predict": 96, "num_ctx": 256, "stop": ["<|eos|>", "<|pad|>"]}
}'
```

### 2.4 Verified GGUF v3 Binary Specs & Ollama Parity

- **Format**: GGUF v3, `general.architecture = "llama"`, `general.name = "MicroSQL-LM-4.0M-INT8-v2"`
- **Quantization**: `Q8_0` (`general.file_type = 7`) for 2D projection & tied embedding weights; `F32` for 1D `RMSNorm` weights
- **Structure**: `56` tensors, `33` metadata KV entries, `alignment = 32`, `tensor_data_offset = 57824`
- **File Size**: `4,318,688` bytes (`4.12 MB`)
- **SHA-256**: `dcd727a6cd365b3f8062fc5a3cd494fb6bd9743dddefb54aff3b6933f5fcad9a`
- **Ollama 0.23.0 Verification**: `0.32s` CPU load, `4.06 MiB` CPU model buffer, `0.38 MiB` KV buffer, **4/4 exact character-for-character output match** and **14/14 token count parity** vs. native NumPy across Oracle, Teradata, MSSQL, and MySQL.

---

## 3. Running Locally on LM Studio

### Option A: Direct GGUF Import (`models/micro_sql_llm.gguf`)

1. Copy `models/micro_sql_llm.gguf` into LM Studio's `publisher/repo/` directory layout:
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
   *(If you configured a custom Models Directory in LM Studio Settings, place `local/microsql-lm/micro_sql_llm.gguf` inside that folder instead.)*
2. Open **LM Studio -> My Models** and load `local/microsql-lm/micro_sql_llm.gguf`.
3. Apply the recommended settings from [`deploy/lmstudio-preset.json`](../deploy/lmstudio-preset.json):
   - **Context Length (`n_ctx`)**: `256`
   - **Temperature**: `0.0`
   - **Top P**: `0.9`
   - **Max Predicted Tokens**: `96`
   - **Stop Strings**: `<|eos|>`, `<|pad|>`
4. Configure the **Prompt Template** (Manual / Custom):
   - **System Prefix / Suffix**: `<|schema|>` / *(empty)*
   - **User Prefix / Suffix**: `<|task:generate|><|dialect:mssql|><|in|>` / `<|out|>`
   - Replace `mssql` with `oracle`, `teradata`, `mysql`, or `sqlite`, and `generate` with `understand`, `review`, `optimize`, `translate`, or `validate`.
5. Or test raw control-token prompts directly in LM Studio's Playground:
   ```text
   <|task:generate|><|dialect:oracle|><|schema|>orders(order_id,customer_id,status,total_amount,order_date)<|in|>List top 5 orders by total_amount descending<|out|>
   ```

### Option B: Connect OpenAI-Compatible Clients to the Hybrid `/v1` Server

For full hybrid neuro-symbolic SQL intelligence (including AST validation, deterministic optimizer rewrites, `dialect_head`, `issue_head`, and `validity_head`):

```bash
python -m micro_llm.openai_server --host 127.0.0.1 --port 8080
```

Configure your client (Open WebUI, Continue, Cline, LangChain, LlamaIndex, or any OpenAI-compatible UI):
- **Base URL**: `http://127.0.0.1:8080/v1`
- **API Key**: `microsql-local` *(any non-empty string)*
- **Model**: `microsql-lm`, `microsql-oracle`, `microsql-teradata`, `microsql-mssql`, `microsql-mysql`, `microsql-sqlite`, or `microsql-lm-neural`

---

## 4. Embedding in Other Python Projects

### 4.1 Pure-NumPy High-Level SDK (`MicroSQLClient`)

```python
from micro_llm.sdk import MicroSQLClient

# mode="hybrid" uses sql_engine + neural model (only requires numpy!)
# mode="neural" uses ONLY the pure-NumPy Transformer weights
client = MicroSQLClient.from_pretrained("models", mode="hybrid")

schema = {
    "orders": ["order_id", "customer_id", "region", "status", "total_amount", "order_date"],
    "employees": ["emp_id", "dept_id", "full_name", "salary", "hire_date"],
}

# Generate dialect-specific SQL
gen = client.generate(
    prompt="Show top 5 completed orders by total_amount descending",
    dialect="oracle",
    schema_tables=schema,
)
print(gen["sql"])

# Review, Optimize, Translate, Validate, Understand & Analyze
rev = client.review("SELECT * FROM orders WHERE ROWNUM <= 10 ORDER BY total_amount DESC", dialect="oracle", schema_tables=schema)
opt = client.optimize("SELECT TOP 5 emp_id, salary FROM employees WITH (NOLOCK) WHERE YEAR(hire_date) = 2024", dialect="mssql", schema_tables=schema)
tr  = client.translate("SELECT * FROM orders WHERE ROWNUM <= 10 ORDER BY total_amount DESC", source_dialect="oracle", target_dialect="mssql")
val = client.validate("SELECT region, COUNT(*) AS order_cnt FROM orders WHERE status = 'completed' GROUP BY region LIMIT 10", dialect="mysql", schema_tables=schema)
und = client.understand("LOCKING ROW FOR ACCESS SEL TOP 10 customer_id, total_amount FROM orders ORDER BY total_amount DESC", dialect="teradata")
ana = client.analyze("SELECT * FROM orders WHERE ROWNUM <= 10 ORDER BY total_amount DESC")
```

### 4.2 Low-Level Engine (`MicroSQLInferenceEngine`)

```python
from micro_llm.inference import MicroSQLInferenceEngine

engine = MicroSQLInferenceEngine.load("models")
prompt = engine.tokenizer.format_prompt(
    task="generate",
    dialect="teradata",
    user_input="Show top 10 accounts by balance descending",
    schema_hint="accounts(account_id,customer_id,balance,region)",
)
out = engine.generate(prompt, max_new_tokens=96, temperature=0.0)
print(out["text"], f"({out['latency_ms']} ms)")
```

### 4.3 Standalone CLI (`python -m micro_llm.sdk`)

```bash
python -m micro_llm.sdk --json info
python -m micro_llm.sdk generate --dialect oracle --schema "orders(order_id,status,total_amount)" --prompt "Show top 5 completed orders by total_amount descending"
python -m micro_llm.sdk optimize --dialect mssql --sql "SELECT TOP 5 emp_id FROM employees WITH (NOLOCK) WHERE YEAR(hire_date) = 2024"
python -m micro_llm.sdk translate --source oracle --target mssql --sql "SELECT * FROM orders WHERE ROWNUM <= 10 ORDER BY total_amount DESC"
python -m micro_llm.sdk --json analyze --sql "LOCKING ROW FOR ACCESS SEL TOP 10 customer_id FROM orders"
python -m micro_llm.sdk --mode neural --json generate --dialect teradata --schema "accounts(account_id,balance)" --prompt "Show top 10 accounts by balance descending"
```

---

## 5. Using from Any Language via OpenAI-Compatible `/v1` Server

Start the server:
```bash
python -m micro_llm.openai_server --host 127.0.0.1 --port 8080
```

### cURL
```bash
curl -X POST http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "microsql-oracle",
    "temperature": 0.0,
    "messages": [
      {"role": "system", "content": "task: generate\nschema: orders(order_id,customer_id,status,total_amount,order_date)"},
      {"role": "user", "content": "Show top 5 completed orders by total_amount descending"}
    ]
  }'
```

### Node.js / TypeScript (`npm install openai`)
```typescript
import OpenAI from "openai";

const client = new OpenAI({
  baseURL: "http://127.0.0.1:8080/v1",
  apiKey: "microsql-local",
});

const res = await client.chat.completions.create({
  model: "microsql-oracle",
  temperature: 0,
  messages: [
    { role: "system", content: "task: generate\nschema: orders(order_id,customer_id,status,total_amount,order_date)" },
    { role: "user", content: "Show top 5 completed orders by total_amount descending" },
  ],
});
console.log(res.choices[0].message.content);
```

### Python `openai` SDK / LangChain / LlamaIndex
```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8080/v1", api_key="microsql-local")
resp = client.chat.completions.create(
    model="microsql-mssql",
    temperature=0.0,
    messages=[
        {"role": "system", "content": "task: optimize"},
        {"role": "user", "content": "SELECT TOP 5 emp_id, salary FROM employees WITH (NOLOCK) WHERE YEAR(hire_date) = 2024"},
    ],
)
print(resp.choices[0].message.content)
```

---

## 6. Honest Technical Notes: GGUF / `llama.cpp` / Ollama / LM Studio

1. **RoPE Permutation**: Native `MicroSQL-LM` uses half-split (NeoX-style) RoPE, while `llama.cpp`'s `llama` architecture uses interleaved RoPE. `micro_llm/export_gguf.py` permutes `attn_q.weight` and `attn_k.weight` rows during export (`microsql.rope_permuted_for_llama_cpp = true`), matching native attention logits to `< 1e-5`.
2. **Tokenizer Mapping (`longest_match_trie` -> `t5` UGM Viterbi)**: `MicroSQLTokenizer` is a greedy left-to-right longest-match trie. In GGUF, it is encoded as `tokenizer.ggml.model = "t5"` (`LLAMA_VOCAB_TYPE_UGM`) with `add_space_prefix = false`, spaces mapped to `▁` (`\u2581`), control tokens marked `CONTROL`, and length-favoring scores. On rare ambiguous overlapping substrings or literal `▁` (U+2581) characters, UGM Viterbi segmentation can differ slightly from greedy longest-match.
3. **Omitted Auxiliary Heads in Raw GGUF**: Standard `llama.cpp` / Ollama / LM Studio GGUF runs the causal LM Transformer backbone only (`microsql.auxiliary_heads_omitted = true`). The 3 auxiliary classification heads (`dialect_head`, `issue_head`, `validity_head`) and deterministic AST grounding/rewriting are only executed via `MicroSQLClient` (`mode="hybrid"`) or `python -m micro_llm.openai_server`.

---

## 7. Retraining & Re-Exporting GGUF (Sub-Project Development)

```bash
pip install -r requirements-train.txt

# 1. Retrieve & deduplicate public Hugging Face SQL datasets (zero leakage vs frozen_eval.json)
python -m micro_llm.public_datasets --cache-dir data/hf_cache

# 2. Continue multi-cycle training from current checkpoint
python -m micro_llm.train --multicycle --output-dir models --cache-dir data/hf_cache

# 3. Re-export & verify GGUF v3 binary + regenerate deploy/Modelfile
python -m micro_llm.export_gguf
python -m micro_llm.export_gguf --verify-only models/micro_sql_llm.gguf
```
