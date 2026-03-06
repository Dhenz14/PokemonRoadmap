"""
Pokémon Game - Web Version with Battle System
This app creates a web-based Pokémon game with active, bench, reserve sections,
and a battle system against an AI opponent.
It uses the PokeAPI for authentic Pokémon sprites.
"""

from flask import Flask, render_template, request, jsonify, session, url_for, redirect
import random
import os
import json
from assets.pokedata import POKEMON_DATA
from models import db, PokemonModel, PlayerPokemon, OpponentPokemon, Game, Move, Player, pokemon_moves
from battle_system import BattleSystem
import datetime
import logging

# Initialize app
app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///pokemon_game.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 280,
    'pool_timeout': 20,
    'pool_pre_ping': True,
    'pool_size': 5,
    'max_overflow': 10,
    'connect_args': {
        'connect_timeout': 10,
        'application_name': 'pokemon_game_app'
    }
}

# Initialize database
db.init_app(app)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure the templates and static directories exist
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

# Initialize function to run before the first request
# Use with_app_context for newer Flask versions
def create_tables_and_initialize():
    """Create database tables and initialize game data"""
    db.create_all()
    
    # Initialize Pokémon database if empty
    if PokemonModel.query.count() == 0:
        logger.info("Initializing Pokémon database...")
        for poke_data in POKEMON_DATA:
            pokemon = PokemonModel(
                pokedex_id=poke_data["id"],
                name=poke_data["name"],
                type1=poke_data["type1"],
                type2=poke_data.get("type2")
            )
            db.session.add(pokemon)
        db.session.commit()
        logger.info(f"Added {len(POKEMON_DATA)} Pokémon to the database")
    
    # Initialize moves
    BattleSystem.initialize_battle_moves()
    
    # Assign moves to Pokémon
    BattleSystem.assign_moves_to_pokemon()
    
    logger.info("Database initialization complete")

# Register a function to run before the first request
@app.route('/init-db')
def init_db_route():
    create_tables_and_initialize()
    return "Database initialized successfully!"

# Initialize database tables on app startup
with app.app_context():
    create_tables_and_initialize()

# Legacy Pokemon class for backward compatibility
class Pokemon:
    """Represents a single Pokémon with its properties (legacy version)"""
    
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

# Legacy GameState class for backward compatibility
class GameState:
    """Manages the state of the Pokémon game (legacy version)"""
    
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

def get_or_create_player():
    """Get the current player or create a new one"""
    if 'player_id' not in session:
        # Create a new player with a random username
        username = f"Player_{random.randint(1000, 9999)}"
        player = Player(username=username)
        db.session.add(player)
        db.session.commit()
        session['player_id'] = player.id
    
    return Player.query.get(session['player_id'])

def initialize_player_pokemon(player_id):
    """Initialize player's Pokémon if they don't exist"""
    # Check if player already has Pokémon
    if PlayerPokemon.query.filter_by(player_id=player_id).count() > 0:
        return
    
    # Get random Pokémon from the database for the player
    pokemon_list = PokemonModel.query.order_by(db.func.random()).limit(13).all()
    
    if not pokemon_list:
        return
    
    # Create active Pokémon
    active = PlayerPokemon(
        pokemon_id=pokemon_list[0].id,
        position='active',
        position_index=0,
        player_id=player_id
    )
    db.session.add(active)
    
    # Create bench Pokémon
    for i in range(1, 6):
        bench = PlayerPokemon(
            pokemon_id=pokemon_list[i].id,
            position='bench',
            position_index=i-1,
            player_id=player_id
        )
        db.session.add(bench)
    
    # Create reserve Pokémon
    for i in range(6, 13):
        reserve = PlayerPokemon(
            pokemon_id=pokemon_list[i].id,
            position='reserve',
            position_index=i-6,
            player_id=player_id
        )
        db.session.add(reserve)
    
    # Commit changes
    db.session.commit()

