import sys

from ledger.constants.errors import (
    AccountAlreadyExistsError,
    AccountNotFoundError,
    AmountIsLessThanZeroError,
    AmountMoreThanTheBalanceError,
    NotValidAmountError,
)
from ledger.services import AccountService, TransactionService


def run_app():
    db = {}
    ac_service = AccountService(db=db)
    tr_service = TransactionService(db=db)

    while True:
        _execute_runtime(db, ac_service, tr_service)


def _execute_runtime(db, ac_service: AccountService, tr_service: TransactionService):
    print("\n")
    print("Allowed Commands:")
    print("1 for Create Account")
    print("2 for Deposit Money")
    print("3 for Withdrawal Money")
    print("4 for Get Current Balance")
    print("5 for Get Account Transaction List")
    print("6 for Exit")

    command_choice = int(input("Choose Command... "))

    match command_choice:
        case 1:
            _create_account(ac_service)
        case 2:
            _deposit_money(db, tr_service)
        case 3:
            _withdraw_money(db, tr_service)
        case 4:
            _show_balance(db, ac_service)
        case 5:
            _show_transactions(db, ac_service)
        case 6:
            print("Exiting the program")
            sys.exit(0)
        case _:
            print("Command not Implemented")


def _create_account(ac_service: AccountService):
    account_id = input("Enter an Account ID you want to create an Account with... ")
    try:
        account = ac_service.create_account(account_id=account_id)
    except AccountAlreadyExistsError as exc:
        print(exc)
        return

    print(f"Account with {account.account_id} has been successfully created")


def _deposit_money(db, tr_service: TransactionService):
    print(f"Account IDS: {list(db.keys())}")
    account_id = input(
        "Enter an Account ID from you want to deposit money to from a list above... "
    )
    amount = _read_amount("Enter the amount you would like to deposit... ")

    try:
        transaction = tr_service.deposit(account_id=account_id, amount=amount)
    except (AccountNotFoundError, NotValidAmountError, AmountIsLessThanZeroError) as exc:
        print(exc)
        return

    print(
        f"{transaction.amount} USD has been successfully deposited to the account "
        f"{account_id}; current account balance: {db[account_id].balance}"
    )


def _withdraw_money(db, tr_service: TransactionService):
    print(f"Account IDS: {list(db.keys())}")
    account_id = input("Enter an Account ID from you want to withdrawal money from... ")
    amount = _read_amount("Enter the amount you would like to withdrawal... ")

    try:
        transaction = tr_service.withdraw(account_id=account_id, amount=amount)
    except (
        AccountNotFoundError,
        NotValidAmountError,
        AmountMoreThanTheBalanceError,
        AmountIsLessThanZeroError,
    ) as exc:
        print(exc)
        return

    print(
        f"{transaction.amount} USD has been successfully withdrawn from the account "
        f"{account_id}; current account balance: {db[account_id].balance}"
    )


def _show_balance(db, ac_service: AccountService):
    print(f"Account IDS: {list(db.keys())}")
    account_id = input(
        "Enter an Account ID of which you would like to view the current balance... "
    )
    try:
        balance = ac_service.get_current_balance(account_id=account_id)
    except AccountNotFoundError as exc:
        print(exc)
        return

    print(f"Current account {account_id} balance: {balance}")


def _show_transactions(db, ac_service: AccountService):
    print(f"Account IDS: {list(db.keys())}")
    account_id = input(
        "Enter an Account ID from which you want to see transactions... "
    )
    try:
        transactions = ac_service.get_transaction_list(account_id=account_id)
    except AccountNotFoundError as exc:
        print(exc)
        return

    print(transactions)


def _read_amount(prompt: str):
    raw = input(prompt)
    try:
        return int(raw)
    except ValueError:
        return raw


if __name__ == "__main__":
    run_app()
