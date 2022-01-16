
from typing import Mapping, Tuple, Type, Any, Optional
import types
import importlib.util
from pathlib import Path
import inspect

from .basebuilder import Collector
from . import _model

import docspec

# Declare the types that we consider as functions (also when they are coming
# from a C extension)
func_types: Tuple[Type[Any], ...] = (types.BuiltinFunctionType, types.FunctionType)
if hasattr(types, "MethodDescriptorType"):
    # This is Python >= 3.7 only
    func_types += (types.MethodDescriptorType, )
else:
    func_types += (type(str.join), )
if hasattr(types, "ClassMethodDescriptorType"):
    # This is Python >= 3.7 only
    func_types += (types.ClassMethodDescriptorType, )
else:
    func_types += (type(dict.__dict__["fromkeys"]), )

class IntrospectionBuilder(Collector):

    def __init__(self, root: _model.TreeRoot) -> None:
        super().__init__(root, module=None)

    def _parameter2argument(self, param: inspect.Parameter) -> _model.Argument:
        kindmap: Mapping[inspect.Parameter, docspec.Argument.Type] = {
            inspect.Parameter.POSITIONAL_ONLY: docspec.Argument.Type.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD: docspec.Argument.Type.POSITIONAL,
            inspect.Parameter.VAR_POSITIONAL: docspec.Argument.Type.POSITIONAL_REMAINDER,
            inspect.Parameter.KEYWORD_ONLY: docspec.Argument.Type.KEYWORD_ONLY,
            inspect.Parameter.VAR_KEYWORD: docspec.Argument.Type.KEYWORD_REMAINDER,
        }
        return self.root.factory.Argument(name=param.name, 
            type=kindmap[param.kind], 
            datatype=repr(param.annotation), 
            default_value=repr(param.default),
            datatype_ast=None,
            default_value_ast=None, )

    def _introspectThing(self, thing: object, parent: _model.ApiObject) -> None:
        
        for k, v in thing.__dict__.items():
            if (isinstance(v, func_types)
                    # In PyPy 7.3.1, functions from extensions are not
                    # instances of the abstract types in func_types
                    or (hasattr(v, "__class__") and v.__class__.__name__ == 'builtin_function_or_method')):
                
                try:
                    sig = inspect.Signature.from_callable(v)
                except ValueError:
                    # function either has an invalid text signature or no signature
                    # at all. We distinguish between the two by looking at the
                    # __text_signature__ attribute
                    if getattr(v, "__text_signature__", None) is not None:
                        parent.warn("Cannot parse signature of {0.name}.{1}".format(parent, k))
                    sig = inspect.Signature(
                            [inspect.Parameter("...", inspect.Parameter.POSITIONAL_ONLY)])
                
                args = []

                for param in sig.parameters.values():
                    args.append(self._parameter2argument(param))
                
                f = self.root.factory.Function(k, None, 
                        self.root.factory.Docstring(v.__doc__, None), 
                        modifiers=None, 
                        args=args, 
                        return_type = repr(sig.return_annotation), #TODO: do better than this
                        return_type_ast = None, 
                        decorations=None,)

                self.add_object(f, push=False)
            
            elif isinstance(v, type):
                c = self.root.factory.Class(name=k, 
                        location=None, 
                        docstring=self.root.factory.Docstring(v.__doc__, None),
                        metaclass=None, bases=[], decorations=[],
                        members=[],
                        )
                
                self.add_object(c)
                self._introspectThing(v, c)
                self.pop(c)
            
            # does not reccurse and process submodules
            # does not document variables and imports
    
    def introspectModule(self,
            path: Path,
            module_name: str,
            parent: Optional[_model.Module]
            ) -> _model.Module:

        if parent is None:
            module_full_name = module_name
        else:
            module_full_name = f'{parent.full_name}.{module_name}'

        spec = importlib.util.spec_from_file_location(module_full_name, path)
        if spec is None: 
            raise RuntimeError(f"Cannot find spec for module {module_full_name} at {path}")
        py_mod = importlib.util.module_from_spec(spec)
        loader = spec.loader
        assert isinstance(loader, importlib.abc.Loader), loader
        loader.exec_module(py_mod)
        
        self.current = parent
        return self._introspectModule(py_mod, path, module_name)
    
    def _introspectModule(self, py_mod: Any, path: Path, module_name: str) -> _model.Module:
        is_package = py_mod.__package__ == py_mod.__name__

        module = self.root.factory.Module(
            name=module_name, 
            location=self.root.factory.Location(str(path), 0),
            docstring=self.root.factory.Docstring(py_mod.__doc__, None), 
            is_package=is_package,
            members=[])
        
        self.add_object(module)
        self._introspectThing(py_mod, module)
        self.pop(module)
        return module