def get_or_create_game(player_id):
    """Get the active game or create a new one"""
    # Look for an active game
    game = Game.query.filter_by(player_id=player_id, status='active').first()
    
    # Create a new game if none exists
    if not game:
        game = Game(player_id=player_id)
        db.session.add(game)
        db.session.commit()
        
        # Initialize opponent for the new game
        BattleSystem.initialize_opponent(game.id)
    
    return game

def get_player_pokemon(player_id):
    """Get all of a player's Pokémon organized by position"""
    active = PlayerPokemon.query.filter_by(player_id=player_id, position='active').first()
    bench = PlayerPokemon.query.filter_by(player_id=player_id, position='bench').order_by(PlayerPokemon.position_index).all()
    reserve = PlayerPokemon.query.filter_by(player_id=player_id, position='reserve').order_by(PlayerPokemon.position_index).all()
    
    return {
        'active': active,
        'bench': bench,
        'reserve': reserve
    }

def get_opponent_pokemon(game_id):
    """Get all of an opponent's Pokémon organized by position"""
    active = OpponentPokemon.query.filter_by(game_id=game_id, position='active').first()
    bench = OpponentPokemon.query.filter_by(game_id=game_id, position='bench').order_by(OpponentPokemon.position_index).all()
    
    return {
        'active': active,
        'bench': bench
    }

@app.route('/')
def index():
    """The main page of the Pokémon game"""
    return render_template('index.html')

@app.route('/battle')
def battle():
    """The battle page of the Pokémon game"""
    return render_template('battle.html')

@app.route('/api/game-state')
def api_game_state():
    """Get the current game state (legacy)"""
    game_state = get_game_state()
    return jsonify(game_state.to_dict())

@app.route('/api/select', methods=['POST'])
def api_select():
    """Select a Pokémon (legacy)"""
    data = request.get_json()
    position = data.get('position')
    index = data.get('index')
    
    game_state = get_game_state()
    success = game_state.select_pokemon(position, int(index))
    save_game_state(game_state)
    
    return jsonify({'success': success, 'game_state': game_state.to_dict()})

@app.route('/api/swap', methods=['POST'])
def api_swap():
    """Swap the selected Pokémon with another one (legacy)"""
    data = request.get_json()
    position = data.get('position')
    index = data.get('index')
    
    game_state = get_game_state()
    success = game_state.swap_pokemon(position, int(index))
    save_game_state(game_state)
    
    return jsonify({'success': success, 'game_state': game_state.to_dict()})

@app.route('/api/reset', methods=['POST'])
def api_reset():
    """Reset the game state (legacy)"""
    session.pop('game_state', None)
    return jsonify({'success': True, 'game_state': get_game_state().to_dict()})

@app.route('/api/player-pokemon')
def api_player_pokemon():
    """Get the player's Pokémon"""
    player = get_or_create_player()
    initialize_player_pokemon(player.id)
    
    pokemon = get_player_pokemon(player.id)
    
    return jsonify({
        'active': pokemon['active'].to_dict() if pokemon['active'] else None,
        'bench': [p.to_dict() for p in pokemon['bench']],
        'reserve': [p.to_dict() for p in pokemon['reserve']],
        'selected': {
            'id': None,
            'position': None,
            'index': None
        }
    })

@app.route('/api/db-select', methods=['POST'])
def api_db_select():
    """Select a Pokémon using the database"""
    data = request.get_json()
    position = data.get('position')
    index = int(data.get('index', 0))
    
    player = get_or_create_player()
    
    # Clear any previous selections
    PlayerPokemon.query.filter_by(player_id=player.id, selected=True).update({'selected': False})
    
    # Select the new Pokémon
    if position == 'active':
        pokemon = PlayerPokemon.query.filter_by(player_id=player.id, position='active').first()
        if pokemon:
            pokemon.selected = True
            db.session.commit()
    elif position == 'bench':
        pokemon = PlayerPokemon.query.filter_by(player_id=player.id, position='bench', position_index=index).first()
        if pokemon:
            pokemon.selected = True
            db.session.commit()
    elif position == 'reserve':
        pokemon = PlayerPokemon.query.filter_by(player_id=player.id, position='reserve', position_index=index).first()
        if pokemon:
            pokemon.selected = True
            db.session.commit()
    
    # Get updated Pokémon
    pokemon = get_player_pokemon(player.id)
    selected = PlayerPokemon.query.filter_by(player_id=player.id, selected=True).first()
    
    return jsonify({
        'success': selected is not None,
        'active': pokemon['active'].to_dict() if pokemon['active'] else None,
        'bench': [p.to_dict() for p in pokemon['bench']],
        'reserve': [p.to_dict() for p in pokemon['reserve']],
        'selected': {
            'id': selected.id if selected else None,
            'position': selected.position if selected else None,
            'index': selected.position_index if selected else None
        }
    })

