"""Application failures independent of HTTP and provider libraries."""

from enum import Enum


class FailureKind(Enum):
    CONFIGURATION = "configuration"
    GATEWAY = "gateway"
    TIMEOUT = "timeout"


class ModelFailure(Exception):
    def __init__(self, kind: FailureKind, detail: str):
        super().__init__(detail)
        self.kind = kind
        self.detail = detail
