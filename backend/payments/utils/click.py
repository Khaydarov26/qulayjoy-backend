import hashlib
from django.conf import settings

def sign_prepare(click_trans_id, service_id, merchant_trans_id, amount, action, sign_time):
    raw = f"{click_trans_id}{service_id}{settings.CLICK['SECRET_KEY']}{merchant_trans_id}{amount}{action}{sign_time}"
    return hashlib.md5(raw.encode()).hexdigest()

def sign_complete(click_trans_id, service_id, merchant_trans_id, merchant_prepare_id, amount, action, sign_time):
    raw = f"{click_trans_id}{service_id}{settings.CLICK['SECRET_KEY']}{merchant_trans_id}{merchant_prepare_id}{amount}{action}{sign_time}"
    return hashlib.md5(raw.encode()).hexdigest()
