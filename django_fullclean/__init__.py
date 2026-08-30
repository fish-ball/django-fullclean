from contextlib import contextmanager
from threading import local

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db.models.signals import pre_save
from django.dispatch import receiver

import inspect


_state = local()


@contextmanager
def fullclean_disabled():
    """ Context manager to temporarily disable forced full_clean on save. """
    previous = getattr(_state, 'disabled', False)
    _state.disabled = True
    try:
        yield
    finally:
        _state.disabled = previous


@receiver(pre_save)
def pre_save_full_clean_handler(sender, instance, *args, **kwargs):
    """ Force all models to call full_clean before save """
    from django.contrib.sessions.models import Session

    if getattr(_state, 'disabled', False):
        return

    whitelist = getattr(settings, 'FULLCLEAN_WHITELIST', [''])

    allowed_by_whitelist = any([sender.__module__.startswith(s) for s in whitelist])

    if sender != Session and allowed_by_whitelist:
        instance.full_clean()
