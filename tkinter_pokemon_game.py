"""
Pokémon Game with Tkinter
This game allows you to manage Pokémon with an active slot, bench, and reserve sections.
Using Tkinter for better compatibility with cloud environments.
"""

import tkinter as tk
from tkinter import ttk, font
import random
import os
from assets.pokedata import POKEMON_DATA, TYPE_COLORS, COLORS

class Pokemon:
    """Represents a single Pokémon with its properties"""
    
    def __init__(self, id, name, sprite_index, type1, type2=None):
        self.id = id                  # Pokémon National Dex number
        self.name = name              # Pokémon name
        self.sprite_index = sprite_index  # Index in sprite sheet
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
        """Get the RGB color for the Pokémon's primary type"""
        return TYPE_COLORS.get(self.type1, (200, 200, 200))
    
    def get_type_color_hex(self):
        """Get the hex color for the Pokémon's primary type"""
        rgb = self.get_type_color()
        return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'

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

class PokemonCardFrame(tk.Frame):
    """A frame representing a Pokémon card"""
    
    def __init__(self, parent, pokemon, position, index, on_click_callback=None):
        # Get the background color from the Pokémon's type
        bg_color = pokemon.get_type_color_hex()
        
        # Initialize the frame
        super().__init__(parent, width=100, height=120, 
                         bg=bg_color, bd=2, relief=tk.RAISED)
        self.pack_propagate(False)  # Prevent the frame from shrinking to fit content
        
        # Store the Pokémon and position information
        self.pokemon = pokemon
        self.position = position
        self.index = index
        self.on_click_callback = on_click_callback
        
        # Create the UI elements
        self._create_widgets()
        
        # Bind click events
        self.bind("<Button-1>", self._on_click)
        for child in self.winfo_children():
            child.bind("<Button-1>", self._on_click)
    
    def _create_widgets(self):
        """Create the widgets for the Pokémon card"""
        # Create a frame for the Pokémon name with a darker background
        name_frame = tk.Frame(self, bg=self._darken_color(self.pokemon.get_type_color_hex()))
        name_frame.pack(side=tk.TOP, fill=tk.X)
        
        # Add the Pokémon ID
        id_label = tk.Label(name_frame, text=f"#{self.pokemon.id}", 
                           bg=name_frame["bg"], fg="white")
        id_label.pack(side=tk.LEFT, padx=3)
        
        # Add the Pokémon name
        name_label = tk.Label(name_frame, text=self.pokemon.name, 
                             bg=name_frame["bg"], fg="white")
        name_label.pack(side=tk.RIGHT, padx=3)
        
        # Add a placeholder for the sprite (just a label with the first letter)
        sprite_size = 64
        sprite_frame = tk.Frame(self, width=sprite_size, height=sprite_size,
                               bg=self["bg"])
        sprite_frame.pack(side=tk.TOP, pady=5)
        sprite_frame.pack_propagate(False)
        
        sprite_label = tk.Label(sprite_frame, text=self.pokemon.name[0], 
                               font=("Arial", 36, "bold"),
                               bg=sprite_frame["bg"], fg="white")
        sprite_label.pack(expand=True)
        
        # Add the Pokémon types
        type_frame = tk.Frame(self, bg=self["bg"])
        type_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        type1_label = tk.Label(type_frame, text=self.pokemon.type1, 
                              bg=self._get_type_label_color(self.pokemon.type1), 
                              fg="white", font=("Arial", 8), padx=3, pady=1)
        type1_label.pack(side=tk.LEFT, padx=3)
        
        if self.pokemon.type2:
            type2_label = tk.Label(type_frame, text=self.pokemon.type2, 
                                  bg=self._get_type_label_color(self.pokemon.type2), 
                                  fg="white", font=("Arial", 8), padx=3, pady=1)
            type2_label.pack(side=tk.RIGHT, padx=3)
    
    def _darken_color(self, hex_color):
        """Darken a hex color by 20%"""
        # Convert hex to RGB
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        
        # Darken by 20%
        r = max(0, int(r * 0.8))
        g = max(0, int(g * 0.8))
        b = max(0, int(b * 0.8))
        
        # Convert back to hex
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def _get_type_label_color(self, type_name):
        """Get a hex color for a type label"""
        rgb = TYPE_COLORS.get(type_name, (150, 150, 150))
        return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'
    
    def _on_click(self, event):
        """Handle click events on the card"""
        if self.on_click_callback:
            self.on_click_callback(self.position, self.index)
    
    def update_selection(self):
        """Update the card appearance based on selection state"""
        if self.pokemon.selected:
            self.config(bd=4, relief=tk.RAISED)
        else:
            self.config(bd=2, relief=tk.RAISED)

