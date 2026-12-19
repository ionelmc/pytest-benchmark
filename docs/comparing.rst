Comparing past runs
===================

Before comparing different runs it's ideal to make your tests as consistent as possible, see :doc:`faq` for more details.

`pytest-benchmark` has support for storing stats and data for the previous runs.

To store a run just add ``--benchmark-autosave`` or ``--benchmark-save=some-name`` to your pytest arguments. All the files are
saved in a path like ``.benchmarks/Linux-CPython-3.4-64bit``.

* ``--benchmark-autosave`` saves a file like ``0001_c9cca5de6a4c7eb2_20150815_215724.json`` where:

  * ``0001`` is an automatically incremented id, much like how django migrations have a number.
  * ``c9cca5de6a4c7eb2`` is the commit id (if you use Git or Mercurial)
  * ``20150815_215724`` is the current time

  You should add ``--benchmark-autosave`` to ``addopts`` in you pytest configuration so you dont have to specify it all
  the time.

* ``--benchmark-save=foobar`` works similarly, but saves a file like ``0001_foobar.json``. It's there in case you want to
  give specific name to the run.

After you have saved your first run you can compare against it with ``--benchmark-compare=0001``. You will get an additional
row for each test in the result table, showing the differences.

You can also make the suite fail with ``--benchmark-compare-fail=<stat>:<num>%`` or ``--benchmark-compare-fail=<stat>:<num>``.
Examples:

* ``--benchmark-compare-fail=min:5%`` will make the suite fail if ``Min`` is 5% slower for any test.
* ``--benchmark-compare-fail=mean:0.001`` will make the suite fail if ``Mean`` is 0.001 seconds slower for any test.

Comparing outside of pytest
---------------------------

There is a convenience CLI for listing/comparing past runs: ``pytest-benchmark`` (:ref:`comparison-cli`).

Example::

    pytest-benchmark compare 0001 0002

To fail a CI job when a saved run regresses, pass the baseline first and the candidate second::

    pytest-benchmark compare 0001 0002 --fail=mean:5% --fail=min:0.001

This exits with status 1 if any matching test's mean increases by more than 5% or its minimum
increases by more than 0.001 seconds. Each argument must select one distinct run. Tests are matched
by full name (including parameters) after applying ``-k``. If no tests match across runs, the command
exits with status 2.

Comparing between source files
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

When comparing benchmarks from multiple files (e.g. a ``main`` branch run vs. a feature branch run),
the default output shows all benchmarks in a single flat table.
The ``--between`` flag pivots the table so that each row is a unique benchmark,
with columns showing the metric value from each source file and the relative change.
It takes a comma-separated list of metrics to compare::

    pytest-benchmark compare --between=min 0001 0002

Example output::

    ----------------------------- benchmark: 9 tests, 2 sources ------------------------------
    Name (time in ns)                      0001_f41c0c7 Min  0002_8e68892 Min             ΔMin
    ------------------------------------------------------------------------------------------
    test_getattr_thread_critical                   790.9257          245.7993           -68.9%
    test_setattr_thread_critical                   899.9952          254.1521           -71.8%
    ...

The first source is the reference (shown in cyan on the terminal).
Each subsequent source is followed by a ``Δ`` column showing the percentage change.

You can compare multiple metrics and control the sort order with ``--sort``::

    pytest-benchmark compare --between=min,mean --sort=mean 0001 0002

Plotting
--------

.. note::

    To use plotting you need to ``pip install pygal pygaljs`` or ``pip install pytest-benchmark[histogram]``.


You can also get a nice plot with ``--benchmark-histogram``. The result is a modified Tukey box and whisker plot where the
outliers (the small bullets) are ``Min`` and ``Max``. Note that if you do not supply a name for the plot it is recommended
that ``--benchmark-histogram`` is the last option passed.

Example output:

.. image:: screenshot-histogram.png
