from ledger.constants.errors import AccountNotFoundError

class GetAccountMixin:
    def _get_account(self, account_id: str):
        account = self.db.get(account_id)
        if account is None:
            raise AccountNotFoundError(account_id)

        return account
