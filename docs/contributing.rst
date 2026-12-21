Contributing
============

.. code-block:: bash

   pip install -e ".[dev]"
   pytest
   ruff check .
   sphinx-build -W -b html docs docs/_build/html
