class a():
    def __init__(self):
        self.a = 0

b = a()
b.a = 1
b.__init__()
print(b.a)
