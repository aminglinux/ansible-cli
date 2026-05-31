"""
命令模块包
"""

from .inventory import inventory
from .hosts import hosts
from .ping import ping
from .adhoc import adhoc
from .playbook import playbook
from .version import version

__all__ = [
    "inventory",
    "hosts",
    "ping",
    "adhoc",
    "playbook",
    "version",
]