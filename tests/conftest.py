import numpy as np
import pytest


@pytest.fixture
def episodic_data():
    rng = np.random.default_rng(42)
    return rng.normal(scale=40.0, size=(6, 2, 800))  # sweeps, channels, points


@pytest.fixture
def abf_path(tmp_path, episodic_data):
    from openabf import write_abf

    path = tmp_path / "episodic.abf"
    write_abf(
        path,
        episodic_data,
        20000,
        units=["pA", "mV"],
        channel_names=["Clamp", "Membrane"],
        sweep_interval=2.0,
        comment="test file",
    )
    return path