@app.route('/api/db-swap', methods=['POST'])
def api_db_swap():
    """Swap the selected Pokémon with another one using the database"""
    data = request.get_json()
    position = data.get('position')
    index = int(data.get('index', 0))
    
    player = get_or_create_player()
    
    # Get the selected Pokémon
    selected = PlayerPokemon.query.filter_by(player_id=player.id, selected=True).first()
    if not selected:
        return jsonify({'success': False, 'message': 'No Pokémon selected'})
    
    # Get the target Pokémon
    target = None
    if position == 'active':
        target = PlayerPokemon.query.filter_by(player_id=player.id, position='active').first()
    elif position == 'bench':
        target = PlayerPokemon.query.filter_by(player_id=player.id, position='bench', position_index=index).first()
    elif position == 'reserve':
        target = PlayerPokemon.query.filter_by(player_id=player.id, position='reserve', position_index=index).first()
    
    if not target:
        return jsonify({'success': False, 'message': 'Target Pokémon not found'})
    
    # Don't swap with self
    if selected.id == target.id:
        return jsonify({'success': False, 'message': 'Cannot swap with self'})
    
    # Perform the swap based on positions
    if selected.position == 'active':
        if target.position == 'bench':
            # Swap active with bench
            selected.position = 'bench'
            selected.position_index = target.position_index
            target.position = 'active'
            target.position_index = 0
    
    elif selected.position == 'bench':
        if target.position == 'active':
            # Swap bench with active
            selected.position = 'active'
            selected.position_index = 0
            target.position = 'bench'
            target.position_index = selected.position_index
        elif target.position == 'bench':
            # Swap within bench
            selected_index = selected.position_index
            selected.position_index = target.position_index
            target.position_index = selected_index
    
    elif selected.position == 'reserve':
        if target.position == 'bench':
            # Swap reserve with bench
            selected.position = 'bench'
            selected.position_index = target.position_index
            target.position = 'reserve'
            target.position_index = selected.position_index
    
    # Deselect the Pokémon
    selected.selected = False
    
    # Commit changes
    db.session.commit()
    
    # Get updated Pokémon
    pokemon = get_player_pokemon(player.id)
    
    return jsonify({
        'success': True,
        'active': pokemon['active'].to_dict() if pokemon['active'] else None,
        'bench': [p.to_dict() for p in pokemon['bench']],
        'reserve': [p.to_dict() for p in pokemon['reserve']],
        'selected': {
            'id': None,
            'position': None,
            'index': None
        }
    })

