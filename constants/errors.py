class AccountNotFoundError(Exception):
    def __init__(self, account_id: str):
        super().__init__(f"An account with {account_id} does not exist")


class AccountAlreadyExistsError(Exception):
    def __init__(self, account_id: str):
        super().__init__(f"An account with {account_id} already exists")


class NotValidAmountError(Exception):
    def __init__(self, amount):
        super().__init__(f"Amount {amount} should be an integer")


class AmountMoreThanTheBalanceError(Exception):
    def __init__(self, amount, balance):
        super().__init__(
            f"Amount {amount} should not be more than the accounts balance {balance}"
        )


class AmountIsLessThanZeroError(Exception):
    def __init__(self, amount):
        super().__init__(f"Amount {amount} should be more than zero")
