"""
Pokemon Game (Text-Based Version)
This is a simplified version of the Pokemon game that doesn't require graphical rendering.
It simulates the core game mechanics (Pokemon management, swapping, etc.) using a text-based interface.
"""

import random
import time
from typing import List, Optional, Dict, Tuple

# Pokemon data - simplified version of what would be in pokedata.py
POKEMON_DATA = [
    {"id": 1, "name": "Bulbasaur", "type1": "Grass", "type2": "Poison"},
    {"id": 4, "name": "Charmander", "type1": "Fire", "type2": None},
    {"id": 7, "name": "Squirtle", "type1": "Water", "type2": None},
    {"id": 25, "name": "Pikachu", "type1": "Electric", "type2": None},
    {"id": 54, "name": "Psyduck", "type1": "Water", "type2": None},
    {"id": 133, "name": "Eevee", "type1": "Normal", "type2": None},
    {"id": 150, "name": "Mewtwo", "type1": "Psychic", "type2": None},
    {"id": 151, "name": "Mew", "type1": "Psychic", "type2": None},
    {"id": 39, "name": "Jigglypuff", "type1": "Normal", "type2": "Fairy"},
    {"id": 143, "name": "Snorlax", "type1": "Normal", "type2": None},
    {"id": 129, "name": "Magikarp", "type1": "Water", "type2": None},
    {"id": 130, "name": "Gyarados", "type1": "Water", "type2": "Flying"},
    {"id": 94, "name": "Gengar", "type1": "Ghost", "type2": "Poison"},
]

class Pokemon:
    """Represents a Pokemon with its properties."""
    
    def __init__(self, id: int, name: str, type1: str, type2: str = None):
        self.id = id
        self.name = name
        self.type1 = type1
        self.type2 = type2
        self.is_selected = False
    
    def toggle_select(self):
        """Toggle the selection state of the Pokemon."""
        self.is_selected = not self.is_selected
        return self.is_selected
    
    def deselect(self):
        """Deselect the Pokemon."""
        self.is_selected = False
    
    def __str__(self):
        """String representation of the Pokemon."""
        types = f"{self.type1}"
        if self.type2:
            types += f"/{self.type2}"
        
        selected_marker = "✓" if self.is_selected else " "
        return f"{selected_marker} [{self.id:03d}] {self.name:<10} - {types}"

class GameState:
    """Manages the state of the Pokemon game."""
    
    def __init__(self):
        self.active_pokemon: Optional[Pokemon] = None
        self.bench_pokemon: List[Pokemon] = []
        self.reserve_pokemon: List[Pokemon] = []
        self.selected_pokemon: Optional[Pokemon] = None
        
        # Initialize with a set of Pokemon
        self._initialize_pokemon()
    
    def _initialize_pokemon(self):
        """Initialize with random Pokemon from the data."""
        # Shuffle the Pokemon data
        pokemon_data = POKEMON_DATA.copy()
        random.shuffle(pokemon_data)
        
        # Active Pokemon (1)
        active_data = pokemon_data.pop(0)
        self.active_pokemon = Pokemon(
            active_data["id"], 
            active_data["name"], 
            active_data["type1"], 
            active_data["type2"]
        )
        
        # Bench Pokemon (up to 5)
        for i in range(min(5, len(pokemon_data))):
            data = pokemon_data.pop(0)
            self.bench_pokemon.append(
                Pokemon(data["id"], data["name"], data["type1"], data["type2"])
            )
        
        # Reserve Pokemon (up to 7)
        for i in range(min(7, len(pokemon_data))):
            data = pokemon_data.pop(0)
            self.reserve_pokemon.append(
                Pokemon(data["id"], data["name"], data["type1"], data["type2"])
            )
    
    def select_pokemon(self, position: str, index: int) -> bool:
        """Select a Pokemon from a given position."""
        # Deselect any previously selected Pokemon
        if self.selected_pokemon:
            self.selected_pokemon.deselect()
        
        target_pokemon = None
        
        if position == "active" and index == 0:
            target_pokemon = self.active_pokemon
        elif position == "bench" and 0 <= index < len(self.bench_pokemon):
            target_pokemon = self.bench_pokemon[index]
        elif position == "reserve" and 0 <= index < len(self.reserve_pokemon):
            target_pokemon = self.reserve_pokemon[index]
        
        if target_pokemon:
            is_selected = target_pokemon.toggle_select()
            self.selected_pokemon = target_pokemon if is_selected else None
            return True
        
        return False
    
    def swap_pokemon(self, position: str, index: int) -> bool:
        """Swap the selected Pokemon with another one."""
        if not self.selected_pokemon:
            return False
        
        target_pokemon = None
        target_position = None
        target_index = None
        
        # Identify the target Pokemon
        if position == "active" and index == 0:
            target_pokemon = self.active_pokemon
            target_position = "active"
            target_index = 0
        elif position == "bench" and 0 <= index < len(self.bench_pokemon):
            target_pokemon = self.bench_pokemon[index]
            target_position = "bench"
            target_index = index
        elif position == "reserve" and 0 <= index < len(self.reserve_pokemon):
            target_pokemon = self.reserve_pokemon[index]
            target_position = "reserve"
            target_index = index
        
        if not target_pokemon or target_pokemon == self.selected_pokemon:
            return False
        
        # Find the source Pokemon's position
        source_position = None
        source_index = None
        
        if self.active_pokemon == self.selected_pokemon:
            source_position = "active"
            source_index = 0
        else:
            try:
                source_index = self.bench_pokemon.index(self.selected_pokemon)
                source_position = "bench"
            except ValueError:
                try:
                    source_index = self.reserve_pokemon.index(self.selected_pokemon)
                    source_position = "reserve"
                except ValueError:
                    return False
        
        # Special case: Moving from reserve to bench
        if source_position == "reserve" and target_position == "bench":
            # Only swap if bench has space or we're replacing a bench Pokemon
            if len(self.bench_pokemon) < 5 or target_index < len(self.bench_pokemon):
                # Swap the Pokemon
                self.reserve_pokemon.remove(self.selected_pokemon)
                
                if target_index < len(self.bench_pokemon):
                    # Replace existing bench Pokemon
                    self.reserve_pokemon.append(self.bench_pokemon[target_index])
                    self.bench_pokemon[target_index] = self.selected_pokemon
                else:
                    # Add to bench
                    self.bench_pokemon.append(self.selected_pokemon)
            else:
                return False
        
        # Special case: Moving from bench to active
        elif source_position == "bench" and target_position == "active":
            # Swap active with bench
            temp = self.active_pokemon
            self.active_pokemon = self.selected_pokemon
            self.bench_pokemon[source_index] = temp
        
        # Special case: Moving from active to bench
        elif source_position == "active" and target_position == "bench":
            # Swap bench with active
            temp = self.bench_pokemon[target_index]
            self.bench_pokemon[target_index] = self.active_pokemon
            self.active_pokemon = temp
        
        # Deselect the Pokemon
        self.selected_pokemon.deselect()
        self.selected_pokemon = None
        
        return True

