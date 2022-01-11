"""
Convert L{pydocspec} objects into the L{Documentable} world.

- Parses all docstrings, types, etc
"""
import pydocspec
from pydoctor import viewmodel

def spec2viewmodel(root: pydocspec.ApiObjectsRoot) -> viewmodel.System:
    ...