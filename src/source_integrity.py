"""Canonical function fingerprints, independent of AST's display formatting."""
import ast
import hashlib
import json


def normalize(node):
    if isinstance(node, ast.AST):
        fields = {name: normalize(value) for name,value in ast.iter_fields(node)
                  if value is not None and value != []}
        return [type(node).__name__, fields]
    if isinstance(node, list):
        return [normalize(item) for item in node]
    return node


def function_digests(source):
    return [hashlib.sha256(json.dumps(normalize(node),sort_keys=True,separators=(',',':')).encode()).hexdigest()
            for node in ast.parse(source).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))]
