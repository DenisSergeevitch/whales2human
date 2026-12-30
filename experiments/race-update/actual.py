"""Recorded pairs. Run from repository root with the pinned input paths."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Panel, setup
from probes import synthetic, observed

if __name__ == '__main__':
    args = setup()
    synthetic()
    for name in ('original', 'both', 's01-time'):
        with TemporaryDirectory() as tmp:
            panel = Panel(args, Path(tmp), name)
            observed(panel, panel.clocks())
