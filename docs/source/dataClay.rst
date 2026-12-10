DataClay
========

DDS optionally supports `DataClay <https://dataclay.bsc.es>`_ as a distributed
storage backend, which is tightly integrated with the PyCOMPSs programming
model.

This approach provides transparent access to persistent, distributed data
while preserving the original application logic. From the user's perspective,
no code refactoring is required, as DataClay is initialized and managed
exclusively by the execution script at runtime. Consequently, DDS applications
can exploit distributed storage features in a fully decoupled and
non-intrusive manner.

Overview
--------

When the ``dataclay`` package is installed, the main DDS classes are turned
into DataClay objects:

- ``dds.api.DDS``: the distributed data set itself.
- ``dds.api.Partitions`` (internal): holds the list of partitions of a data
  set. Its methods — ``map_partition``, ``distribute_partition``,
  ``reduce_multiple``, ``reduce_dicts``, ``map_and_save_text_file``,
  ``map_and_save_pickle``, ... — are DataClay *active methods*
  (``@activemethod``) and PyCOMPSs tasks (``@task``) at the same time, so
  they are executed remotely on the worker node that holds the data.
- ``dds.api.Fragment`` (internal): wraps the data of a single partition. The
  user function of each transformation is serialized (with ``dill`` if
  available, ``pickle`` otherwise) and applied to the fragment inside
  ``Fragment.function``, which also runs as an active method next to the
  data.

The typical life cycle of a DDS application using DataClay is:

1. The master creates a ``DDS`` and loads the data (``load``,
   ``load_files_from_dir``, ...); the resulting partitions are stored as
   persistent DataClay objects (``make_persistent``).
2. Transformations (``map``, ``filter``, ``reduce_by_key``, ...) are lazily
   recorded in the ``DDS`` object.
3. On a terminal operation (``collect``, ``count``, ``sum``, ...), the
   recorded function is sent to the workers, where each partition applies it
   to its ``Fragment`` — moving the computation to the data instead of moving
   the data to the computation.
4. Results are transferred back to the master through the regular PyCOMPSs
   synchronization mechanisms (``compss_wait_on``).

.. code:: text

    +--------------------+
    |       master       |
    |   DDS application  |
    +---------+----------+
              |  make_persistent()
              v
    +-------------------------+
    |  DataClay distributed   |
    |  store (DDS, Partitions |
    |  and Fragment objects)  |
    +-----+----------------+--+
          |                |
          v                v
  +---------------+   +---------------+
  |    worker     |   |    worker     |
  | @task +       |   | @task +       |
  | @activemethod |   | @activemethod |
  +---------------+   +---------------+

Refer to the :doc:`User guide <user_guide>` for general DDS usage, and to the
`DataClay documentation <https://dataclay.readthedocs.io>`_ for details about
DataClay itself.

Requirements
------------

- **PyCOMPSs >= 3.3** — with the ``runcompss`` options ``--storage_impl`` and
  ``--storage_conf`` available.
- **The dataclay Python package** — a recent version including the
  ``dataclay.contrib.pycompss_dummy`` module.
- **The dataClay storage backend for COMPSs** (StorageItf) — built from the
  ``addons/storage`` folder of the
  `dataclay repository <https://github.com/bsc-dom/dataclay>`_ and deployed
  into ``$COMPSS_HOME/Tools/storage/dataclay``.
- **A running dataClay instance** (metadata and backend services) reachable
  from both the master and the worker nodes.

Installation
------------

Clone the repository from https://gitlab.bsc.es/wdc/compss/libraries/dds

If ``dataclay`` is not installed, DDS keeps working as a regular PyCOMPSs
library: the dataClay integration is enabled automatically whenever the
package is importable.

Configuration
-------------

The ``--storage_conf`` option of ``runcompss`` must point to a properties
file that the dataClay storage backend reads to connect to the dataClay
instance (commonly named ``storage_props.cfg``). A template, based on the
``storage_props_example`` file shipped in the ``addons/storage`` folder of the
`dataclay repository <https://github.com/bsc-dom/dataclay>`_, is:

.. code:: properties

    # This file should contain the environment variables that will be used
    # to deploy the dataClay services (metadata, redis, backend), and
    # the dataClay client (dataClay).

    # Set dataclay configuration
    # DATACLAY_LOGLEVEL=DEBUG

    # Admin credentials
    # DATACLAY_USERNAME=admin
    # DATACLAY_PASSWORD=admin
    # DATACLAY_DATASET=admin

    # Client credentials
    # DC_USERNAME=admin
    # DC_PASSWORD=admin
    # DC_DATASET=admin

Where:

- ``DATACLAY_LOGLEVEL``: log level of the dataClay client (optional).
- ``DATACLAY_USERNAME``, ``DATACLAY_PASSWORD``, ``DATACLAY_DATASET``:
  administrative credentials of the dataClay instance.
- ``DC_USERNAME``, ``DC_PASSWORD``, ``DC_DATASET``: credentials used by the
  application (client) to access the dataClay instance.

Usage
-----

To make use of the dataClay storage, add these options to the ``runcompss``
command and call your script with the ``--use_storage`` argument:

.. code:: bash

    runcompss \
        --pythonpath=${FOLDER}/src \
        --storage_impl=dataclay \
        --storage_conf=${FOLDER}/storage_props.cfg \
        ${FOLDER}/<script>.py --use_storage

where ``${FOLDER}`` is the folder containing your application. The relevant
options are:

- ``--storage_impl=dataclay``: selects dataClay as the storage backend of
  the COMPSs runtime.
- ``--storage_conf=<path>``: path to the dataClay storage configuration file
  (see `Configuration`_).
- ``--use_storage``: argument forwarded to your script to enable the usage
  of the storage.

Example
~~~~~~~

The following application performs a simple transformation on a small data
set:

.. code:: python

    from dds import DDS

    if __name__ == "__main__":
        result = (
            DDS()
            .load(range(1, 11), num_of_parts=5)
            .map(lambda x: x * 2)
            .filter(lambda x: x % 3 == 0)
            .collect()
        )
        print(sorted(result))

Save it as ``example.py`` and run it with:

.. code:: bash

    runcompss \
        --storage_impl=dataclay \
        --storage_conf=./storage_props.cfg \
        ./example.py --use_storage

The expected output is:

.. code:: text

    [6, 12, 18]

The ``persistent`` parameter
----------------------------

Several DDS methods accept an optional ``persistent`` argument (``False`` by
default):

.. code:: text

    load, load_file, load_text_file, load_files_from_dir, load_pickle_files,
    union, distinct, count_by_value, collect, partition_by, join,
    combine_by_key, reduce_by_key, count_by_key, sort_by_key, group_by_key

When ``persistent=True``, the partitions of the resulting data set are kept
as persistent DataClay objects, so that intermediate results remain available
in the distributed store instead of being discarded once consumed. This is
mainly useful to preserve — and eventually reuse — the results of expensive
transformations.

Running without PyCOMPSs
------------------------

If the ``pycompss`` module is not available, DDS falls back to the dummy
PyCOMPSs implementations provided by dataClay itself
(``dataclay.contrib.pycompss_dummy``): tasks become plain method calls and
``compss_wait_on`` simply returns its argument, so the application runs
sequentially in a single process.

This mode requires ``dataclay`` to be installed, and it is convenient for
developing and debugging DDS applications (including the dataClay
integration) without a COMPSs runtime — but it provides no parallelism.
