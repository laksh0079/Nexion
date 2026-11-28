modules = [
    "idlelib",
    "idlelib.percolator",
    "idlelib.colorizer",
    "idlelib.autocomplete",
    "jedi",
    "pygments",
]

for module in modules:
    try:
        __import__(module)
        print(module, "AVAILABLE")
    except Exception as e:
        print(module, "NOT AVAILABLE")