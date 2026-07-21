from django.core.cache import cache
import string
import random


def send_otp(phone, code):
    pass

class OTP:
    @staticmethod
    def generate_code():
        digits = string.digits
        return "".join(random.choice(digits) for _ in range(6))
    
    @staticmethod
    def generate_otp(user):
        code = OTP.generate_code()
        otp = cache.set(f"otp_{user}", code, timeout=120)
        print(f"======================= Otp Code : {code} | Expires in 2 minutes!!! =======================")
        send_otp(user, otp)
        return code

    @staticmethod
    def verify_otp(user, code):
        otp = cache.get(f"otp_{user}")
        if otp and otp == code:
            print("Code Verified")
            cache.delete(otp)
            return True
        else:
            return False

    @staticmethod
    def resent_otp(user):
        otp = cache.get(f"otp_{user}")
        if otp:
            cache.delete(otp)
        OTP.generate_otp(user)
        return "Code sent"


