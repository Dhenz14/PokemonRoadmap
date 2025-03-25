"""
Pokémon Game (ASCII Art Version)
This game allows you to manage Pokémon with an active slot, bench, and reserve sections.
Using colorful ASCII art for maximum compatibility.
"""

import random
import os
import sys
import time
from assets.pokedata import POKEMON_DATA, TYPE_COLORS

# Check if we're running in a terminal that supports ANSI colors
try:
    # Windows specific - check if colorama is available to enable ANSI colors
    try:
        import colorama
        colorama.init()
    except ImportError:
        pass
    
    # Use ANSI escape codes for colors
    ANSI_RESET = "\033[0m"
    ANSI_BOLD = "\033[1m"
    ANSI_BLACK = "\033[30m"
    ANSI_RED = "\033[31m"
    ANSI_GREEN = "\033[32m"
    ANSI_YELLOW = "\033[33m"
    ANSI_BLUE = "\033[34m"
    ANSI_MAGENTA = "\033[35m"
    ANSI_CYAN = "\033[36m"
    ANSI_WHITE = "\033[37m"
    ANSI_BG_BLACK = "\033[40m"
    ANSI_BG_RED = "\033[41m"
    ANSI_BG_GREEN = "\033[42m"
    ANSI_BG_YELLOW = "\033[43m"
    ANSI_BG_BLUE = "\033[44m"
    ANSI_BG_MAGENTA = "\033[45m"
    ANSI_BG_CYAN = "\033[46m"
    ANSI_BG_WHITE = "\033[47m"
    
    # Check if colors work
    USE_COLORS = True
except:
    # Fallback to no colors
    ANSI_RESET = ""
    ANSI_BOLD = ""
    ANSI_BLACK = ""
    ANSI_RED = ""
    ANSI_GREEN = ""
    ANSI_YELLOW = ""
    ANSI_BLUE = ""
    ANSI_MAGENTA = ""
    ANSI_CYAN = ""
    ANSI_WHITE = ""
    ANSI_BG_BLACK = ""
    ANSI_BG_RED = ""
    ANSI_BG_GREEN = ""
    ANSI_BG_BLUE = ""
    ANSI_BG_YELLOW = ""
    ANSI_BG_MAGENTA = ""
    ANSI_BG_CYAN = ""
    ANSI_BG_WHITE = ""
    USE_COLORS = False

# ASCII Art Pokemon sprites (first letter of name in a box)
def get_ascii_sprite(pokemon):
    first_letter = pokemon.name[0]
    return [
        "┌───────┐",
        f"│       │",
        f"│   {first_letter}   │",
        f"│       │",
        "└───────┘"
    ]

class Pokemon:
    """Represents a single Pokémon with its properties"""
    
    def __init__(self, id, name, type1, type2=None):
        self.id = id                  # Pokémon National Dex number
        self.name = name              # Pokémon name
        self.type1 = type1            # Primary type
        self.type2 = type2            # Secondary type (optional)
        self.selected = False         # Selection state for UI
        
    def toggle_select(self):
        """Toggle the selection state of the Pokémon"""
        self.selected = not self.selected
        return self.selected
        
    def deselect(self):
        """Deselect the Pokémon"""
        self.selected = False
        
    def get_type_color(self):
        """Get the ANSI color for the Pokémon's primary type"""
        type_to_color = {
            "Normal": ANSI_WHITE,
            "Fire": ANSI_RED,
            "Water": ANSI_BLUE,
            "Electric": ANSI_YELLOW,
            "Grass": ANSI_GREEN,
            "Ice": ANSI_CYAN,
            "Fighting": ANSI_RED,
            "Poison": ANSI_MAGENTA,
            "Ground": ANSI_YELLOW,
            "Flying": ANSI_CYAN,
            "Psychic": ANSI_MAGENTA,
            "Bug": ANSI_GREEN,
            "Rock": ANSI_YELLOW,
            "Ghost": ANSI_MAGENTA,
            "Dragon": ANSI_BLUE,
            "Dark": ANSI_BLACK,
            "Steel": ANSI_WHITE,
            "Fairy": ANSI_MAGENTA
        }
        return type_to_color.get(self.type1, ANSI_WHITE)
        
    def get_display_id(self):
        """Get the display ID with leading zeros"""
        return f"{self.id:03d}"
    
    def display(self, index=None, highlight=False):
        """Display the Pokémon as ASCII art"""
        sprite = get_ascii_sprite(self)
        
        # Add highlighting for selected Pokémon
        bg_color = ""
        if self.selected:
            bg_color = ANSI_BG_YELLOW
        elif highlight:
            bg_color = ANSI_BG_CYAN
            
        # Get type color
        type_color = self.get_type_color() if USE_COLORS else ""
        
        # Build the display
        display = []
        
        # Top line with ID
        id_str = f"[{self.get_display_id()}]"
        display.append(f"{bg_color}{type_color}{id_str}{ANSI_RESET}")
        
        # Sprite
        for line in sprite:
            display.append(f"{bg_color}{type_color}{line}{ANSI_RESET}")
        
        # Name
        name_line = f"{self.name}"
        display.append(f"{bg_color}{type_color}{name_line}{ANSI_RESET}")
        
        # Types
        type_line = f"{self.type1}"
        if self.type2:
            type_line += f"/{self.type2}"
        display.append(f"{bg_color}{type_color}{type_line}{ANSI_RESET}")
        
        # Add index if provided
        if index is not None:
            # Prepend index to first line
            display[0] = f"{index}: {display[0]}"
        
        return display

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

