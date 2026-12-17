"""Resolve engine-owned media components without external files or imports."""
from dataclasses import dataclass
from importlib import import_module
from functools import lru_cache
import hashlib
@dataclass(frozen=True)
class MediaImplementation:
    marks: object
    pigments: object
    geometry: object
@lru_cache(maxsize=64)
def resolve(name):
    if not name.isidentifier():raise ValueError('Invalid implementation ID')
    prefix='artstyle.media.'+name
    return MediaImplementation(*(import_module(prefix+'.'+part) for part in ('marks','pigments','geometry')))
def stroke_seed(seed,identity):
    return int.from_bytes(hashlib.sha256(f'{seed}:{identity}'.encode()).digest()[:8],'big')
