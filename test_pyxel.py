import pyxel
import os

# Set SDL environment variables to try to make it work in Replit
os.environ["SDL_VIDEODRIVER"] = "dummy"  # Try dummy driver for headless
os.environ["PYXEL_PLATFORM"] = "headless"  # Set platform to headless

def main():
    # Initialize Pyxel with minimal settings
    pyxel.init(160, 120, title="Pyxel Test", fps=30, quit_key=pyxel.KEY_Q)
    
    # Simple update and draw functions
    def update():
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
    
    def draw():
        pyxel.cls(0)
        pyxel.text(55, 41, "Hello, Pyxel!", pyxel.frame_count % 16)
        # Only draw basic elements
        pyxel.rect(70, 80, 20, 10, 8)
    
    # Run with minimal settings
    pyxel.run(update, draw)

if __name__ == "__main__":
    print("Starting Pyxel in headless mode...")
    try:
        main()
    except Exception as e:
        print(f"Error running Pyxel: {e}")