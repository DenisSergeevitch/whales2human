"""Fixed interface check, not a fitted model: shrink phase halfway to 0.5."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from benchmark import History


def predict(history: 'History') -> float:
    return 0.5 * (history.f + 0.5)
