import pyxel
from game_state import GameState
from ui import UI

class PokemonGame:
    def __init__(self):
        # Initialize the game window (256x256 pixels, 60 FPS)
        pyxel.init(256, 256, title="Pokémon Game", fps=60)
        
        # Enable the mouse (after initialization)
        pyxel.mouse(True)
        
        # Load the resource file containing sprites
        pyxel.load("assets/pokemon.pyxres")
        
        # Initialize game state and UI
        self.game_state = GameState()
        self.ui = UI(self.game_state)
        
        # Start the game loop
        pyxel.run(self.update, self.draw)
    
    def update(self):
        """Update game state based on input"""
        # Quit game if Q is pressed
        if pyxel.btnp(pyxel.KEY_Q):
            pyxel.quit()
        
        # Handle mouse clicks
        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            self.ui.handle_click(pyxel.mouse_x, pyxel.mouse_y)
    
    def draw(self):
        """Draw the game screen"""
        # Clear the screen with dark blue color
        pyxel.cls(1)
        
        # Draw the game UI
        self.ui.draw()
        
        # Draw mouse cursor for better interaction feedback
        pyxel.blt(pyxel.mouse_x, pyxel.mouse_y, 0, 0, 16, 8, 8, 0)

if __name__ == "__main__":
    # Configure for web platform if possible
    try:
        import os
        os.environ["PYXEL_PLATFORM"] = "web"
    except:
        pass
        
    # Create game instance which will initialize Pyxel
    # Mouse will be enabled in the __init__ method
    PokemonGame()
