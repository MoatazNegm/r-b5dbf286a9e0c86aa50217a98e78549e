"""Runs every test_* function of every test_*.py file here, one by one. Exit 0 only when all pass."""
import glob, importlib, os, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
ran = failed = 0
for path in sorted(glob.glob(os.path.join(HERE, "test_*.py"))):
    mod = importlib.import_module(os.path.basename(path)[:-3])
    for name in sorted(n for n in dir(mod) if n.startswith("test_") and callable(getattr(mod, n))):
        ran += 1
        try:
            getattr(mod, name)()
            print("PASS %s.%s" % (mod.__name__, name))
        except Exception:
            failed += 1
            print("FAIL %s.%s\n%s" % (mod.__name__, name, traceback.format_exc()))
print("RESULT: %s (%d run, %d failed)" % ("FAIL" if failed or not ran else "PASS", ran, failed))
sys.exit(1 if failed or not ran else 0)
