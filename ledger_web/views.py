from django.shortcuts import render
from django.http import HttpResponse
from contextlib import closing
from demo import LedgerError, connect, get_balance_in, history_in



# Create your views here.
def home(request):
    account = request.GET.get('account') or None
    if account:
        try:
            get_balance_in(connect(), account)  # Check if the account exists
        except LedgerError:
            return HttpResponse(f"Account {account} does not exist")
        balance = get_balance_in(connect(), account)
        return HttpResponse(f"{account} balance is {balance}")
