# OpenABF

Open-source Python library for reading Axon Binary Format (`.abf`)
electrophysiology files. OpenABF re-implements parts of the
[pyABF](https://github.com/swharden/pyABF) API.

> **Status:** pre-alpha. The package skeleton is in place; file reading
> features are being added in follow-up pull requests.

## Installation

```bash
pip install openabf            # once released
pip install -e ".[dev]"        # from a clone, with test and docs tooling
```

Optional extras: `plot` (matplotlib), `test`, `docs`, `dev`.

## Development

```bash
pytest                                  # run the tests
ruff check .                            # lint
sphinx-build -b html docs docs/_build/html   # build the docs
```

Tutorial notebooks live in [`notebooks/`](notebooks) and are rendered into
the Sphinx documentation.

## License

Apache License 2.0, see [LICENSE](LICENSE).

OpenABF is an independent project and is not affiliated with pyABF. pyABF is
MIT-licensed; any code derived from it keeps its original copyright notice.
