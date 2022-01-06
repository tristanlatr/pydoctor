
# from typing import Mapping, Tuple, Type, Any, Optional
# import types
# import importlib.util
# from pathlib import Path
# import inspect

# from .loader import Collector
# from pydoctor import pydocspec
# from . import astutils

# import ast
# import docspec

# # Declare the types that we consider as functions (also when they are coming
# # from a C extension)
# func_types: Tuple[Type[Any], ...] = (types.BuiltinFunctionType, types.FunctionType)
# if hasattr(types, "MethodDescriptorType"):
#     # This is Python >= 3.7 only
#     func_types += (types.MethodDescriptorType, )
# else:
#     func_types += (type(str.join), )
# if hasattr(types, "ClassMethodDescriptorType"):
#     # This is Python >= 3.7 only
#     func_types += (types.ClassMethodDescriptorType, )
# else:
#     func_types += (type(dict.__dict__["fromkeys"]), )

# class LiveLoader(Collector):

#     def __init__(self, root: pydocspec.ApiObjectsRoot, module: Optional[pydocspec.Module] = None) -> None:
#         super().__init__(root, module=module)

#     def _parameter2argument(self, param: inspect.Parameter) -> pydocspec.Argument:
#         kindmap: Mapping[inspect.Parameter, docspec.Argument.Type] = {
#             inspect.Parameter.POSITIONAL_ONLY: docspec.Argument.Type.POSITIONAL_ONLY,
#             inspect.Parameter.POSITIONAL_OR_KEYWORD: docspec.Argument.Type.POSITIONAL,
#             inspect.Parameter.VAR_POSITIONAL: docspec.Argument.Type.POSITIONAL_REMAINDER,
#             inspect.Parameter.KEYWORD_ONLY: docspec.Argument.Type.KEYWORD_ONLY,
#             inspect.Parameter.VAR_KEYWORD: docspec.Argument.Type.KEYWORD_REMAINDER,
#         }
#         return self.root.factory.Argument(name=param.name, 
#             type=kindmap[param.kind], 
#             datatype=astutils.to_source(param.annotation) if isinstance(param.annotation, ast.expr) else repr(param.annotation), 
#             default_value=astutils.to_source(param.default) if isinstance(param.default, ast.expr) else repr(param.default),
#             datatype_ast=param.annotation if isinstance(param.annotation, ast.expr) else None,
#             default_value_ast=param.default if isinstance(param.default, ast.expr) else None, )

#     def _introspectThing(self, thing: object, parent: pydocspec.ApiObject, parentMod: pydocspec.Module) -> None:
        
#         for k, v in thing.__dict__.items():
#             if (isinstance(v, func_types)
#                     # In PyPy 7.3.1, functions from extensions are not
#                     # instances of the abstract types in func_types
#                     or (hasattr(v, "__class__") and v.__class__.__name__ == 'builtin_function_or_method')):
                
#                 try:
#                     sig = inspect.Signature.from_callable(v)
#                 except ValueError:
#                     # function either has an invalid text signature or no signature
#                     # at all. We distinguish between the two by looking at the
#                     # __text_signature__ attribute
#                     if getattr(v, "__text_signature__", None) is not None:
#                         parent.warn("Cannot parse signature of {0.name}.{1}".format(parent, k))
#                     sig = inspect.Signature(
#                         [inspect.Parameter("unknown", inspect.Parameter.POSITIONAL_OR_KEYWORD)])
                
#                 args = []

#                 for param in sig.parameters.values():
#                     args.append(self._parameter2argument(param))
                
#                 f = self.root.factory.Function(name=k, 
#                         location=self.root.factory.Location(), 
#                         docstring=self.root.factory.Docstring(v.__doc__), 
#                         modifiers=None, 
#                         args=args, 
#                         return_type = astutils.to_source(sig.return_annotation) if isinstance(sig.return_annotation, ast.AST) else repr(sig.return_annotation), 
#                         return_type_ast = sig.return_annotation if isinstance(sig.return_annotation, ast.AST) else None, 
#                         decorations=None,)

#                 self.add_object(f, push=False)
            
#             elif isinstance(v, type):
#                 c = self.root.factory.Class(name=k, 
#                         location=self.root.factory.Location(), 
#                         docstring=self.root.factory.Docstring(v.__doc__),  )
                
#                 self.add_object(c)
#                 self._introspectThing(v, c, parentMod)
#                 self.pop(c)

#     def introspectModule(self, path: Path, module_full_name: str) -> None:
#         spec = importlib.util.spec_from_file_location(module_full_name, path)
#         py_mod = importlib.util.module_from_spec(spec)
#         loader = spec.loader
#         assert isinstance(loader, importlib.abc.Loader), loader
#         loader.exec_module(py_mod)
#         module = self.ensureModule(module_full_name, path)
#         module.docstring = py_mod.__doc__
#         self._introspectThing(py_mod, module, module)