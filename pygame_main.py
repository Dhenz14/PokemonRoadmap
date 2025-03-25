"""
Pokémon Game with Pygame
This game allows you to manage Pokémon with an active slot, bench, and reserve sections.
"""

import pygame
import sys
import os
from game_state_pygame import GameState
from ui_pygame import UI

class PokemonGamePygame:
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        
        # Set up the display
        self.width, self.height = 800, 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pokémon Game")
        
        # Set up clock for controlling frame rate
        self.clock = pygame.time.Clock()
        self.fps = 60
        
        # Create game state
        self.game_state = GameState()
        
        # Create UI
        self.ui = UI(self.game_state, self.width, self.height)
        
        # Load sprite sheet
        sprite_path = os.path.join('assets', 'pokemon_sprites.png')
        self.sprites = pygame.image.load(sprite_path).convert_alpha()
        
        # Start the game loop
        self.run()
    
    def handle_events(self):
        """Handle user input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    self.ui.handle_click(event.pos[0], event.pos[1])
        return True
    
    def update(self):
        """Update game state"""
        pass  # No continuous updates needed in this game
    
    def draw(self):
        """Draw the game screen"""
        self.ui.draw(self.screen, self.sprites)
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        
        pygame.quit()

if __name__ == "__main__":
    # Check if we need to create sprites first
    if not os.path.exists(os.path.join('assets', 'pokemon_sprites.png')):
        from create_sprites import create_placeholder_sprites
        create_placeholder_sprites()
    
    # Start the game
    PokemonGamePygame()