class ASCIIInterface:
    """ASCII interface for the Pokémon game"""
    
    def __init__(self, game_state):
        self.game_state = game_state
        
    def clear_screen(self):
        """Clear the screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def display(self):
        """Display the current game state"""
        self.clear_screen()
        
        # Title
        title = "POKÉMON GAME (ASCII ART VERSION)"
        title_border = "=" * len(title)
        
        print(f"\n{ANSI_BOLD}{title}{ANSI_RESET}")
        print(title_border)
        
        # Active Pokémon section
        print(f"\n{ANSI_BOLD}{ANSI_BLUE}ACTIVE POKÉMON:{ANSI_RESET}")
        print(f"{ANSI_BLUE}{'-' * 40}{ANSI_RESET}")
        
        active_display = self.game_state.active_pokemon.display()
        for line in active_display:
            print(line)
        
        # Bench Pokémon section
        print(f"\n{ANSI_BOLD}{ANSI_GREEN}BENCH POKÉMON:{ANSI_RESET}")
        print(f"{ANSI_GREEN}{'-' * 40}{ANSI_RESET}")
        
        # Get all bench Pokémon displays
        bench_displays = []
        for i, pokemon in enumerate(self.game_state.bench_pokemon):
            bench_displays.append(pokemon.display(index=i))
        
        # Print bench Pokémon side by side (for each line of the display)
        if bench_displays:
            for line_idx in range(len(bench_displays[0])):
                line = ""
                for pokemon_display in bench_displays:
                    line += pokemon_display[line_idx] + "  "
                print(line)
        else:
            print("No Pokémon on bench")
        
        # Reserve Pokémon section
        print(f"\n{ANSI_BOLD}{ANSI_RED}RESERVE POKÉMON:{ANSI_RESET}")
        print(f"{ANSI_RED}{'-' * 40}{ANSI_RESET}")
        
        # Get all reserve Pokémon displays
        reserve_displays = []
        for i, pokemon in enumerate(self.game_state.reserve_pokemon):
            reserve_displays.append(pokemon.display(index=i))
        
        # Print reserve Pokémon side by side (for each line of the display)
        if reserve_displays:
            for line_idx in range(len(reserve_displays[0])):
                line = ""
                for pokemon_display in reserve_displays:
                    line += pokemon_display[line_idx] + "  "
                print(line)
        else:
            print("No Pokémon in reserve")
        
        # Selected Pokémon info
        if self.game_state.selected_pokemon:
            print(f"\n{ANSI_BOLD}{ANSI_YELLOW}Selected: " +
                  f"{self.game_state.selected_pokemon.name} " +
                  f"from {self.game_state.selected_position}{ANSI_RESET}")
        
        # Instructions
        print(f"\n{ANSI_BOLD}COMMANDS:{ANSI_RESET}")
        print("  select <position> <index>  - Select a Pokémon")
        print("  swap <position> <index>    - Swap with selected Pokémon")
        print("  quit                      - Exit the game")
    
    def get_command(self):
        """Get a command from the user"""
        try:
            cmd_input = input(f"\n{ANSI_BOLD}Enter command: {ANSI_RESET}")
            cmd_parts = cmd_input.lower().split()
            
            if not cmd_parts:
                return None
            
            command = cmd_parts[0]
            
            if command == "quit":
                return ("quit", None, None)
            
            if len(cmd_parts) < 3:
                return None
            
            position = cmd_parts[1]
            try:
                index = int(cmd_parts[2])
            except ValueError:
                return None
            
            if position not in ["active", "bench", "reserve"]:
                return None
            
            return (command, position, index)
        except EOFError:
            return ("quit", None, None)

def main():
    """Main game loop"""
    # Create game state and interface
    game_state = GameState()
    interface = ASCIIInterface(game_state)
    
    while True:
        # Display the current state
        interface.display()
        
        # Get command
        command = interface.get_command()
        
        if not command:
            print(f"{ANSI_RED}Invalid command. Try again.{ANSI_RESET}")
            time.sleep(1)
            continue
        
        cmd_type, position, index = command
        
        # Process command
        if cmd_type == "quit":
            print(f"{ANSI_YELLOW}Thanks for playing!{ANSI_RESET}")
            break
        elif cmd_type == "select":
            success = game_state.select_pokemon(position, index)
            if not success:
                print(f"{ANSI_RED}Invalid selection.{ANSI_RESET}")
                time.sleep(1)
        elif cmd_type == "swap":
            if not game_state.selected_pokemon:
                print(f"{ANSI_RED}No Pokémon selected. Select a Pokémon first.{ANSI_RESET}")
                time.sleep(1)
            else:
                success = game_state.swap_pokemon(position, index)
                if not success:
                    print(f"{ANSI_RED}Invalid swap.{ANSI_RESET}")
                    time.sleep(1)

if __name__ == "__main__":
    main()