@app.route('/api/battle-state')
def api_battle_state():
    """Get the current battle state"""
    try:
        player = get_or_create_player()
        # Ensure we have a valid session
        if not player:
            # Create a new player if there's an issue
            session.pop('player_id', None)
            player = get_or_create_player()
        
        initialize_player_pokemon(player.id)
        game = get_or_create_game(player.id)
        
        player_pokemon = get_player_pokemon(player.id)
        opponent_pokemon = get_opponent_pokemon(game.id)
        
        # Get moves for the active Pokémon
        active_pokemon = player_pokemon['active']
        moves_data = []
        
        if active_pokemon:
            try:
                pokemon = PokemonModel.query.get(active_pokemon.pokemon_id)
                if pokemon:
                    moves = Move.query.join(pokemon_moves).filter(pokemon_moves.c.pokemon_id == pokemon.id).all()
                    moves_data = [move.to_dict() for move in moves]
            except Exception as e:
                logger.error(f"Error retrieving moves: {e}")
        
        db.session.commit()  # Ensure all queries are committed
        
        return jsonify({
            'game': game.to_dict(),
            'player': {
                'active': player_pokemon['active'].to_dict() if player_pokemon['active'] else None,
                'bench': [p.to_dict() for p in player_pokemon['bench']],
                'moves': moves_data
            },
            'opponent': {
                'active': opponent_pokemon['active'].to_dict() if opponent_pokemon['active'] else None,
                'bench': [p.to_dict() for p in opponent_pokemon['bench']]
            }
        })
    except Exception as e:
        logger.error(f"Error getting battle state: {e}")
        # Return a simplified response in case of error
        return jsonify({
            'game': {'status': 'error', 'current_turn': 'player', 'battle_log': []},
            'player': {'active': None, 'bench': [], 'moves': []},
            'opponent': {'active': None, 'bench': []}
        })

@app.route('/api/attack', methods=['POST'])
def api_attack():
    """Perform an attack in battle"""
    try:
        data = request.get_json()
        move_id = int(data.get('move_id', 0))
        
        player = get_or_create_player()
        game = get_or_create_game(player.id)
        
        logger.info(f"Attack request for game {game.id}, player {player.id}, move {move_id}")
        
        # Get active Pokémon
        player_pokemon = PlayerPokemon.query.filter_by(player_id=player.id, position='active').first()
        opponent_pokemon = OpponentPokemon.query.filter_by(game_id=game.id, position='active').first()
        
        if not player_pokemon or not opponent_pokemon:
            logger.error(f"Active Pokémon not found. Player: {player_pokemon}, Opponent: {opponent_pokemon}")
            return jsonify({'success': False, 'message': 'Active Pokémon not found'})
        
        logger.info(f"Player using {player_pokemon.pokemon_data.name} against {opponent_pokemon.pokemon_data.name}")
        
        # Perform the attack
        result = BattleSystem.perform_attack(game.id, player_pokemon.id, opponent_pokemon.id, move_id)
        logger.info(f"Player attack result: {result.get('success')}")
        
        # Initialize ai_result to None
        ai_result = None
        
        if result.get('success') and game.status == 'active':
            logger.info("Game active, triggering AI counter-attack")
            # Always have AI attack after player attacks unless the game is over
            ai_result = BattleSystem.ai_choose_move(game.id)
            logger.info(f"AI attack completed with result: {ai_result and ai_result.get('success')}")
            
            if ai_result and ai_result.get('success'):
                result['ai_attack'] = ai_result
                # Update game state with latest after AI attack
                game = Game.query.get(game.id)
                result['game'] = game.to_dict()
                logger.info("Added AI attack to response")
            else:
                logger.error(f"AI attack failed or returned None")
        
        # Ensure transaction is committed
        db.session.commit()
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error performing attack: {e}")
        db.session.rollback()  # Roll back any database changes on error
        return jsonify({
            'success': False, 
            'message': 'An error occurred during the attack. Please try again.'
        })

