# Tutorial notebooks

Each notebook covers one feature of OpenABF. They are rendered in the Sphinx
docs (see `docs/conf.py`), so keep them self-contained and clear their outputs
before committing.

| Notebook | Topic |
| --- | --- |
| `01_getting_started.ipynb` | Installing and importing OpenABF |
| `02_reading_abf_files.ipynb` | Opening files, sweeps, channels, baseline subtraction |
| `03_generating_abf_files.ipynb` | Creating ABF2 files with `write_abf` |

Run locally:

```bash
pip install -e ".[plot]" jupyter
jupyter lab notebooks/
```
