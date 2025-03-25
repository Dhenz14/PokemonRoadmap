import pyxel

class UI:
    """Handles the user interface for the game"""
    
    def __init__(self, game_state):
        self.game_state = game_state
        
        # Define UI regions and dimensions
        self.active_area = {"x": 108, "y": 40, "width": 40, "height": 40}
        self.bench_area = {"x": 16, "y": 100, "width": 224, "height": 48}
        self.reserve_area = {"x": 16, "y": 170, "width": 224, "height": 48}
        
        # Calculate individual Pokémon positions
        self.bench_positions = []
        for i in range(5):
            x = 16 + (i * 45)
            self.bench_positions.append({"x": x, "y": 104, "width": 32, "height": 40})
        
        self.reserve_positions = []
        for i in range(7):
            x = 16 + (i * 32)
            self.reserve_positions.append({"x": x, "y": 174, "width": 32, "height": 40})
    
    def draw(self):
        """Draw the game UI with all Pokémon"""
        # Draw background sections
        self._draw_background()
        
        # Draw the active Pokémon
        self._draw_active_pokemon()
        
        # Draw the bench Pokémon
        self._draw_bench_pokemon()
        
        # Draw the reserve Pokémon
        self._draw_reserve_pokemon()
        
        # Draw area labels
        self._draw_labels()
    
    def _draw_background(self):
        """Draw the background sections for different areas"""
        # Active Pokémon area (slightly lighter blue)
        pyxel.rect(
            self.active_area["x"] - 8,
            self.active_area["y"] - 8,
            self.active_area["width"] + 16,
            self.active_area["height"] + 16,
            5
        )
        
        # Bench area (green)
        pyxel.rect(
            self.bench_area["x"] - 4,
            self.bench_area["y"] - 4,
            self.bench_area["width"] + 8,
            self.bench_area["height"] + 8,
            3
        )
        
        # Reserve area (red)
        pyxel.rect(
            self.reserve_area["x"] - 4,
            self.reserve_area["y"] - 4,
            self.reserve_area["width"] + 8,
            self.reserve_area["height"] + 8,
            8
        )
    
    def _draw_active_pokemon(self):
        """Draw the active Pokémon"""
        if self.game_state.active_pokemon:
            pokemon = self.game_state.active_pokemon
            sprite_x, sprite_y = pokemon.get_sprite_position()
            
            # Draw selection highlight if selected
            if pokemon.selected:
                pyxel.rectb(
                    self.active_area["x"] - 2,
                    self.active_area["y"] - 2,
                    self.active_area["width"] + 4,
                    self.active_area["height"] + 4,
                    10  # Yellow highlight
                )
            
            # Draw the Pokémon sprite (scaled slightly larger as it's active)
            pyxel.blt(
                self.active_area["x"],
                self.active_area["y"],
                0,  # Image bank
                sprite_x, sprite_y,
                32, 32,  # Size
                0  # Transparent color
            )
            
            # Draw the name
            pyxel.text(
                self.active_area["x"] + (self.active_area["width"] // 2) - (len(pokemon.name) * 2),
                self.active_area["y"] + self.active_area["height"] + 4,
                pokemon.name,
                7  # White text
            )
    
    def _draw_bench_pokemon(self):
        """Draw the bench Pokémon"""
        for i, pokemon in enumerate(self.game_state.bench_pokemon):
            if i < len(self.bench_positions):
                pos = self.bench_positions[i]
                sprite_x, sprite_y = pokemon.get_sprite_position()
                
                # Draw selection highlight if selected
                if pokemon.selected:
                    pyxel.rectb(
                        pos["x"] - 2,
                        pos["y"] - 2,
                        pos["width"] + 4,
                        pos["height"] + 4,
                        10  # Yellow highlight
                    )
                
                # Draw the Pokémon sprite
                pyxel.blt(
                    pos["x"],
                    pos["y"],
                    0,  # Image bank
                    sprite_x, sprite_y,
                    32, 32,  # Size
                    0  # Transparent color
                )
    
    def _draw_reserve_pokemon(self):
        """Draw the reserve Pokémon"""
        for i, pokemon in enumerate(self.game_state.reserve_pokemon):
            if i < len(self.reserve_positions):
                pos = self.reserve_positions[i]
                sprite_x, sprite_y = pokemon.get_sprite_position()
                
                # Draw selection highlight if selected
                if pokemon.selected:
                    pyxel.rectb(
                        pos["x"] - 2,
                        pos["y"] - 2,
                        pos["width"] + 4,
                        pos["height"] + 4,
                        10  # Yellow highlight
                    )
                
                # Draw the Pokémon sprite (smaller as they're in reserve)
                pyxel.blt(
                    pos["x"],
                    pos["y"],
                    0,  # Image bank
                    sprite_x, sprite_y,
                    32, 32,  # Size
                    0  # Transparent color
                )
    
    def _draw_labels(self):
        """Draw labels for each area"""
        pyxel.text(104, 24, "ACTIVE POKEMON", 7)
        pyxel.text(16, 88, "BENCH (Click to swap)", 7)
        pyxel.text(16, 158, "RESERVE (Click to add to bench)", 7)
        
        # Draw game title
        pyxel.text(85, 8, "POKEMON GAME", 10)
        
        # Draw instructions
        pyxel.text(64, 240, "Click to select and swap Pokemon", 6)
    
    def handle_click(self, x, y):
        """Handle mouse clicks on Pokémon"""
        # Check if active Pokémon was clicked
        if (self.active_area["x"] <= x <= self.active_area["x"] + self.active_area["width"] and
                self.active_area["y"] <= y <= self.active_area["y"] + self.active_area["height"]):
            # If already selected, deselect
            if (self.game_state.selected_position == "active" and 
                self.game_state.selected_pokemon == self.game_state.active_pokemon):
                self.game_state.select_pokemon(None, -1)
            # If another Pokémon is selected, try to swap
            elif self.game_state.selected_pokemon:
                self.game_state.swap_pokemon("active", -1)
            # Otherwise, select this Pokémon
            else:
                self.game_state.select_pokemon("active", -1)
            return
        
        # Check if a bench Pokémon was clicked
        for i, pos in enumerate(self.bench_positions):
            if (i < len(self.game_state.bench_pokemon) and
                    pos["x"] <= x <= pos["x"] + pos["width"] and
                    pos["y"] <= y <= pos["y"] + pos["height"]):
                # If already selected, deselect
                if (self.game_state.selected_position == "bench" and 
                    self.game_state.selected_index == i):
                    self.game_state.select_pokemon(None, -1)
                # If another Pokémon is selected, try to swap
                elif self.game_state.selected_pokemon:
                    self.game_state.swap_pokemon("bench", i)
                # Otherwise, select this Pokémon
                else:
                    self.game_state.select_pokemon("bench", i)
                return
        
        # Check if a reserve Pokémon was clicked
        for i, pos in enumerate(self.reserve_positions):
            if (i < len(self.game_state.reserve_pokemon) and
                    pos["x"] <= x <= pos["x"] + pos["width"] and
                    pos["y"] <= y <= pos["y"] + pos["height"]):
                # If already selected, deselect
                if (self.game_state.selected_position == "reserve" and 
                    self.game_state.selected_index == i):
                    self.game_state.select_pokemon(None, -1)
                # If another Pokémon is selected, try to swap
                elif self.game_state.selected_pokemon:
                    self.game_state.swap_pokemon("reserve", i)
                # Otherwise, select this Pokémon
                else:
                    self.game_state.select_pokemon("reserve", i)
                return
        
        # If clicked elsewhere, deselect current selection
        if self.game_state.selected_pokemon:
            self.game_state.select_pokemon(None, -1)
