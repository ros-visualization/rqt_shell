# Copyright (c) 2012, Dorian Scholz
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
#   * Redistributions of source code must retain the above copyright
#     notice, this list of conditions and the following disclaimer.
#   * Redistributions in binary form must reproduce the above
#     copyright notice, this list of conditions and the following
#     disclaimer in the documentation and/or other materials provided
#     with the distribution.
#   * Neither the name of the Willow Garage, Inc. nor the names of its
#     contributors may be used to endorse or promote products derived
#     from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

import os
import shutil
import signal

from python_qt_binding.QtCore import QProcess, QProcessEnvironment, Qt
from python_qt_binding.QtGui import QTextCursor

from qt_gui_py_common.console_text_edit import ConsoleTextEdit


class ShellTextEdit(ConsoleTextEdit):
    """
    Run each command in a new /bin/sh, without blocking the window.

    The output is shown while the command runs. The prompt comes back when it ends.
    Ctrl+C stops the command. The command has no input: it reads an empty standard input.
    """

    def __init__(self, parent=None, script_path=None):
        super().__init__(parent)
        self._process = None
        self._add_prompt()

    def _exec_code(self, code):
        self._process = QProcess(self)
        # Python commands, like ros2, would only print their output when it is full
        environment = QProcessEnvironment.systemEnvironment()
        environment.insert('PYTHONUNBUFFERED', '1')
        self._process.setProcessEnvironment(environment)
        self._process.readyReadStandardOutput.connect(self._read_stdout)
        self._process.readyReadStandardError.connect(self._read_stderr)
        self._process.finished.connect(self._on_finished)
        self._process.errorOccurred.connect(self._on_error)
        # With setsid, the command has its own process group: Ctrl+C stops all its processes
        self._setsid = shutil.which('setsid')
        if self._setsid:
            self._process.start(self._setsid, ['/bin/sh', '-c', code])
        else:
            self._process.start('/bin/sh', ['-c', code])
        self._process.closeWriteChannel()

    def _is_running(self):
        return self._process is not None

    def _write(self, writer, data):
        # The output goes at the end, wherever the user clicked
        self.moveCursor(QTextCursor.MoveOperation.End)
        writer.write(bytes(data).decode('utf-8', 'replace'))

    def _read_stdout(self):
        self._write(self._stdout, self._process.readAllStandardOutput())

    def _read_stderr(self):
        self._write(self._stderr, self._process.readAllStandardError())

    def _on_finished(self, *args):
        self._read_stdout()
        self._read_stderr()
        self._process = None
        self.moveCursor(QTextCursor.MoveOperation.End)
        super()._add_prompt()

    def _on_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self._write(self._stderr, f'Failed to start: {self._process.errorString()}\n'.encode())
            self._on_finished()

    def _add_prompt(self):
        # ConsoleTextEdit adds the prompt when _exec_code returns: wait for the end of the command
        if not self._is_running():
            super()._add_prompt()

    def keyPressEvent(self, event):
        if self._is_running():
            # Ctrl+C stops the command, like in a terminal. The other keys wait for its end.
            if (event.key() == Qt.Key.Key_C and
                    event.modifiers() == Qt.KeyboardModifier.ControlModifier):
                self._interrupt()
            return
        super().keyPressEvent(event)

    def _interrupt(self):
        pid = self._process.processId()
        if pid <= 0:
            return
        try:
            if self._setsid:
                os.killpg(pid, signal.SIGINT)
            else:
                os.kill(pid, signal.SIGINT)
        except ProcessLookupError:
            pass

    def shutdown(self):
        if self._is_running():
            self._process.kill()
            self._process.waitForFinished()