class PokemonGameTk:
    """Main game class for the Tkinter Pokémon game"""
    
    def __init__(self):
        # Create the main window
        self.root = tk.Tk()
        self.root.title("Pokémon Game")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        
        # Create game state
        self.game_state = GameState()
        
        # Create UI
        self._create_widgets()
        
        # Start the game loop
        self.root.mainloop()
    
    def _create_widgets(self):
        """Create all UI widgets"""
        # Create a main frame
        self.main_frame = tk.Frame(self.root, bg="#f0f0ff")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Add a title
        title_label = tk.Label(self.main_frame, text="Pokémon Game", 
                              font=("Arial", 24, "bold"), bg="#f0f0ff")
        title_label.pack(pady=10)
        
        # Create frames for different sections
        self._create_active_section()
        self._create_bench_section()
        self._create_reserve_section()
        
        # Create info section
        self._create_info_section()
        
        # Refresh the display
        self._refresh_display()
    
    def _create_active_section(self):
        """Create the active Pokémon section"""
        # Create a frame for the active section
        active_frame = tk.Frame(self.main_frame, bg="#b4dcff", bd=2, relief=tk.RIDGE,
                               width=750, height=150)
        active_frame.pack(pady=10, padx=20)
        active_frame.pack_propagate(False)
        
        # Add a label
        label = tk.Label(active_frame, text="ACTIVE POKÉMON", font=("Arial", 12, "bold"),
                        bg="#b4dcff", fg="#00008b")
        label.pack(pady=5)
        
        # Create a frame to hold the Pokémon card
        self.active_card_holder = tk.Frame(active_frame, bg="#b4dcff")
        self.active_card_holder.pack(expand=True)
    
    def _create_bench_section(self):
        """Create the bench Pokémon section"""
        # Create a frame for the bench section
        bench_frame = tk.Frame(self.main_frame, bg="#c8f0c8", bd=2, relief=tk.RIDGE,
                              width=750, height=150)
        bench_frame.pack(pady=10, padx=20)
        bench_frame.pack_propagate(False)
        
        # Add a label
        label = tk.Label(bench_frame, text="BENCH POKÉMON", font=("Arial", 12, "bold"),
                        bg="#c8f0c8", fg="#006400")
        label.pack(pady=5)
        
        # Create a frame to hold the Pokémon cards
        self.bench_cards_holder = tk.Frame(bench_frame, bg="#c8f0c8")
        self.bench_cards_holder.pack(expand=True)
    
    def _create_reserve_section(self):
        """Create the reserve Pokémon section"""
        # Create a frame for the reserve section
        reserve_frame = tk.Frame(self.main_frame, bg="#ffdcdc", bd=2, relief=tk.RIDGE,
                                width=750, height=150)
        reserve_frame.pack(pady=10, padx=20)
        reserve_frame.pack_propagate(False)
        
        # Add a label
        label = tk.Label(reserve_frame, text="RESERVE POKÉMON", font=("Arial", 12, "bold"),
                        bg="#ffdcdc", fg="#8b0000")
        label.pack(pady=5)
        
        # Create a frame to hold the Pokémon cards
        self.reserve_cards_holder = tk.Frame(reserve_frame, bg="#ffdcdc")
        self.reserve_cards_holder.pack(expand=True)
    
    def _create_info_section(self):
        """Create the information section"""
        # Create a frame for the info section
        info_frame = tk.Frame(self.main_frame, bg="#f0f0ff", bd=1, relief=tk.RIDGE)
        info_frame.pack(fill=tk.X, pady=5, padx=20)
        
        # Add instructions
        instructions = [
            "Instructions:",
            "1. Click a Pokémon to select it",
            "2. Click another Pokémon to swap positions",
            "3. Close the window to quit"
        ]
        
        for instruction in instructions:
            label = tk.Label(info_frame, text=instruction, bg="#f0f0ff", anchor=tk.W)
            label.pack(fill=tk.X, padx=10, pady=1)
        
        # Create a label for selected Pokémon info
        self.selected_label = tk.Label(info_frame, text="", bg="#f0f0ff", fg="#0000ff")
        self.selected_label.pack(fill=tk.X, padx=10, pady=5)
    
    def _refresh_display(self):
        """Refresh the display with the current game state"""
        # Clear all card holders
        for widget in self.active_card_holder.winfo_children():
            widget.destroy()
        
        for widget in self.bench_cards_holder.winfo_children():
            widget.destroy()
        
        for widget in self.reserve_cards_holder.winfo_children():
            widget.destroy()
        
        # Display active Pokémon
        if self.game_state.active_pokemon:
            card = PokemonCardFrame(
                self.active_card_holder,
                self.game_state.active_pokemon,
                "active",
                0,
                self._on_card_click
            )
            card.pack(side=tk.LEFT, padx=5)
            card.update_selection()
        
        # Display bench Pokémon
        for i, pokemon in enumerate(self.game_state.bench_pokemon):
            card = PokemonCardFrame(
                self.bench_cards_holder,
                pokemon,
                "bench",
                i,
                self._on_card_click
            )
            card.pack(side=tk.LEFT, padx=5)
            card.update_selection()
        
        # Display reserve Pokémon
        for i, pokemon in enumerate(self.game_state.reserve_pokemon):
            card = PokemonCardFrame(
                self.reserve_cards_holder,
                pokemon,
                "reserve",
                i,
                self._on_card_click
            )
            card.pack(side=tk.LEFT, padx=5)
            card.update_selection()
        
        # Update selected Pokémon info
        if self.game_state.selected_pokemon:
            self.selected_label.config(
                text=f"Selected: {self.game_state.selected_pokemon.name} " + 
                     f"(#{self.game_state.selected_pokemon.id}) " +
                     f"from {self.game_state.selected_position.upper()}"
            )
        else:
            self.selected_label.config(text="No Pokémon selected")
    
    def _on_card_click(self, position, index):
        """Handle click events on Pokémon cards"""
        if self.game_state.selected_pokemon:
            # If a Pokémon is already selected, try to swap
            success = self.game_state.swap_pokemon(position, index)
        else:
            # Otherwise, select the clicked Pokémon
            success = self.game_state.select_pokemon(position, index)
        
        # Refresh the display regardless of the result
        self._refresh_display()

if __name__ == "__main__":
    PokemonGameTk()