"""Compatibility shim for scripts and notebooks using the root module."""

from backend.app import strategy_optimizer as _implementation


__all__ = _implementation.__all__
globals().update({name: getattr(_implementation, name) for name in __all__})


def __getattr__(name: str):
    return getattr(_implementation, name)
