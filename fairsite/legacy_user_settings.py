"""Только для предварительной миграции базы, созданной до ПР14."""

from .settings import *  # noqa: F403,F401

AUTH_USER_MODEL = "auth.User"
