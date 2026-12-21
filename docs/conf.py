"""Sphinx configuration for OpenABF."""

import shutil
from pathlib import Path

import openabf

project = "OpenABF"
author = "OpenABF contributors"
copyright = "2026, OpenABF contributors"
release = openabf.__version__
version = ".".join(release.split(".")[:2])

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "myst_nb",
    "sphinx_copybutton",
]

autosummary_generate = True
autodoc_typehints = "description"
napoleon_numpy_docstring = True
napoleon_google_docstring = False

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable", None),
}

source_suffix = {".rst": "restructuredtext", ".md": "myst-nb", ".ipynb": "myst-nb"}
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "jupyter_execute"]

# Notebooks are the source of truth in ../notebooks and are copied into the
# docs tree (docs/tutorials, git-ignored) so Sphinx can render them.
nb_execution_mode = "auto"  # run notebooks that have no stored outputs
nb_execution_timeout = 120
nb_execution_raise_on_error = True

_here = Path(__file__).parent
_src, _dst = _here.parent / "notebooks", _here / "tutorials"
if _dst.exists():
    shutil.rmtree(_dst)
_dst.mkdir()
for _nb in [*sorted(_src.glob("*.ipynb")), _src / "index.md"]:
    shutil.copy2(_nb, _dst / _nb.name)

html_theme = "furo"
html_title = f"OpenABF {version}"
html_static_path = ["_static"]