class TextInterface:
    """Text-based interface for the Pokemon game."""
    
    def __init__(self, game_state: GameState):
        self.game_state = game_state
    
    def display(self):
        """Display the current game state."""
        self._clear_screen()
        
        # Title
        print("\n" + "="*50)
        print("POKEMON GAME (TEXT VERSION)".center(50))
        print("="*50 + "\n")
        
        # Active Pokemon
        print("ACTIVE POKEMON:")
        print("-" * 40)
        if self.game_state.active_pokemon:
            print(f"[0] {self.game_state.active_pokemon}")
        else:
            print("(No active Pokemon)")
        print()
        
        # Bench Pokemon
        print("BENCH POKEMON:")
        print("-" * 40)
        if self.game_state.bench_pokemon:
            for i, pokemon in enumerate(self.game_state.bench_pokemon):
                print(f"[{i}] {pokemon}")
        else:
            print("(No Pokemon on bench)")
        print()
        
        # Reserve Pokemon
        print("RESERVE POKEMON:")
        print("-" * 40)
        if self.game_state.reserve_pokemon:
            for i, pokemon in enumerate(self.game_state.reserve_pokemon):
                print(f"[{i}] {pokemon}")
        else:
            print("(No Pokemon in reserve)")
        print()
        
        # Selected Pokemon
        if self.game_state.selected_pokemon:
            print("SELECTED: " + str(self.game_state.selected_pokemon))
        
        print("\n" + "-"*50)
    
    def _clear_screen(self):
        """Clear the screen for better readability."""
        print("\n" * 2)  # Simple clear method that works in most terminals
    
    def get_command(self) -> Tuple[str, str, int]:
        """Get a command from the user."""
        print("\nCOMMANDS:")
        print("  select <position> <index>  - Select a Pokemon")
        print("  swap <position> <index>    - Swap with selected Pokemon")
        print("  quit                      - Exit the game")
        
        try:
            cmd_input = input("\nEnter command: ").strip().lower().split()
            
            if not cmd_input:
                return ("invalid", "", 0)
            
            command = cmd_input[0]
            
            if command == "quit":
                return ("quit", "", 0)
            
            if command not in ["select", "swap"] or len(cmd_input) < 3:
                return ("invalid", "", 0)
            
            position = cmd_input[1]
            if position not in ["active", "bench", "reserve"]:
                return ("invalid", "", 0)
            
            try:
                index = int(cmd_input[2])
                return (command, position, index)
            except ValueError:
                return ("invalid", "", 0)
            
        except Exception:
            return ("invalid", "", 0)

def main():
    """Main game loop."""
    # Initialize game state
    game_state = GameState()
    
    # Initialize text interface
    interface = TextInterface(game_state)
    
    # Game loop
    running = True
    while running:
        # Display the current state
        interface.display()
        
        # Get command from user
        command, position, index = interface.get_command()
        
        # Process command
        if command == "quit":
            running = False
        elif command == "select":
            success = game_state.select_pokemon(position, index)
            if not success:
                print("Invalid selection!")
                time.sleep(1)
        elif command == "swap":
            if not game_state.selected_pokemon:
                print("You must select a Pokemon first!")
                time.sleep(1)
            else:
                success = game_state.swap_pokemon(position, index)
                if not success:
                    print("Invalid swap!")
                    time.sleep(1)
        else:
            print("Invalid command! Try again.")
            time.sleep(1)
    
    print("\nThanks for playing!")

if __name__ == "__main__":
    main()