import re

import openabf


def test_version_is_pep440_like():
    assert re.match(r"^\d+\.\d+\.\d+", openabf.__version__)
