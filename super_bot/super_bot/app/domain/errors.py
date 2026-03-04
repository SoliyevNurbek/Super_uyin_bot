class DomainError(Exception):
    pass

class NotEnoughBalance(DomainError):
    pass

class NotAllowed(DomainError):
    pass
