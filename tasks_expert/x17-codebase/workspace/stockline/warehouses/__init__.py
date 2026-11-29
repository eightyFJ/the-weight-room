"""Warehouse profiles."""
import importlib

CODES = ['rtm', 'nj1', 'bom', 'lhr', 'lej', 'atl', 'maa', 'man', 'lys', 'dfw', 'ord', 'del', 'edi', 'ham', 'mad', 'phx']


def get(code):
    return importlib.import_module(f"{__name__}.{code.lower()}")
