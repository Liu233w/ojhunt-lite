"""
Input checks for data from outside: CLI arguments, configuration, uploads.
"""


def require(cond: object, msg: str) -> None:
    """Raise ValueError(msg) unless cond is true."""
    if not cond:
        raise ValueError(msg)
