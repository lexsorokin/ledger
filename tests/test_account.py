from concurrent.futures import ThreadPoolExecutor

import pytest

from ledger.constants.errors import AccountAlreadyExistsError, AccountNotFoundError
from ledger.services.account import Account, AccountService


def test_create():
    db = {}
    service = AccountService(db=db)

    account = service.create_account(account_id="A100")

    assert account == Account(account_id="A100", balance=0, transactions={})
    assert "A100" in db
    assert db["A100"] == Account(account_id="A100", balance=0, transactions={})


def test_create_dup():
    db = {"A100": Account(account_id="A100", balance=0, transactions={})}
    service = AccountService(db=db)

    with pytest.raises(AccountAlreadyExistsError):
        service.create_account(account_id="A100")


def test_balance():
    db = {"A100": Account(account_id="A100", balance=125, transactions={})}
    service = AccountService(db=db)

    balance = service.get_current_balance(account_id="A100")

    assert balance == 125


def test_balance_missing():
    service = AccountService(db={})

    with pytest.raises(AccountNotFoundError):
        service.get_current_balance(account_id="A100")


def test_create_many():
    db = {}
    service = AccountService(db=db)

    def create_one():
        try:
            service.create_account(account_id="A100")
            return True
        except AccountAlreadyExistsError:
            return False

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda _: create_one(), range(20)))

    assert sum(results) == 1
    assert db["A100"] == Account(account_id="A100", balance=0, transactions={})