@app.route('/api/switch-battle-pokemon', methods=['POST'])
def api_switch_battle_pokemon():
    """Switch the active Pokémon in battle"""
    try:
        data = request.get_json()
        bench_index = int(data.get('bench_index', 0))
        
        player = get_or_create_player()
        game = get_or_create_game(player.id)
        
        # Get the active and bench Pokémon
        active = PlayerPokemon.query.filter_by(player_id=player.id, position='active').first()
        bench = PlayerPokemon.query.filter_by(player_id=player.id, position='bench', position_index=bench_index).first()
        
        if not active or not bench:
            return jsonify({'success': False, 'message': 'Pokémon not found'})
        
        # Swap positions
        active.position = 'bench'
        active.position_index = bench_index
        bench.position = 'active'
        bench.position_index = 0
        
        # Log the switch
        game.add_to_battle_log(f"Player switched {active.pokemon_data.name} with {bench.pokemon_data.name}!")
        
        # Initialize ai_result to None
        ai_result = None
        
        # Always have AI attack after player switches unless the game is over
        if game.status == 'active':
            # AI's turn
            ai_result = BattleSystem.ai_choose_move(game.id)
            # Update game with latest state after AI attack
            game = Game.query.get(game.id)
        
        # Commit changes
        db.session.commit()
        
        # Get updated battle state
        player_pokemon = get_player_pokemon(player.id)
        opponent_pokemon = get_opponent_pokemon(game.id)
        
        # Get moves for the new active Pokémon
        active_pokemon = player_pokemon['active']
        moves_data = []
        
        if active_pokemon:
            try:
                pokemon = PokemonModel.query.get(active_pokemon.pokemon_id)
                if pokemon:
                    moves = Move.query.join(pokemon_moves).filter(pokemon_moves.c.pokemon_id == pokemon.id).all()
                    moves_data = [move.to_dict() for move in moves]
            except Exception as e:
                logger.error(f"Error retrieving moves during switch: {e}")
        
        return jsonify({
            'success': True,
            'game': game.to_dict(),
            'player': {
                'active': player_pokemon['active'].to_dict() if player_pokemon['active'] else None,
                'bench': [p.to_dict() for p in player_pokemon['bench']],
                'moves': moves_data
            },
            'opponent': {
                'active': opponent_pokemon['active'].to_dict() if opponent_pokemon['active'] else None,
                'bench': [p.to_dict() for p in opponent_pokemon['bench']]
            },
            'ai_attack': ai_result if game.status == 'active' and game.current_turn == 'player' else None
        })
    except Exception as e:
        logger.error(f"Error switching Pokémon: {e}")
        db.session.rollback()  # Roll back any database changes on error
        return jsonify({
            'success': False, 
            'message': 'An error occurred while switching Pokémon. Please try again.'
        })

@app.route('/api/reset-battle', methods=['POST'])
def api_reset_battle():
    """Reset the battle"""
    player = get_or_create_player()
    
    # End any active games
    Game.query.filter_by(player_id=player.id, status='active').update({'status': 'abandoned'})
    
    # Reset player Pokémon HP
    for pokemon in PlayerPokemon.query.filter_by(player_id=player.id).all():
        pokemon_data = PokemonModel.query.get(pokemon.pokemon_id)
        if pokemon_data:
            pokemon.current_hp = pokemon_data.hp
    
    # Create a new game
    game = Game(player_id=player.id)
    db.session.add(game)
    db.session.commit()
    
    # Initialize opponent for the new game
    BattleSystem.initialize_opponent(game.id)
    
    # Get updated battle state
    player_pokemon = get_player_pokemon(player.id)
    opponent_pokemon = get_opponent_pokemon(game.id)
    
    # Get moves for the active Pokémon
    active_pokemon = player_pokemon['active']
    if active_pokemon:
        pokemon = PokemonModel.query.get(active_pokemon.pokemon_id)
        moves = Move.query.join(pokemon_moves).filter(pokemon_moves.c.pokemon_id == pokemon.id).all()
        moves_data = [move.to_dict() for move in moves]
    else:
        moves_data = []
    
    return jsonify({
        'success': True,
        'game': game.to_dict(),
        'player': {
            'active': player_pokemon['active'].to_dict() if player_pokemon['active'] else None,
            'bench': [p.to_dict() for p in player_pokemon['bench']],
            'moves': moves_data
        },
        'opponent': {
            'active': opponent_pokemon['active'].to_dict() if opponent_pokemon['active'] else None,
            'bench': [p.to_dict() for p in opponent_pokemon['bench']]
        }
    })

# Create the HTML template for the game
@app.route('/templates/index.html')
def get_index_template():
    return render_template('index.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_tables_and_initialize()
    app.run(host='0.0.0.0', port=5000, debug=True)