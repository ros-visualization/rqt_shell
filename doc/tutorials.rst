Tutorial
========

This tutorial inspects and changes a running node from ``rqt_shell``: the ``talker`` of ``demo_nodes_cpp``.

.. code-block:: console

   $ sudo apt install ros-rolling-rqt-shell ros-rolling-demo-nodes-cpp

Open a new terminal for each command that keeps running, and source ROS 2 in each one.

1. Start a talker and rqt_shell
-------------------------------

.. code-block:: console

   $ ros2 run demo_nodes_cpp talker

.. code-block:: console

   $ ros2 run rqt_shell rqt_shell

The window shows a ``$`` prompt. Click in it to type.

2. Inspect the talker
---------------------

Type each command and press ``Enter``. The output appears when the command ends:

.. code-block:: console

   $ ros2 node list
   /talker
   $ ros2 topic info /chatter
   Type: example_interfaces/msg/String
   Publisher count: 1
   Subscription count: 0
   $ ros2 topic echo --once /chatter
   data: 'Hello World: 21'
   ---

``ros2 topic hz`` never ends on its own: the window would freeze. Stop it after 3 seconds with ``timeout``:

.. code-block:: console

   $ timeout -s INT 3 ros2 topic hz /chatter
   average rate: 1.000
           min: 1.000s max: 1.000s std dev: 0.00000s window: 1

.. image:: images/rqt_shell.png
   :alt: rqt_shell with the output of these commands
   :width: 600

3. Change a parameter
---------------------

Read the parameter ``use_sim_time`` of the talker:

.. code-block:: console

   $ ros2 param get /talker use_sim_time
   Boolean value is: False

Set it, on two lines: end the first line with ``\``, and press ``Enter`` on the empty line to run the command.

.. code-block:: console

   $ ros2 param set /talker \
         use_sim_time true

   Set parameter successful
   $ ros2 param get /talker use_sim_time
   Boolean value is: True

Press ``Up`` to recall the previous commands: the ``ros2 param set`` command comes back as one line,
``ros2 param set /talker use_sim_time true``.

.. image:: images/tutorial.png
   :alt: rqt_shell with the output of the steps 2 and 3
   :width: 600

4. Each command is a new shell
------------------------------

.. code-block:: console

   $ echo $0; [[ 1 == 1 ]] && echo bash
   /bin/sh
   /bin/sh: 1: [[: not found
   $ cd /tmp
   $ pwd
   /home/user

Each command runs in a new ``/bin/sh``, in the directory where ``rqt_shell`` started: ``cd`` didn't last, and ``bash`` syntax doesn't work.
Chain the commands, and use ``bash -c`` for ``bash`` syntax:

.. code-block:: console

   $ cd /tmp && pwd
   /tmp
   $ bash -c '[[ 1 == 1 ]] && echo bash works'
   bash works

Close ``rqt_shell``, and stop the talker with ``Ctrl+C``.
