import sys

from .cli import main

try:
    sys.exit(main())
except BrokenPipeError:      # e.g. `be words | head`
    sys.exit(0)
