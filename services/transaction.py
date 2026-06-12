import uuid
from dataclasses import dataclass
from enum import IntEnum

from ledger.constants.errors import (
    AmountIsLessThanZeroError,
    AmountMoreThanTheBalanceError,
    NotValidAmountError,
)

from ledger.services.account import Account
from ledger.services.core import GetAccountMixin
from threading import RLock


class TransactionType(IntEnum):
    DEPOSIT = 0
    WITHDRAWAL = 1


@dataclass
class Transaction:
    id: str
    type: TransactionType
    amount: int


@dataclass
class TransactionService(GetAccountMixin):
    db: dict
    _lock = RLock()

    def deposit(self, account_id: str, amount: int):
        with self._lock:
            account = self._get_account(account_id=account_id)
            amount = self._validate_amount(amount=amount)
            transaction = Transaction(
                id=str(uuid.uuid4()),
                type=TransactionType.DEPOSIT,
                amount=amount,
            )

            account.transactions[transaction.id] = transaction
            account.balance += amount
            return transaction

    def withdraw(self, account_id: str, amount: int):
        with self._lock:
            account = self._get_account(account_id=account_id)
            amount = self._validate_amount(amount=amount, account=account)
            transaction = Transaction(
                id=str(uuid.uuid4()),
                type=TransactionType.WITHDRAWAL,
                amount=amount,
            )

            account.transactions[transaction.id] = transaction
            account.balance -= amount
            return transaction
    
    def transfer(self, account_from_id: str, account_to_id: str, amount: int): 
        with self._lock: 
            account_from = self._get_account(account_id=account_from_id)
            account_to = self._get_account(account_id=account_to_id)
            amount = self._validate_amount(amount=amount, account=account_from)

            transaction_from = Transaction(
                id=str(uuid.uuid4()),
                type=TransactionType.WITHDRAWAL,
                amount=amount,
            )
            transaction_to = Transaction(
                id=str(uuid.uuid4()),
                type=TransactionType.DEPOSIT,
                amount=amount,
            )
            
            account_from.transactions[transaction_from.id] = transaction_from
            account_to.transactions[transaction_to.id] = transaction_to

            account_from.balance -= amount
            account_to.balance += amount
        
            return transaction_to, transaction_from

    def _validate_amount(self, amount: int, account: Account | None = None):
        if type(amount) is not int:
            raise NotValidAmountError(amount)

        if amount <= 0:
            raise AmountIsLessThanZeroError(amount)

        if account is not None and amount > account.balance:
            raise AmountMoreThanTheBalanceError(amount, account.balance)

        return amount
    
