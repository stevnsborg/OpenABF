Contributing
============

.. code-block:: bash

   pip install -e ".[dev]"
   pytest
   ruff check .
   sphinx-build -W -b html docs docs/_build/html

Tutorial notebooks live in ``notebooks/``. They are copied into the
documentation at build time, so edit them there, not under ``docs/tutorials``.
Clear notebook outputs before committing unless the output is intended to be
shown in the docs.
