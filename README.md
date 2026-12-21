# OpenABF

Open-source Python library modelling an ABF housing association and its
units. Every unit is either **andel** or **erhverv**, and is either **owned**
or **rental**.

> **Status:** pre-alpha. The core data model is in place; persistence and
> reporting features will follow.

## Quick start

```python
from openabf import ABF, Unit

abf = ABF("My association")
abf.add_unit(Unit.andel("A1", "owned", area_m2=72))
abf.add_unit(Unit.erhverv("E1", "rental", area_m2=110))

abf.find("andel")              # all andel units
abf.find(tenure="rental")      # all rental units
abf.counts()                   # units per (type, tenure)
abf.total_area_m2("erhverv")   # 110.0
```

Types and tenures accept enums (`UnitType`, `Tenure`) or text, including the
Danish words `ejer` and `leje`.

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
