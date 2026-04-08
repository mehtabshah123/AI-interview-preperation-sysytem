import subprocess
import os

with open('debug_out.txt', 'w', encoding='utf-8') as f:
    try:
        result = subprocess.run(['venv\\Scripts\\python.exe', 'reset_db.py'], capture_output=True, text=True)
        f.write(f"EXIT CODE: {result.returncode}\n")
        f.write("STDOUT:\n")
        f.write(result.stdout)
        f.write("\nSTDERR:\n")
        f.write(result.stderr)
    except Exception as e:
        f.write(str(e))
