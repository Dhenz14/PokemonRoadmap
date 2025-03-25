"""
Pokémon Game - Web Version
This app creates a web-based Pokémon game with active, bench, and reserve sections.
It uses the PokeAPI for authentic Pokémon sprites.
"""

from flask import Flask, render_template, request, jsonify, session
import random
import os
import json
from assets.pokedata import POKEMON_DATA

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Ensure the templates and static directories exist
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

class Pokemon:
    """Represents a single Pokémon with its properties"""
    
    def __init__(self, id, name, type1, type2=None):
        self.id = id                  # Pokémon National Dex number
        self.name = name              # Pokémon name
        self.type1 = type1            # Primary type
        self.type2 = type2            # Secondary type (optional)
        self.selected = False         # Selection state for UI
    
    def to_dict(self):
        """Convert the Pokémon to a dictionary for JSON serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'type1': self.type1,
            'type2': self.type2,
            'selected': self.selected
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a Pokémon from a dictionary"""
        pokemon = cls(
            id=data['id'],
            name=data['name'],
            type1=data['type1'],
            type2=data.get('type2')
        )
        pokemon.selected = data.get('selected', False)
        return pokemon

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
            self.selected_pokemon.selected = False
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
            self.selected_pokemon.selected = True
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
            self.selected_pokemon.selected = False
        self.selected_pokemon = None
        self.selected_position = None
        self.selected_index = -1
        
        return True
    
    def to_dict(self):
        """Convert the game state to a dictionary for JSON serialization"""
        return {
            'active_pokemon': self.active_pokemon.to_dict() if self.active_pokemon else None,
            'bench_pokemon': [pokemon.to_dict() for pokemon in self.bench_pokemon],
            'reserve_pokemon': [pokemon.to_dict() for pokemon in self.reserve_pokemon],
            'selected_position': self.selected_position,
            'selected_index': self.selected_index
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a game state from a dictionary"""
        game_state = cls.__new__(cls)  # Create without calling __init__
        
        # Set up the Pokémon collections
        game_state.active_pokemon = Pokemon.from_dict(data['active_pokemon']) if data['active_pokemon'] else None
        game_state.bench_pokemon = [Pokemon.from_dict(pokemon) for pokemon in data['bench_pokemon']]
        game_state.reserve_pokemon = [Pokemon.from_dict(pokemon) for pokemon in data['reserve_pokemon']]
        
        # Set up the selection state
        game_state.selected_position = data['selected_position']
        game_state.selected_index = data['selected_index']
        
        # Set the selected Pokémon
        game_state.selected_pokemon = None
        if game_state.selected_position == 'active' and game_state.active_pokemon:
            game_state.selected_pokemon = game_state.active_pokemon
        elif game_state.selected_position == 'bench' and 0 <= game_state.selected_index < len(game_state.bench_pokemon):
            game_state.selected_pokemon = game_state.bench_pokemon[game_state.selected_index]
        elif game_state.selected_position == 'reserve' and 0 <= game_state.selected_index < len(game_state.reserve_pokemon):
            game_state.selected_pokemon = game_state.reserve_pokemon[game_state.selected_index]
        
        return game_state

def get_game_state():
    """Get the game state from the session, or create a new one if it doesn't exist"""
    if 'game_state' not in session:
        session['game_state'] = json.dumps(GameState().to_dict())
    
    return GameState.from_dict(json.loads(session['game_state']))

def save_game_state(game_state):
    """Save the game state to the session"""
    session['game_state'] = json.dumps(game_state.to_dict())

@app.route('/')
def index():
    """The main page of the Pokémon game"""
    return render_template('index.html')

@app.route('/api/game-state')
def api_game_state():
    """Get the current game state"""
    game_state = get_game_state()
    return jsonify(game_state.to_dict())

@app.route('/api/select', methods=['POST'])
def api_select():
    """Select a Pokémon"""
    data = request.get_json()
    position = data.get('position')
    index = data.get('index')
    
    game_state = get_game_state()
    success = game_state.select_pokemon(position, int(index))
    save_game_state(game_state)
    
    return jsonify({'success': success, 'game_state': game_state.to_dict()})

@app.route('/api/swap', methods=['POST'])
def api_swap():
    """Swap the selected Pokémon with another one"""
    data = request.get_json()
    position = data.get('position')
    index = data.get('index')
    
    game_state = get_game_state()
    success = game_state.swap_pokemon(position, int(index))
    save_game_state(game_state)
    
    return jsonify({'success': success, 'game_state': game_state.to_dict()})

@app.route('/api/reset', methods=['POST'])
def api_reset():
    """Reset the game state"""
    session.pop('game_state', None)
    return jsonify({'success': True, 'game_state': get_game_state().to_dict()})

# Create the HTML template for the game
@app.route('/templates/index.html')
def get_index_template():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)