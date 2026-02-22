import requests
from django.conf import settings

def _headers():
    return {"X-Auth": f"{settings.PAYME['MERCHANT_ID']}:{settings.PAYME['SECRET_KEY']}"}

def _rpc(method, params):
    payload = {"id": 1, "method": method, "params": params}
    r = requests.post(settings.PAYME["BASE_URL"], json=payload, headers=_headers(), timeout=12)
    r.raise_for_status()
    return r.json()

def create_receipt_and_paylink(amount_uzs: int, account: dict, return_url: str):
    rid = _rpc("receipts.create", {"amount": amount_uzs*100, "account": account})["result"]["receipt"]["_id"]
    pay = _rpc("receipts.pay", {"id": rid, "method": "bank_card", "redirect_url": return_url})
    return rid, pay["result"].get("pay_url")
