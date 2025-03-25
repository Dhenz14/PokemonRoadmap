import random
from pokemon_pygame import Pokemon
from assets.pokedata import POKEMON_DATA

class GameState:
    """Manages the state of the Pokémon game"""
    
    def __init__(self):
        # Initialize Pokémon collections
        self.active_pokemon = None      # Active Pokémon in battle position
        self.bench_pokemon = []         # Bench Pokémon (up to 5)
        self.reserve_pokemon = []       # Reserve Pokémon to choose from (7)
        
        # The currently selected Pokémon (for swapping)
        self.selected_pokemon = None
        self.selected_position = None  # "active", "bench", or "reserve"
        self.selected_index = -1
        
        # Initialize the game with Pokémon
        self._initialize_pokemon()
    
    def _initialize_pokemon(self):
        """Initialize the game with a set of Pokémon"""
        # Create a copy of the data to shuffle
        all_pokemon_data = POKEMON_DATA.copy()
        random.shuffle(all_pokemon_data)
        
        # Create Pokémon instances from data
        all_pokemon = []
        for poke_data in all_pokemon_data:
            pokemon = Pokemon(
                id=poke_data["id"],
                name=poke_data["name"],
                sprite_index=poke_data["sprite_index"],
                type1=poke_data["type1"],
                type2=poke_data.get("type2")
            )
            all_pokemon.append(pokemon)
        
        # Set the first Pokémon as active
        self.active_pokemon = all_pokemon[0]
        
        # Add the next 5 Pokémon to the bench
        self.bench_pokemon = all_pokemon[1:6]
        
        # Add the next 7 Pokémon to the reserve
        self.reserve_pokemon = all_pokemon[6:13]
    
    def select_pokemon(self, position, index):
        """Select a Pokémon for potential swapping"""
        # Clear any previous selection
        if self.selected_pokemon:
            self.selected_pokemon.deselect()
            self.selected_pokemon = None
            self.selected_position = None
            self.selected_index = -1
        
        # Select the new Pokémon
        if position == "active":
            self.selected_pokemon = self.active_pokemon
            self.selected_position = "active"
            self.selected_index = 0
        elif position == "bench" and 0 <= index < len(self.bench_pokemon):
            self.selected_pokemon = self.bench_pokemon[index]
            self.selected_position = "bench"
            self.selected_index = index
        elif position == "reserve" and 0 <= index < len(self.reserve_pokemon):
            self.selected_pokemon = self.reserve_pokemon[index]
            self.selected_position = "reserve"
            self.selected_index = index
        else:
            return False
        
        # Mark the Pokémon as selected
        if self.selected_pokemon:
            self.selected_pokemon.toggle_select()
            return True
        
        return False
    
    def swap_pokemon(self, position, index):
        """Swap the selected Pokémon with another one"""
        # Check if a Pokémon is selected
        if not self.selected_pokemon:
            return False
        
        # Get the target Pokémon
        target_pokemon = None
        if position == "active":
            target_pokemon = self.active_pokemon
        elif position == "bench" and 0 <= index < len(self.bench_pokemon):
            target_pokemon = self.bench_pokemon[index]
        elif position == "reserve" and 0 <= index < len(self.reserve_pokemon):
            target_pokemon = self.reserve_pokemon[index]
        
        if not target_pokemon:
            return False
        
        # Don't swap with self
        if self.selected_pokemon == target_pokemon:
            return False
            
        # Perform the swap based on positions
        if self.selected_position == "active":
            if position == "bench":
                # Swap active with bench
                self.bench_pokemon[index] = self.active_pokemon
                self.active_pokemon = target_pokemon
        
        elif self.selected_position == "bench":
            if position == "active":
                # Swap bench with active
                self.active_pokemon = self.bench_pokemon[self.selected_index]
                self.bench_pokemon[self.selected_index] = target_pokemon
            elif position == "bench" and self.selected_index != index:
                # Swap within bench
                self.bench_pokemon[self.selected_index], self.bench_pokemon[index] = \
                    self.bench_pokemon[index], self.bench_pokemon[self.selected_index]
        
        elif self.selected_position == "reserve":
            if position == "bench":
                # Only add to bench if there's space or replacing an existing Pokémon
                if len(self.bench_pokemon) < 5:
                    # Add to bench (empty slot)
                    self.bench_pokemon.append(self.reserve_pokemon[self.selected_index])
                    self.reserve_pokemon.pop(self.selected_index)
                else:
                    # Replace on bench
                    temp = self.bench_pokemon[index]
                    self.bench_pokemon[index] = self.reserve_pokemon[self.selected_index]
                    self.reserve_pokemon[self.selected_index] = temp
        
        # Deselect the Pokémon after swapping
        if self.selected_pokemon:
            self.selected_pokemon.deselect()
        self.selected_pokemon = None
        self.selected_position = None
        self.selected_index = -1
        
        return True
        
    def get_pokemon_at_position(self, x, y, ui_config):
        """Get the Pokémon at a specific position"""
        # Check active Pokémon area
        active_area = ui_config["active_area"]
        if (active_area[0] <= x <= active_area[0] + active_area[2] and
            active_area[1] <= y <= active_area[1] + active_area[3]):
            return "active", 0
        
        # Check bench Pokémon area
        bench_area = ui_config["bench_area"]
        if (bench_area[0] <= x <= bench_area[0] + bench_area[2] and
            bench_area[1] <= y <= bench_area[1] + bench_area[3]):
            # Calculate which bench Pokémon was clicked
            card_width = 100
            card_spacing = 10
            relative_x = x - bench_area[0]
            index = relative_x // (card_width + card_spacing)
            if 0 <= index < len(self.bench_pokemon):
                return "bench", index
        
        # Check reserve Pokémon area
        reserve_area = ui_config["reserve_area"]
        if (reserve_area[0] <= x <= reserve_area[0] + reserve_area[2] and
            reserve_area[1] <= y <= reserve_area[1] + reserve_area[3]):
            # Calculate which reserve Pokémon was clicked
            card_width = 100
            card_spacing = 10
            relative_x = x - reserve_area[0]
            index = relative_x // (card_width + card_spacing)
            if 0 <= index < len(self.reserve_pokemon):
                return "reserve", index
        
        return None, -1