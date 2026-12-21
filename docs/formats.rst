Supported formats
=================

.. list-table::
   :header-rows: 1

   * - Feature
     - Status
   * - ABF2 files, gap-free (mode 3)
     - Supported
   * - ABF2 files, fixed-length episodic sweeps (modes 2, 4, 5)
     - Supported
   * - 16-bit integer and 32-bit float data
     - Supported
   * - Multi-channel recordings
     - Supported
   * - ABF2 variable-length event-driven (mode 1)
     - Not yet (raises :class:`~openabf.UnsupportedAbfError`)
   * - ABF1 files
     - Not yet (raises :class:`~openabf.UnsupportedAbfError`)
   * - Stimulus waveforms, tags
     - Not yet
   * - Writing ABF2 (gap-free and episodic)
     - Supported via :func:`openabf.write_abf`

The API follows `pyABF <https://github.com/swharden/pyABF>`_ naming
(``ABF``, ``setSweep``, ``sweepX``, ``sweepY``, ``adcUnits``, ...). pyABF
is MIT licensed and is used as a cross-check in OpenABF's test suite.
