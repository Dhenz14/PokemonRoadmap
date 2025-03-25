from pokemon import Pokemon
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
        # Create Pokémon instances from data
        all_pokemon = []
        for poke_data in POKEMON_DATA:
            pokemon = Pokemon(
                id=poke_data["id"],
                name=poke_data["name"],
                sprite_x=poke_data["sprite_x"],
                sprite_y=poke_data["sprite_y"],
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
        
        # Select the new Pokémon
        if position == "active":
            self.selected_pokemon = self.active_pokemon
            self.selected_position = "active"
            self.selected_index = -1
        elif position == "bench" and 0 <= index < len(self.bench_pokemon):
            self.selected_pokemon = self.bench_pokemon[index]
            self.selected_position = "bench"
            self.selected_index = index
        elif position == "reserve" and 0 <= index < len(self.reserve_pokemon):
            self.selected_pokemon = self.reserve_pokemon[index]
            self.selected_position = "reserve"
            self.selected_index = index
        else:
            self.selected_pokemon = None
            self.selected_position = None
            self.selected_index = -1
            return
        
        # Mark the Pokémon as selected
        if self.selected_pokemon:
            self.selected_pokemon.toggle_select()
    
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
        
        # Perform the swap based on positions
        if self.selected_position == "active":
            if position == "bench":
                # Swap active with bench
                self.bench_pokemon[index] = self.active_pokemon
                self.active_pokemon = target_pokemon
            # Active can't swap with reserve directly
        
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
                    self.reserve_pokemon[self.selected_index] = target_pokemon
                    self.bench_pokemon[index] = self.selected_pokemon
        
        # Deselect the Pokémon after swapping
        if self.selected_pokemon:
            self.selected_pokemon.deselect()
        self.selected_pokemon = None
        self.selected_position = None
        self.selected_index = -1
        
        return True
