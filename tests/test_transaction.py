from concurrent.futures import ThreadPoolExecutor

import pytest

from ledger.constants.errors import (
    AccountNotFoundError,
    AmountIsLessThanZeroError,
    AmountMoreThanTheBalanceError,
    NotValidAmountError,
)
from ledger.services.account import Account
from ledger.services.transaction import TransactionService, TransactionType


def test_deposit():
    db = {"A100": Account(account_id="A100", balance=10, transactions={})}
    service = TransactionService(db=db)

    tx = service.deposit(account_id="A100", amount=15)

    assert tx.type == TransactionType.DEPOSIT
    assert tx.amount == 15
    assert db["A100"].balance == 25
    assert len(db["A100"].transactions) == 1
    stored = next(iter(db["A100"].transactions.values()))
    assert stored == tx


def test_deposit_missing():
    service = TransactionService(db={})

    with pytest.raises(AccountNotFoundError):
        service.deposit(account_id="A100", amount=15)


def test_deposit_bad():
    db = {"A100": Account(account_id="A100", balance=10, transactions={})}
    service = TransactionService(db=db)

    with pytest.raises(NotValidAmountError):
        service.deposit(account_id="A100", amount="x")


def test_deposit_zero():
    db = {"A100": Account(account_id="A100", balance=10, transactions={})}
    service = TransactionService(db=db)

    with pytest.raises(AmountIsLessThanZeroError):
        service.deposit(account_id="A100", amount=0)


def test_withdraw():
    db = {"A100": Account(account_id="A100", balance=20, transactions={})}
    service = TransactionService(db=db)

    tx = service.withdraw(account_id="A100", amount=5)

    assert tx.type == TransactionType.WITHDRAWAL
    assert tx.amount == 5
    assert db["A100"].balance == 15
    assert len(db["A100"].transactions) == 1
    stored = next(iter(db["A100"].transactions.values()))
    assert stored == tx


def test_withdraw_missing():
    service = TransactionService(db={})

    with pytest.raises(AccountNotFoundError):
        service.withdraw(account_id="A100", amount=5)


def test_withdraw_bad():
    db = {"A100": Account(account_id="A100", balance=20, transactions={})}
    service = TransactionService(db=db)

    with pytest.raises(NotValidAmountError):
        service.withdraw(account_id="A100", amount="x")


def test_withdraw_zero():
    db = {"A100": Account(account_id="A100", balance=20, transactions={})}
    service = TransactionService(db=db)

    with pytest.raises(AmountIsLessThanZeroError):
        service.withdraw(account_id="A100", amount=0)


def test_withdraw_too_much():
    db = {"A100": Account(account_id="A100", balance=20, transactions={})}
    service = TransactionService(db=db)

    with pytest.raises(AmountMoreThanTheBalanceError):
        service.withdraw(account_id="A100", amount=25)


def test_many():
    db = {"A100": Account(account_id="A100", balance=20, transactions={})}
    service = TransactionService(db=db)

    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(lambda _: service.deposit(account_id="A100", amount=1), range(10)))
        list(ex.map(lambda _: service.withdraw(account_id="A100", amount=1), range(10)))

    assert db["A100"].balance == 20
    assert len(db["A100"].transactions) == 20
