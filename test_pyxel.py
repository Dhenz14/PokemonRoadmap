import pyxel
import os
import sys
import inspect

# Try to configure for web mode
os.environ["PYXEL_PLATFORM"] = "web"

print("Starting Pyxel test...")
print(f"Python version: {sys.version}")

# Print Pyxel details for debugging
print("Pyxel module details:")
try:
    print(f"pyxel.__file__: {pyxel.__file__}")
except Exception as e:
    print(f"Could not get pyxel.__file__: {e}")

try:
    print(f"pyxel.__version__: {pyxel.__version__}")
except Exception as e:
    print(f"Could not get pyxel.__version__: {e}")

print("Available pyxel functions:")
for name in dir(pyxel):
    if not name.startswith('_'):
        print(f"  {name}")

print("\nChecking init function signature:")
try:
    print(inspect.signature(pyxel.init))
except Exception as e:
    print(f"Could not get signature: {e}")

# A simple Pyxel app with minimal requirements
try:
    # Initialize with minimal settings
    print("\nTrying to initialize Pyxel...")
    pyxel.init(160, 120, title="Pyxel Test")
    
    print("Pyxel initialized successfully!")
    
    def update():
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
    
    def draw():
        pyxel.cls(0)
        pyxel.text(55, 41, "Hello, Pyxel!", 7)
        pyxel.rect(70, 80, 20, 10, 8)
    
    print("Starting Pyxel application...")
    pyxel.run(update, draw)
    
except Exception as e:
    print(f"Error running Pyxel: {e}")
    print("\nChecking for web export features...")
    try:
        if hasattr(pyxel, 'start_web_server'):
            print("Web server function found, trying to use it...")
            pyxel.start_web_server()
        else:
            print("No web server functionality found in this version.")
    except Exception as web_err:
        print(f"Error with web features: {web_err}")