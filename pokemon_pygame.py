import pygame
from assets.pokedata import TYPE_COLORS

class Pokemon:
    """Represents a single Pokémon with its properties"""
    
    def __init__(self, id, name, sprite_index, type1, type2=None):
        self.id = id                # Pokémon National Dex number
        self.name = name            # Pokémon name
        self.sprite_index = sprite_index  # Index in sprite sheet
        self.type1 = type1          # Primary type
        self.type2 = type2          # Secondary type (optional)
        self.selected = False       # Selection state for UI
        
    def toggle_select(self):
        """Toggle the selection state of the Pokémon"""
        self.selected = not self.selected
        return self.selected
        
    def deselect(self):
        """Deselect the Pokémon"""
        self.selected = False
    
    def draw(self, screen, x, y, sprites, font, highlighted=False):
        """Draw the Pokémon card at the specified position"""
        # Card dimensions
        card_width = 100
        card_height = 120
        
        # Background color based on type
        bg_color = TYPE_COLORS.get(self.type1, (200, 200, 200))
        
        # Draw card background with rounded corners
        if highlighted or self.selected:
            # Draw a highlighted border for selected Pokémon
            pygame.draw.rect(screen, (255, 255, 0), 
                            (x-3, y-3, card_width+6, card_height+6), 
                            border_radius=8)
            
        # Draw the main card background
        pygame.draw.rect(screen, bg_color, 
                        (x, y, card_width, card_height), 
                        border_radius=5)
        
        # Draw a slightly darker inner rectangle for visual effect
        inner_color = (max(0, bg_color[0]-30), max(0, bg_color[1]-30), max(0, bg_color[2]-30))
        pygame.draw.rect(screen, inner_color, 
                        (x+2, y+2, card_width-4, card_height-4), 
                        border_radius=5)
        
        # Draw Pokémon sprite
        sprite_size = 64
        sprite_x = (self.sprite_index % 5) * sprite_size
        sprite_y = (self.sprite_index // 5) * sprite_size
        screen.blit(sprites, (x + (card_width - sprite_size) // 2, y + 10), 
                    (sprite_x, sprite_y, sprite_size, sprite_size))
        
        # Draw Pokémon name
        name_text = font.render(self.name, True, (255, 255, 255))
        screen.blit(name_text, (x + (card_width - name_text.get_width()) // 2, y + 80))
        
        # Draw Pokémon types
        type1_text = font.render(self.type1, True, (255, 255, 255))
        screen.blit(type1_text, (x + 10, y + 100))
        
        if self.type2:
            type2_text = font.render(self.type2, True, (255, 255, 255))
            screen.blit(type2_text, (x + card_width - type2_text.get_width() - 10, y + 100))
        
        # Draw Pokédex number
        id_text = font.render(f"#{self.id}", True, (255, 255, 255))
        screen.blit(id_text, (x + 5, y + 5))