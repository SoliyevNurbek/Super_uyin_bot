from enum import Enum

class StrEnum(str, Enum):
    pass

class TxType(StrEnum):
    TOPUP = "TOPUP"
    WITHDRAW = "WITHDRAW"
    BET = "BET"
    WIN = "WIN"
    BONUS = "BONUS"

class TxStatus(StrEnum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

class GameStatus(StrEnum):
    CREATED = "CREATED"
    MATCHED = "MATCHED"
    FINISHED = "FINISHED"
    CANCELLED = "CANCELLED"
