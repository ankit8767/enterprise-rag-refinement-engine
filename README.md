# enterprise-rag-refinement-engine

A retrieval-augmented generation service that refines what it retrieves before it answers. It is built to run the same way on a laptop, in a container and on Kubernetes, using a self-hosted vector store.

This repository is being built in small steps. This README only describes what is already committed.

## Install

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Check it works

```
python -c "import refinery; print(refinery.version())"
pytest
```

## Configuration

Settings come from three layers, later ones winning: built-in defaults, an optional TOML file, then environment variables.

```python
from refinery.config import load_settings

settings = load_settings("examples/config.toml")
```

| Setting | Environment variable | Default |
| --- | --- | --- |
| `store` (`memory` or `qdrant`) | `REFINERY_STORE` | `memory` |
| `qdrant_url` | `QDRANT_URL` | `http://localhost:6333` |
| `gemini_api_key` | `GEMINI_API_KEY` | unset |
| `top_k` | `REFINERY_TOP_K` | `20` |
| `keep_k` | `REFINERY_KEEP_K` | `5` |
| `min_score` | `REFINERY_MIN_SCORE` | `0.2` |

The API key is only read from the environment and is hidden from `repr`. Bad values raise `refinery.errors.ConfigError` with a message that names the setting. Copy `.env.example` to `.env` for a local setup.

## License

MIT, see `LICENSE`.
