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

## License

MIT, see `LICENSE`.
