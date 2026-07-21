from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import validate_integer, validate_email
from django.core.exceptions import ValidationError
import re
# Create your models here.


def validate_iranian_phone(value):
    pattern = r"^09[0-9]{9}$"
    if re.match(pattern, value):
        return value
    raise ValidationError("شماره تلفن نامعتبر است")

class User(AbstractUser):
    first_name = None
    last_name = None

    phone = models.CharField(max_length=100, unique=True, validators=[validate_iranian_phone])
    email = models.EmailField(max_length=100, unique=True, validators=[validate_email], null=True, blank=True)
    username = models.CharField(max_length=255, unique=True)
    email_verify = models.BooleanField(default=False)

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["username", "email"]

    def __str__(self):
        return self.username
    
    class Meta:
        verbose_name = "کاربران"
        verbose_name_plural = "کاربران"

