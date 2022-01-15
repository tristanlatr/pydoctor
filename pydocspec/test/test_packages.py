from pathlib import Path
from typing import Callable, Sequence, Type

import pydocspec
from pydocspec import visitors
from . import builderfunc_param, CapSys

testpackages = Path(__file__).parent / 'testpackages'

# TODO: Adjust the rest of the tests once the builder is finished. 

# def test_relative_import() -> None:
#     system = root_from_testpackage("relativeimporttest")
#     cls = system.allobjects['relativeimporttest.mod1.C']
#     assert isinstance(cls, model.Class)
#     assert cls.bases == ['relativeimporttest.mod2.B']

# def test_package_docstring() -> None:
#     system = root_from_testpackage("relativeimporttest")
#     assert system.allobjects['relativeimporttest'].docstring == "DOCSTRING"

# def test_modnamedafterbuiltin() -> None:
#     # well, basically the test is that this doesn't explode:
#     system = root_from_testpackage("modnamedafterbuiltin")
#     # but let's test _something_
#     dict_class = system.allobjects['modnamedafterbuiltin.mod.Dict']
#     assert isinstance(dict_class, model.Class)
#     assert dict_class.baseobjects == [None]

# def test_nestedconfusion() -> None:
#     system = root_from_testpackage("nestedconfusion")
#     A = system.allobjects['nestedconfusion.mod.nestedconfusion.A']
#     assert isinstance(A, model.Class)
#     C = system.allobjects['nestedconfusion.mod.C']
#     assert A.baseobjects[0] is C

# def test_importingfrompackage() -> None:
#     system = root_from_testpackage("importingfrompackage")
#     system.getProcessedModule('importingfrompackage.mod')
#     submod = system.allobjects['importingfrompackage.subpack.submod']
#     assert isinstance(submod, model.Module)
#     assert submod.state is model.ProcessingState.PROCESSED

# def test_allgames() -> None:
#     """
#     Test reparenting of documentables.
#     A name which is defined in module 1, but included in __all__ of module 2
#     that it is imported into, should end up in the documentation of module 2.
#     """

#     system = root_from_testpackage("allgames")
#     mod1 = system.allobjects['allgames.mod1']
#     assert isinstance(mod1, model.Module)
#     mod2 = system.allobjects['allgames.mod2']
#     assert isinstance(mod2, model.Module)
#     # InSourceAll is not moved into mod2, but NotInSourceAll is.
#     assert 'InSourceAll' in mod1.contents
#     assert 'NotInSourceAll' in mod2.contents
#     # Source paths must be unaffected by the move, so that error messages
#     # point to the right source code.
#     moved = mod2.contents['NotInSourceAll']
#     assert isinstance(moved, model.Class)
#     assert moved.source_path is not None
#     assert moved.source_path.parts[-2:] == ('allgames', 'mod1.py')
#     assert moved.parentMod is mod2
#     assert moved.parentMod.source_path is not None
#     assert moved.parentMod.source_path.parts[-2:] == ('allgames', 'mod2.py')

@builderfunc_param
def test_cyclic_imports(builderfunc: Callable[[Sequence[Path]], pydocspec.ApiObjectsRoot]) -> None:
    """
    Test whether names are resolved correctly when we have import cycles.
    The test package contains module 'a' that defines class 'A' and module 'b'
    that defines class 'B'; each module imports the other. Since the test data
    is symmetrical, we will at some point be importing a module that has not
    been fully processed yet, no matter which module gets processed first.
    """

    system = builderfunc([testpackages / 'cyclic_imports'])
    assert isinstance(system.all_objects['cyclic_imports'], pydocspec.Module)

    mod_a = system.all_objects['cyclic_imports.a']

    assert mod_a.expand_name('B') == 'cyclic_imports.b.B'
    mod_b = system.all_objects['cyclic_imports.b']
    assert mod_b.expand_name('A') == 'cyclic_imports.a.A'


def test_cyclic_imports_import_all(caplog) -> None:
    """
    Test whether names are resolved correctly when we have import cycles.
    The test package contains module 'a' that defines class 'A' and module 'b'
    that defines class 'B'; each module imports the other. Since the test data
    is symmetrical, we will at some point be importing a module that has not
    been fully processed yet, no matter which module gets processed first.
    """

    system = pydocspec.load_python_modules([testpackages / 'cyclic_imports_all'])
    assert not caplog.text, caplog.text
    assert isinstance(system.all_objects['cyclic_imports_all'], pydocspec.Module)
    repr_vis = visitors.ReprVisitor()

    mod_a = system.all_objects['cyclic_imports_all.a']
    mod_b = system.all_objects['cyclic_imports_all.b']

    mod_b.walk(repr_vis)
    mod_a.walk(repr_vis)

    assert repr_vis.repr == """\
| - Module 'b' at l.0
| | - Class 'B' at l.3
| | - Indirection 'B' at l.1, target: 'cyclic_imports_all.a.B'
| | - Indirection 'A' at l.1, target: 'cyclic_imports_all.a.A'
| - Module 'a' at l.0
| | - Indirection 'B' at l.1, target: 'cyclic_imports_all.b.B'
| | - Class 'A' at l.3
"""
    assert mod_a.expand_name('B') == 'cyclic_imports_all.b.B'
    assert mod_b.expand_name('A') == 'cyclic_imports_all.a.A'

    # assert that Class 'B' at l.3 shadows the Indirection 'B' at l.1
    assert isinstance(mod_b.get_member("B"), pydocspec.Class)

