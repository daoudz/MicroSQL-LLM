"""Standalone Portability Tests for MicroSQL-LLM (zero imports from app/ or db_connectors/)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from micro_llm.config import MicroSQLConfig
from micro_llm.export_gguf import verify_gguf
from micro_llm.openai_server import create_openai_app
from micro_llm.sdk import MicroSQLClient

REPO_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = REPO_ROOT / "models"


def test_standalone_sdk_hybrid_and_neural() -> None:
    hybrid = MicroSQLClient.from_pretrained(MODELS_DIR, mode="hybrid")
    assert hybrid.model_info()["sdk_mode"] == "hybrid"

    gen = hybrid.generate(
        "top 5 completed orders in 2025",
        dialect="oracle",
        schema_tables={"orders": ["order_id", "customer_id", "order_date", "status", "total_amount"]},
    )
    assert "FETCH FIRST 5 ROWS ONLY" in gen["sql"].upper()
    assert gen["validation"]["valid"] is True

    val = hybrid.validate("SELECT order_id FROM orders LIMIT 5", dialect="oracle")
    assert val["valid"] is False

    neural = MicroSQLClient.from_pretrained(MODELS_DIR, mode="neural")
    assert neural.model_info()["sdk_mode"] == "neural"
    assert neural._service is None
    ana = neural.analyze("SELECT TOP 5 order_id FROM orders WITH (NOLOCK)")
    assert ana["predicted_dialect"] == "mssql"

    proc = subprocess.run(
        [sys.executable, "-m", "micro_llm.sdk", "--model-dir", str(MODELS_DIR), "--mode", "neural", "--json", "info"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(proc.stdout)["sdk_mode"] == "neural"


def test_standalone_openai_server() -> None:
    client = TestClient(create_openai_app(model_dir=MODELS_DIR))
    assert client.get("/health").status_code == 200

    models = client.get("/v1/models")
    assert models.status_code == 200
    ids = {m["id"] for m in models.json()["data"]}
    assert {"microsql-lm", "microsql-oracle", "microsql-teradata", "microsql-mssql", "microsql-mysql", "microsql-lm-neural"} <= ids

    r = client.post(
        "/v1/chat/completions",
        json={
            "model": "microsql-oracle",
            "messages": [{"role": "user", "content": "top 5 completed orders in 2025"}],
        },
    )
    assert r.status_code == 200
    assert "FETCH FIRST 5 ROWS ONLY" in r.json()["choices"][0]["message"]["content"].upper()

    r_comp = client.post(
        "/v1/completions",
        json={
            "model": "microsql-lm-neural",
            "prompt": "<|task:generate|><|dialect:mysql|><|in|>top 5 orders<|out|>",
            "max_tokens": 32,
        },
    )
    assert r_comp.status_code == 200
    assert len(r_comp.json()["choices"][0]["text"]) > 0


def test_gguf_modelfiles_and_lmstudio_preset() -> None:
    cfg = MicroSQLConfig.load(MODELS_DIR / "config.json")
    insp = verify_gguf(MODELS_DIR / "micro_sql_llm.gguf", expected_config=cfg)
    assert insp.valid is True, insp.errors
    assert insp.metadata.get("general.architecture") == "llama"

    root_mf = (REPO_ROOT / "Modelfile").read_text(encoding="utf-8")
    assert "FROM ./models/micro_sql_llm.gguf" in root_mf

    for dialect in ("oracle", "teradata", "mssql", "mysql"):
        mf_text = (REPO_ROOT / "deploy" / f"Modelfile.{dialect}").read_text(encoding="utf-8")
        assert f"<|dialect:{dialect}|>" in mf_text
        assert "FROM ../models/micro_sql_llm.gguf" in mf_text

    preset = json.loads((REPO_ROOT / "deploy" / "lmstudio-preset.json").read_text(encoding="utf-8"))
    assert preset["context_length"] == cfg.max_seq_len
    assert "<|eos|>" in preset["stop_strings"]
    assert "<|pad|>" in preset["stop_strings"]


def test_standalone_canonical_hub_naming_and_from_hub_default(monkeypatch) -> None:
    import types

    captured: dict[str, object] = {}

    def _fake_snapshot_download(**kwargs: object) -> str:
        captured.update(kwargs)
        return str(MODELS_DIR)

    fake_hf = types.ModuleType("huggingface_hub")
    fake_hf.snapshot_download = _fake_snapshot_download  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "huggingface_hub", fake_hf)

    client = MicroSQLClient.from_hub(mode="neural")
    assert captured["repo_id"] == "daoud88/MicroSQL-LLM"
    assert client.model_info()["model_name"] == "MicroSQL-LM-4.0M-INT8-v2"

    for rel in (
        "README.md",
        "pyproject.toml",
        "micro_llm/sdk.py",
        "docs/TRAINING_LOG_REPORT.md",
        "deploy/hf_space/README.md",
        "deploy/hf_space/index.html",
        "deploy/hf_space/worker.js",
        "deploy/hf_space/space_runner.py",
        "deploy/hf_space/app.py",
    ):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "MicroSQl-LLM" not in text, f"Legacy typo found in {rel}"
    assert "https://huggingface.co/daoud88/MicroSQL-LLM" in (REPO_ROOT / "README.md").read_text(encoding="utf-8")
