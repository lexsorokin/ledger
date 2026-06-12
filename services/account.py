from dataclasses import dataclass

from ledger.constants.errors import AccountAlreadyExistsError, AccountNotFoundError

from ledger.services.core import GetAccountMixin

from threading import RLock


@dataclass
class Account:
    account_id: str
    balance: int
    transactions: dict

@dataclass
class AccountService(GetAccountMixin):
    db: dict
    _lock = RLock()


    def create_account(self, account_id: str):
        with self._lock: 
            self._can_create_new_account(account_id=account_id)
            new_account = Account(account_id=account_id, balance=0, transactions={})
            self.db[account_id] = new_account
            return new_account

    def get_current_balance(self, account_id: str):
        account = self._get_account(account_id=account_id)
        return account.balance

    def get_transaction_list(self, account_id):
        account = self._get_account(account_id=account_id)
        return list(account.transactions.values())

    def _can_create_new_account(self, account_id: str):
        if account_id in self.db:
            raise AccountAlreadyExistsError(account_id)
