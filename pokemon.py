class Pokemon:
    """Represents a single Pokémon with its properties"""
    
    def __init__(self, id, name, sprite_x, sprite_y, type1, type2=None):
        self.id = id                # Pokémon National Dex number
        self.name = name            # Pokémon name
        self.sprite_x = sprite_x    # X position in the sprite sheet
        self.sprite_y = sprite_y    # Y position in the sprite sheet
        self.type1 = type1          # Primary type
        self.type2 = type2          # Secondary type (optional)
        self.selected = False       # Selection state for UI
        
    def get_sprite_position(self):
        """Return the position of the Pokémon's sprite on the sprite sheet"""
        return (self.sprite_x, self.sprite_y)
    
    def toggle_select(self):
        """Toggle the selection state of the Pokémon"""
        self.selected = not self.selected
        
    def deselect(self):
        """Deselect the Pokémon"""
        self.selected = False
