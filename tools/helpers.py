"""
helpers.py - small helper shared by the text tools.
"""

from core.schemas import get_structured


def ask(model_class, system, user, provider, task, check=None, **params):
    """Small helper: build the 2 messages and call get_structured()."""
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    return get_structured(model_class, messages, provider=provider, task=task, check=check, **params)
