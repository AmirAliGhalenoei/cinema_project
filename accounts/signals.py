from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken

@receiver(post_save, sender=User)
def create_token(sender, instance, created, **kwargs):
    if created:
        RefreshToken.for_user(instance)


