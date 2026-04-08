import sys
from io import StringIO
import traceback

class Capture:
    def __enter__(self):
        self.out = StringIO()
        self.err = StringIO()
        sys.stdout = self.out
        sys.stderr = self.err
        return self
    def __exit__(self, *args):
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__

with Capture() as cap:
    try:
        import reset_db
    except Exception as e:
        traceback.print_exc()

with open('debug_out.txt', 'w', encoding='utf-8') as f:
    f.write("STDOUT:\n" + cap.out.getvalue() + "\nSTDERR:\n" + cap.err.getvalue())
