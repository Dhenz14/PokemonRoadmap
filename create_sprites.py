import pygame
import os

def create_placeholder_sprites():
    """Create a placeholder sprite sheet for Pokémon"""
    # Initialize pygame
    pygame.init()
    
    # Create a surface for the sprite sheet (5x3 grid of 64x64 sprites)
    sprite_size = 64
    cols, rows = 5, 3
    sheet_width = cols * sprite_size
    sheet_height = rows * sprite_size
    
    sheet = pygame.Surface((sheet_width, sheet_height), pygame.SRCALPHA)
    
    # Dictionary of colors for different Pokémon types
    colors = {
        0: (120, 200, 80),    # Grass (Bulbasaur)
        1: (240, 128, 48),    # Fire (Charmander)
        2: (104, 144, 240),   # Water (Squirtle)
        3: (248, 208, 48),    # Electric (Pikachu)
        4: (104, 144, 240),   # Water (Psyduck)
        5: (168, 168, 120),   # Normal (Eevee)
        6: (248, 88, 136),    # Psychic (Mewtwo)
        7: (248, 88, 136),    # Psychic (Mew)
        8: (168, 168, 120),   # Normal (Jigglypuff)
        9: (168, 168, 120),   # Normal (Snorlax)
        10: (104, 144, 240),  # Water (Magikarp)
        11: (104, 144, 240),  # Water (Gyarados)
        12: (112, 88, 152),   # Ghost (Gengar)
    }
    
    # List of Pokémon names for labels
    names = [
        "Bulbasaur", "Charmander", "Squirtle", "Pikachu", "Psyduck",
        "Eevee", "Mewtwo", "Mew", "Jigglypuff", "Snorlax",
        "Magikarp", "Gyarados", "Gengar"
    ]
    
    # Create a simple shape for each Pokémon
    for i in range(len(colors)):
        # Calculate position in the sprite sheet
        x = (i % cols) * sprite_size
        y = (i // cols) * sprite_size
        
        # Draw the sprite background (circular shape)
        pygame.draw.circle(sheet, colors[i], 
                          (x + sprite_size//2, y + sprite_size//2), 
                          sprite_size//2 - 4)
        
        # Draw a border
        pygame.draw.circle(sheet, (0, 0, 0), 
                          (x + sprite_size//2, y + sprite_size//2), 
                          sprite_size//2 - 4, 2)
        
        # Add the first letter of the Pokémon's name
        font = pygame.font.Font(None, 36)
        letter = font.render(names[i][0], True, (255, 255, 255))
        letter_rect = letter.get_rect(center=(x + sprite_size//2, y + sprite_size//2))
        sheet.blit(letter, letter_rect)
    
    # Ensure the assets directory exists
    os.makedirs('assets', exist_ok=True)
    
    # Save the sprite sheet
    pygame.image.save(sheet, 'assets/pokemon_sprites.png')
    print("Created placeholder sprite sheet at assets/pokemon_sprites.png")

if __name__ == "__main__":
    create_placeholder_sprites()