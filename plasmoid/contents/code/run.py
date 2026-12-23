#!/usr/bin/env python3
"""Entry point of MeteoMosaic. The code is a package, so Python can cache its compiled form."""
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))  # realpath: may be started through a symlink
sys.path.append(HERE)  # appended last so that files next to the script cannot shadow Python modules

if not os.access(os.path.join(HERE, "meteomosaic"), os.W_OK):  # system-wide installation: keep compiled files in the cache
    sys.pycache_prefix = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "meteomosaic", "pycache")

from meteomosaic.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
