# no need to import typing for it to work.
if TYPE_CHECKING:
    from imports_all_many_levels_type_guard import *

    class MyClass:
        from ...level1 import *

class l2:
    pass