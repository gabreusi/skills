"""Stable, research-linked diagnostics shared by the CLI and library."""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Diagnostic:
    id: str
    message: str
    severity: str = "ERROR"
    x: int = 0
    y: int = 0
    frame: int = 0
    justification: str = ""

    def as_dict(self):
        return asdict(self)


class SpecError(ValueError):
    def __init__(self, message, rule="VAL-13", x=0, y=0, frame=0):
        self.diagnostic = Diagnostic(rule, message, x=x, y=y, frame=frame)
        super().__init__(message)


def blocked(diagnostics, delivery=True):
    return any(d.severity == "ERROR" or (delivery and not d.justification)
               for d in diagnostics)
