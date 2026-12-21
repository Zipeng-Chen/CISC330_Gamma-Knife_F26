"""Recompute all candidate plans, the final field and figures."""
from .analysis import run
from .plots import draw

if __name__ == "__main__":
    draw(*run())