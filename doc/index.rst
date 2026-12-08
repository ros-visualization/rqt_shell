rqt_shell
=========

``rqt_shell`` runs shell commands inside a window, and shows their output.
It is an `rqt <https://docs.ros.org/en/rolling/p/rqt/>`_ plugin: it runs in its own window, or inside ``rqt`` next to other plugins,
like ``rqt_graph`` or ``rqt_plot``, so commands like ``ros2 topic info`` can be run without leaving ``rqt``.

.. code-block:: console

   $ sudo apt install ros-rolling-rqt-shell
   $ ros2 run rqt_shell rqt_shell

.. image:: images/rqt_shell.png
   :alt: rqt_shell running ros2 node list, ros2 topic info and ros2 topic echo --once
   :width: 600

Follow :doc:`tutorials` to inspect a running node from ``rqt_shell`` step by step.

.. toctree::
   :maxdepth: 2

   self
   tutorials
   Package information </standards>

1. Running it
-------------

* ``ros2 run rqt_shell rqt_shell`` opens ``rqt_shell`` in its own window.
* ``rqt -s rqt_shell`` does the same, from ``rqt``.
* ``rqt`` opens ``rqt``: add ``rqt_shell`` from ``Plugins > Miscellaneous Tools > Shell``.
  Several shells can be open at the same time.

The commands run with the environment of the terminal that started ``rqt_shell``:
source ROS 2, and set ``ROS_DOMAIN_ID`` if needed, before starting it.

``rqt_shell`` is not a ROS node: it doesn't appear in ``ros2 node list``.

2. Running commands
-------------------

Type a command after the ``$`` prompt and press ``Enter``.
When the command ends, its output is shown: the standard output in blue, and the errors in red.

* Each command runs in a new ``/bin/sh``, not in ``bash``, in the directory where ``rqt_shell`` was started.
  So ``cd``, ``export`` and variables don't last to the next command: chain the commands instead, like ``cd /tmp && ls``.
  ``bash`` syntax, like ``[[ ]]`` or ``source``, doesn't work: use ``bash -c '...'``.
* A line that ends with ``\`` continues on the next line. An empty line runs the command.
* ``Up`` and ``Down`` go through the previous commands.

The window waits for each command to end: see :ref:`Known issues`.
Only run commands that end on their own: ``ros2 topic echo --once``, ``ros2 topic info``, ``ros2 param get``...
For commands that never end, like ``ros2 topic hz``, use ``timeout``: ``timeout -s INT 3 ros2 topic hz /chatter``.
``-s INT`` stops them like ``Ctrl+C`` does, without the error that the default signal prints.

3. Shell types
--------------

The gear button in the title bar chooses the type of shell:

.. image:: images/shell_options.png
   :alt: The Shell Options dialog, with XTerm and SpyderShell disabled, and SimpleShell selected

* ``XTerm``: an xterm embedded in the window. It needs Qt 4, and is always disabled today.
* ``SpyderShell``: an interactive shell from ``spyderlib``. It needs Qt 4 and ``spyderlib``, and is always disabled today.
* ``SimpleShell``: the shell described here. It is the only one that works.

The type is saved when ``rqt_shell`` closes, and restored the next time.

4. Command line options
-----------------------

* ``-i SCRIPT``, ``--init-script SCRIPT``: a script to source before starting the shell.
  It is only used by ``XTerm`` and ``SpyderShell``: with ``SimpleShell``, it is ignored (see :ref:`Known issues`).

.. _Known issues:

5. Known issues
---------------

* The whole window freezes while a command runs, and the output is only shown when it ends.
  A command that never ends, like ``ros2 topic echo /chatter``, freezes ``rqt_shell`` until it is closed.
  Commands that wait for input, like ``cat`` without a file, read the standard input of the terminal that started ``rqt_shell``.
* ``XTerm`` and ``SpyderShell`` can't be used: they need Qt 4, even when ``xterm`` is installed.
* ``--init-script`` is ignored with ``SimpleShell``, without a warning.
* ``Ctrl+A`` selects all the text of the window. Typing then replaces the prompt and the previous output,
  and the next command loses its first two characters: ``ros2 node list`` runs ``s2 node list``.
* After a command on several lines, ``Up`` recalls only its last line.
