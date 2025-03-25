import pyxel

def main():
    # Initialize Pyxel with a smaller window (160x120 pixels)
    # and reduced resource requirements
    pyxel.init(160, 120, title="Pyxel Test", fps=30, display_scale=2)
    
    # Simple update and draw functions
    def update():
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
    
    def draw():
        pyxel.cls(0)
        pyxel.text(55, 41, "Hello, Pyxel!", pyxel.frame_count % 16)
        pyxel.blt(61, 66, 0, 0, 0, 8, 8, 0)
    
    # Let's try to run with these minimal settings
    pyxel.run(update, draw)

if __name__ == "__main__":
    # Set headless mode for Replit environment
    main()