from sqlalchemy.util import langhelpers
import inspect

def my_func(a, b=1, *args, **kwargs):
    pass

spec = inspect.getfullargspec(my_func)
print("Got spec")
formatted = langhelpers.format_argspec_plus(spec)
print("Formatted:", formatted)
