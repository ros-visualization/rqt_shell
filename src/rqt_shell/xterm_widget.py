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
import shlex
import tempfile

from python_qt_binding.QtCore import QProcess, QTimer, qWarning, Signal
from python_qt_binding.QtGui import QGuiApplication, QWindow
from python_qt_binding.QtWidgets import QApplication, QVBoxLayout, QWidget


class XTermWidget(QWidget):
    """
    An xterm embedded in the window, on X11.

    xterm writes the id of its window to a file, then the window is embedded
    with QWidget.createWindowContainer(), which also resizes it with the widget.
    """

    xterm_cmd = '/usr/bin/xterm'
    close_signal = Signal()

    def __init__(self, parent=None, script_path=None):
        super().__init__(parent)
        self.setObjectName('XTermWidget')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        fd, self._window_id_file = tempfile.mkstemp(prefix='rqt_shell_xterm_')
        os.close(fd)
        os.unlink(self._window_id_file)

        # The shell of the user, after the init script if there is one
        shell = 'exec "${SHELL:-/bin/sh}"'
        if script_path:
            shell = f'. {shlex.quote(os.path.abspath(script_path))}; {shell}'
        command = (f'echo "$WINDOWID" > {shlex.quote(self._window_id_file)}; '
                   f'exec "${{SHELL:-/bin/sh}}" -c {shlex.quote(shell)}')

        self._process = QProcess(self)
        self._process.finished.connect(self.close_signal)
        self._process.start(self.xterm_cmd, ['-e', '/bin/sh', '-c', command])
        if not self._process.waitForStarted():
            qWarning(f"failed to execute '{self.xterm_cmd}'")
            return

        self._attempts_left = 50
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._embed_xterm)
        self._timer.start(100)

    def _embed_xterm(self):
        try:
            with open(self._window_id_file) as f:
                window_id = int(f.read())
        except (OSError, ValueError):
            self._attempts_left -= 1
            if self._attempts_left <= 0:
                self._timer.stop()
                qWarning('xterm did not start')
            return
        self._timer.stop()
        os.unlink(self._window_id_file)
        container = QWidget.createWindowContainer(QWindow.fromWinId(window_id), self)
        self.layout().addWidget(container)
        container.setFocus()

    def shutdown(self):
        self._process.kill()
        self._process.waitForFinished()


def is_xterm_available():
    # Embedding a window from another process only works on X11
    return (os.path.isfile(XTermWidget.xterm_cmd) and
            QGuiApplication.platformName() == 'xcb')


if __name__ == '__main__':
    app = QApplication([])
    xt = XTermWidget()
    xt.show()
    app.exec()
