from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    # get_or_create: не падає, якщо у старого користувача ще немає профілю
    # (раніше instance.profile.save() кидав RelatedObjectDoesNotExist
    # при кожному збереженні користувача, зокрема під час логіну)
    Profile.objects.get_or_create(user=instance)
