"""
gunicorn settings for the LinkState web dashboard (linkstate-web.service).

The listen address comes from controller.web_listen in config/config.yaml:
"all" serves plain HTTP on 0.0.0.0:8080, "localhost" on 127.0.0.1:8080 only,
so the network reaches the dashboard through nginx's HTTPS alone. The setting
takes effect when the service restarts.

A --bind on gunicorn's command line overrides the bind below. Service files
from earlier releases pass --bind 0.0.0.0:8080, so the setting only works
once `sudo ./install.sh --upgrade` installs the new one. when_ready() reports
the address actually in use to the app, so the dashboard can say so.
"""

import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

try:
    from core.config_loader import web_bind_address
    bind = [web_bind_address(os.path.join(APP_DIR, "config", "config.yaml"))]
except ImportError:
    # Code rolled back to a release without web_listen: rollbacks don't
    # delete this file, so it can outlive the code it was written for.
    bind = ["0.0.0.0:8080"]
worker_class = "gevent"
workers = 1
timeout = 300


def when_ready(server):
    # Runs in the master once the sockets are open and before any worker is
    # forked, so every worker inherits this.
    hosts = []
    for listener in server.LISTENERS:
        try:
            hosts.append(str(listener.sock.getsockname()[0]))
        except Exception:
            hosts.append(str(listener))
    os.environ["LINKSTATE_WEB_BIND"] = ",".join(hosts)
