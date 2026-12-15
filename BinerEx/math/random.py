"""random mathematics tools."""
import random as _random
def seed(value=None): _random.seed(value)
def integer(a,b): return _random.randint(a,b)
def choice(values):
    if not values: raise IndexError("cannot choose from an empty sequence")
    return _random.choice(values)
def sample(values,k): return _random.sample(list(values),k)