# Works only with pydocspec.astbuilder
def test_imports_all_many_level(caplog) -> None:

    system = pydocspec.load_python_modules([testpackages / 'imports_all_many_levels'])
    assert not caplog.text, caplog.text
    assert isinstance(system.all_objects['imports_all_many_levels'], pydocspec.Module)
    repr_vis = visitors.ReprVisitor()

    pack = system.all_objects['imports_all_many_levels']

    pack.walk(repr_vis)

    assert repr_vis.repr == """\
- Module 'imports_all_many_levels' at l.0, is_package: True
| - Module 'level1' at l.0, is_package: True
| | - Module 'level2' at l.0, is_package: True
| | | - Class 'l2' at l.1
| | - Indirection 'l2' at l.1, target: 'imports_all_many_levels.level1.level2.l2'
| | - Class 'l1' at l.3
| - Indirection 'level2' at l.1, target: 'imports_all_many_levels.level1.level2'
| - Indirection 'l2' at l.1, target: 'imports_all_many_levels.level1.l2'
| - Indirection 'l1' at l.1, target: 'imports_all_many_levels.level1.l1'
"""
    assert pack.expand_name('l2') == 'imports_all_many_levels.level1.level2.l2'

# Works only with pydocspec.astbuilder
def test_imports_all_many_level_type_guard(caplog) -> None:

    system = pydocspec.load_python_modules([testpackages / 'imports_all_many_levels_type_guard'])
    
    assert isinstance(system.all_objects['imports_all_many_levels_type_guard'], pydocspec.Module)
    repr_vis = visitors.ReprVisitor()

    pack = system.all_objects['imports_all_many_levels_type_guard']

    pack.walk(repr_vis)

    # TODO: nested indirections should be type guarded as well!
    assert repr_vis.repr == """\
- Module 'imports_all_many_levels_type_guard' at l.0, is_package: True
| - Module 'level1' at l.0, is_package: True
| | - Module 'level2' at l.0, is_package: True
| | | - Class 'MyClass' at l.5, is_type_guarged: True
| | | | - Indirection 'level2' at l.6, target: 'imports_all_many_levels_type_guard.level1.level2'
| | | | - Indirection 'MyClass' at l.6, target: 'imports_all_many_levels_type_guard.level1.MyClass'
| | | | - Indirection 'l2' at l.6, target: 'imports_all_many_levels_type_guard.level1.l2'
| | | | - Indirection 'l1' at l.6, target: 'imports_all_many_levels_type_guard.level1.l1'
| | | - Class 'l2' at l.8
| | | - Indirection 'level1' at l.3, target: 'imports_all_many_levels_type_guard.level1', is_type_guarged: True
| | | - Indirection 'level2' at l.3, target: 'imports_all_many_levels_type_guard.level2', is_type_guarged: True
| | | - Indirection 'MyClass' at l.3, target: 'imports_all_many_levels_type_guard.MyClass', is_type_guarged: True
| | | - Indirection 'l2' at l.3, target: 'imports_all_many_levels_type_guard.l2', is_type_guarged: True
| | | - Indirection 'l1' at l.3, target: 'imports_all_many_levels_type_guard.l1', is_type_guarged: True
| | - Indirection 'MyClass' at l.1, target: 'imports_all_many_levels_type_guard.level1.level2.MyClass'
| | - Indirection 'l2' at l.1, target: 'imports_all_many_levels_type_guard.level1.level2.l2'
| | - Class 'l1' at l.3
| - Indirection 'level2' at l.1, target: 'imports_all_many_levels_type_guard.level1.level2'
| - Indirection 'MyClass' at l.1, target: 'imports_all_many_levels_type_guard.level1.MyClass'
| - Indirection 'l2' at l.1, target: 'imports_all_many_levels_type_guard.level1.l2'
| - Indirection 'l1' at l.1, target: 'imports_all_many_levels_type_guard.level1.l1'
"""
    assert pack.expand_name('l2') == 'imports_all_many_levels_type_guard.level1.level2.l2'

    assert "Static analysis not perfect" in caplog.text, caplog.text 
    # Should not warn actually, this is because is_type_guarded attr 
    # is not propagated to indirection insides classes. 

    
# Works only with pydocspec.astbuilder
def test_cyclic_imports_all_many_level(caplog) -> None:

    system = pydocspec.load_python_modules([testpackages / 'cyclic_imports_all_many_levels'])
    assert "Static analysis not perfect" in caplog.text, caplog.text
    assert isinstance(system.all_objects['cyclic_imports_all_many_levels'], pydocspec.Module)
    repr_vis = visitors.ReprVisitor()

    pack = system.all_objects['cyclic_imports_all_many_levels']

    pack.walk(repr_vis)

    assert repr_vis.repr == """\
- Module 'cyclic_imports_all_many_levels' at l.0, is_package: True
| - Module 'level1' at l.0, is_package: True
| | - Module 'level2' at l.0, is_package: True
| | | - Class 'l2' at l.2
| | | - Indirection 'level1' at l.1, target: 'cyclic_imports_all_many_levels.level1'
| | | - Indirection 'level2' at l.1, target: 'cyclic_imports_all_many_levels.level2'
| | | - Indirection 'l2' at l.1, target: 'cyclic_imports_all_many_levels.l2'
| | | - Indirection 'l1' at l.1, target: 'cyclic_imports_all_many_levels.l1'
| | - Indirection 'l2' at l.1, target: 'cyclic_imports_all_many_levels.level1.level2.l2'
| | - Class 'l1' at l.3
| - Indirection 'level2' at l.1, target: 'cyclic_imports_all_many_levels.level1.level2'
| - Indirection 'l2' at l.1, target: 'cyclic_imports_all_many_levels.level1.l2'
| - Indirection 'l1' at l.1, target: 'cyclic_imports_all_many_levels.level1.l1'
"""
    assert pack.expand_name('l2') == 'cyclic_imports_all_many_levels.level1.level2.l2'