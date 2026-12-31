# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
local_server.py — a small server for one computer, that is there at once.

    LocalServer(("127.0.0.1", 0), Handler)

Python's own small server does two things that a page on a person's own
computer is better without.

  It asks the network what this computer is called, before it answers
  anybody, and nothing here uses the name. On a Mac with nobody to answer
  that question the window stayed empty for half a minute after a
  double-click (D227).

  It sets an option that on a Mac and on Linux lets a program start again on
  the port it has just left. On Windows the same option lets a second
  program take a port that is in use, and be handed what was meant for the
  first. Windows has another that keeps the port to one program, and there
  that one is used.
"""
from __future__ import annotations

import http.server
import socket
import socketserver

KEEP_IT_OURS = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)          # Windows has it, and nothing else does


class LocalServer(http.server.ThreadingHTTPServer):
    """`http.server`'s own, with those two things put right."""
    daemon_threads = True
    allow_reuse_address = KEEP_IT_OURS is None

    def server_bind(self):
        if KEEP_IT_OURS is not None:
            self.socket.setsockopt(socket.SOL_SOCKET, KEEP_IT_OURS, 1)
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]
