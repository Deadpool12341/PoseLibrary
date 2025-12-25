# callable object
# https://www.youtube.com/watch?v=GSdEK-JTKiw&t=449s&ab_channel=%E7%A0%81%E5%86%9C%E9%AB%98%E5%A4%A9
def test(a, b):
    return a + b


testLambda = lambda a, b: a * b


# cllable calss
class A:
    def __init__(self, a, b):
        self.a = a
        self.b = b
        print("init")

    def __call__(self, *args, **kwargs):
        print("call")
        return self.a + self.b


res = testLambda(5, 6)
print(res)
X = test
print(test(2, 3))
print(X(2, 3))
x = A(2, 3)
print(x())

import functools


def decorator(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print("before running function")
        res = func(*args, **kwargs)
        print(f"result is {res}")
        print("after running function")
        return res

    return wrapper


def decoratorWithArgument(param):
    def inner(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print("before running function")
            res = func(*args, **kwargs) * param
            print(f"result is {res}")
            print("after running function")
            return res

        return wrapper

    return inner


@decoratorWithArgument(10)
def test1(a, b):
    return a * b


test1(2, 3)
print(test1.__name__)
# inner = decoratorWithArgument(10)(test1)
# inner(2, 3)
