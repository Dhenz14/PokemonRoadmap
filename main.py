"""
Pokémon Game - Main Entry Point
This file detects whether to use Pygame or tries Pyxel based on availability.
"""

import os
import sys

def run_pygame_version():
    """Run the Pygame version of the game"""
    # Check if we need to create sprites first
    if not os.path.exists(os.path.join('assets', 'pokemon_sprites.png')):
        from create_sprites import create_placeholder_sprites
        create_placeholder_sprites()
    
    # Import and run the Pygame version
    from pygame_main import PokemonGamePygame
    PokemonGamePygame()

def try_run_pyxel_version():
    """Try to run the Pyxel version of the game"""
    try:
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
        
        # Try to configure for web platform
        try:
            os.environ["PYXEL_PLATFORM"] = "web"
        except:
            pass
            
        # Create game instance
        PokemonGame()
        return True
    except Exception as e:
        print(f"Pyxel initialization failed: {e}")
        return False

if __name__ == "__main__":
    # By default, use the Pygame version which works better in most environments
    run_pygame_version()
    
    # Uncomment the following lines if you want to try the Pyxel version first
    # if not try_run_pyxel_version():
    #     print("Falling back to Pygame version...")
    #     run_pygame_version()
