"""Export a prototype as editable Python, preserving functions and parameters."""

import inspect
import symtable
from pathlib import Path
from pprint import pformat

from prototypes import NATIVE, REGISTRY, build, resolve


def _dependencies(table):
    # Nested helpers and comprehensions can use globals absent from the outer code.
    for symbol in table.get_symbols():
        if symbol.is_global() and symbol.is_referenced():
            yield symbol.get_name()
    for child in table.get_children():
        yield from _dependencies(child)


def encode(key, colors=None, **params):
    key = resolve(key)
    fn = REGISTRY[key]
    imports = set()
    bindings = {}
    functions = []
    seen = set()

    def collect(func):
        if func in seen:
            return
        seen.add(func)
        source = inspect.getsource(func).rstrip()
        table = symtable.symtable(source, func.__name__, "exec")
        for name in sorted(set(_dependencies(table)) & func.__globals__.keys()):
            obj = func.__globals__[name]
            if inspect.isfunction(obj):
                collect(obj)
            elif inspect.ismodule(obj):
                alias = "" if name == obj.__name__ else f" as {name}"
                imports.add(f"import {obj.__name__}{alias}")
            elif inspect.isbuiltin(obj):
                imports.add(f"from {obj.__module__} import {obj.__name__}")
            else:
                bindings[name] = obj
        functions.append(source)

    collect(fn)
    palette = {**NATIVE[fn], **(colors or {})}
    header = [*sorted(imports), "", f"ID = {key!r}", f"COLORS = {pformat(palette)}"]
    header.extend(f"{name} = {value!r}" for name, value in bindings.items())
    args = "".join(f", {k}={v!r}" for k, v in params.items())
    entry = f"def draw(d):\n    {fn.__name__}(d{args})"
    return "\n\n\n".join(["\n".join(header).strip(), *functions, entry]) + "\n"


def export(key, dest, **params):
    """Write the drawing once, without rasterizing or replaying it."""
    dest = Path(dest)
    if dest.suffix != ".py":
        raise ValueError("Choose a .py destination")
    doc = build(key, **params)
    source = encode(key, **params)
    with dest.open("x", encoding="utf8", newline="\n") as stream:
        stream.write(source)
    return doc
