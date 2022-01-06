from pydoctor import pydocspec
from pydoctor.pydocspec import visitors

def dump(root:pydocspec.ApiObjectsRoot) -> None:
    for mod in root.root_modules:
        mod.walk(visitors.PrintVisitor())

# pydocspec_processes = {
#     90: dump
# }
