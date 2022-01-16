from pathlib import Path
from re import A
from pydocspec import introspectbuilder, specfactory
from . import tree_repr

factory = specfactory.Factory.default()
testpackages = Path(__file__).parent / 'testpackages'

def test_introspec_functions_classes_submodules() -> None:
    root = factory.TreeRoot()
    builder = introspectbuilder.IntrospectionBuilder(root)
    mod = builder.introspectModule(
        testpackages / 'introspec_regular_python' / '__init__.py', 
        'introspec_regular_python', 
        None)
    treerepr = tree_repr(mod)
    assert "Module 'introspec_regular_python' at l.0, is_package: True" in treerepr, treerepr
    assert "Class 'MyClass'" in treerepr, treerepr
    assert "Function 'load'" in treerepr, treerepr
    assert "Function 'dump'" in treerepr, treerepr
    assert "Function 'my_utility_func'" in treerepr, treerepr

    assert str(root.all_objects['introspec_regular_python.my_utility_func'].signature()) == '(a, b)' # missing: -> float'