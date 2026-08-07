from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Document:
    title: str = "Untitled"
    pages: list[str] = field(default_factory=lambda: ["page-1"])
