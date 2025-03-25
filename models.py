"""
Database models for Pokémon game with battle functionality
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

# Initialize SQLAlchemy
db = SQLAlchemy()

class PokemonModel(db.Model):
    """Database model for a Pokémon"""
    __tablename__ = 'pokemon'
    
    id = db.Column(db.Integer, primary_key=True)
    pokedex_id = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type1 = db.Column(db.String(50), nullable=False)
    type2 = db.Column(db.String(50), nullable=True)
    
    # Battle stats
    hp = db.Column(db.Integer, nullable=False)
    attack = db.Column(db.Integer, nullable=False)
    defense = db.Column(db.Integer, nullable=False)
    speed = db.Column(db.Integer, nullable=False)
    
    # Relationships
    player_pokemon = db.relationship('PlayerPokemon', backref='pokemon_data', lazy=True)
    opponent_pokemon = db.relationship('OpponentPokemon', backref='pokemon_data', lazy=True)
    
    def __init__(self, pokedex_id, name, type1, type2=None, hp=None, attack=None, defense=None, speed=None):
        """Initialize a new Pokémon"""
        self.pokedex_id = pokedex_id
        self.name = name
        self.type1 = type1
        self.type2 = type2
        
        # If stats aren't provided, calculate based on Pokémon ID
        # This is a simple formula just for game purposes
        base_stat = ((pokedex_id % 100) + 50)
        self.hp = hp if hp is not None else base_stat + 20
        self.attack = attack if attack is not None else base_stat - 10
        self.defense = defense if defense is not None else base_stat - 5
        self.speed = speed if speed is not None else base_stat - 15
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'pokedex_id': self.pokedex_id,
            'name': self.name,
            'type1': self.type1,
            'type2': self.type2,
            'hp': self.hp,
            'attack': self.attack,
            'defense': self.defense,
            'speed': self.speed
        }

class PlayerPokemon(db.Model):
    """Represents a Pokémon owned by the player"""
    __tablename__ = 'player_pokemon'
    
    id = db.Column(db.Integer, primary_key=True)
    pokemon_id = db.Column(db.Integer, db.ForeignKey('pokemon.id'), nullable=False)
    current_hp = db.Column(db.Integer, nullable=False)
    position = db.Column(db.String(20), nullable=False)  # 'active', 'bench', or 'reserve'
    position_index = db.Column(db.Integer, nullable=False)
    player_id = db.Column(db.Integer, db.ForeignKey('player.id'), nullable=False)
    selected = db.Column(db.Boolean, default=False)
    
    def __init__(self, pokemon_id, position, position_index, player_id):
        """Initialize a new player Pokémon"""
        self.pokemon_id = pokemon_id
        self.position = position
        self.position_index = position_index
        self.player_id = player_id
        self.selected = False
        
        # Set current HP to max HP initially
        pokemon = PokemonModel.query.get(pokemon_id)
        if pokemon:
            self.current_hp = pokemon.hp
        else:
            self.current_hp = 100  # Default
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        pokemon = PokemonModel.query.get(self.pokemon_id)
        return {
            'id': self.id,
            'pokedex_id': pokemon.pokedex_id,
            'name': pokemon.name,
            'type1': pokemon.type1,
            'type2': pokemon.type2,
            'current_hp': self.current_hp,
            'max_hp': pokemon.hp,
            'attack': pokemon.attack,
            'defense': pokemon.defense,
            'speed': pokemon.speed,
            'position': self.position,
            'position_index': self.position_index,
            'selected': self.selected
        }

class OpponentPokemon(db.Model):
    """Represents a Pokémon owned by the AI opponent"""
    __tablename__ = 'opponent_pokemon'
    
    id = db.Column(db.Integer, primary_key=True)
    pokemon_id = db.Column(db.Integer, db.ForeignKey('pokemon.id'), nullable=False)
    current_hp = db.Column(db.Integer, nullable=False)
    position = db.Column(db.String(20), nullable=False)  # 'active', 'bench', or 'reserve'
    position_index = db.Column(db.Integer, nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=False)
    
    def __init__(self, pokemon_id, position, position_index, game_id):
        """Initialize a new opponent Pokémon"""
        self.pokemon_id = pokemon_id
        self.position = position
        self.position_index = position_index
        self.game_id = game_id
        
        # Set current HP to max HP initially
        pokemon = PokemonModel.query.get(pokemon_id)
        if pokemon:
            self.current_hp = pokemon.hp
        else:
            self.current_hp = 100  # Default
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        pokemon = PokemonModel.query.get(self.pokemon_id)
        return {
            'id': self.id,
            'pokedex_id': pokemon.pokedex_id,
            'name': pokemon.name,
            'type1': pokemon.type1,
            'type2': pokemon.type2,
            'current_hp': self.current_hp,
            'max_hp': pokemon.hp,
            'attack': pokemon.attack,
            'defense': pokemon.defense,
            'speed': pokemon.speed,
            'position': self.position,
            'position_index': self.position_index
        }

class Player(db.Model):
    """Represents a player"""
    __tablename__ = 'player'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    pokemon = db.relationship('PlayerPokemon', backref='player', lazy=True)
    games = db.relationship('Game', backref='player', lazy=True)
    
    def __init__(self, username):
        """Initialize a new player"""
        self.username = username
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'username': self.username,
            'created_at': self.created_at.isoformat()
        }

class Game(db.Model):
    """Represents a battle session"""
    __tablename__ = 'game'
    
    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey('player.id'), nullable=False)
    status = db.Column(db.String(20), default='active')  # 'active', 'player_won', 'opponent_won'
    current_turn = db.Column(db.String(20), default='player')  # 'player' or 'opponent'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    battle_log = db.Column(db.Text, default='[]')  # JSON string of battle events
    
    # Relationships
    opponent_pokemon = db.relationship('OpponentPokemon', backref='game', lazy=True)
    
    def __init__(self, player_id):
        """Initialize a new game"""
        self.player_id = player_id
        self.status = 'active'
        self.current_turn = 'player'
        self.battle_log = '[]'
    
    def add_to_battle_log(self, event):
        """Add an event to the battle log"""
        log = json.loads(self.battle_log)
        log.append({
            'time': datetime.utcnow().isoformat(),
            'event': event
        })
        self.battle_log = json.dumps(log)
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'player_id': self.player_id,
            'status': self.status,
            'current_turn': self.current_turn,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'battle_log': json.loads(self.battle_log)
        }

# Move class for battle moves
class Move(db.Model):
    """Represents a Pokémon move"""
    __tablename__ = 'move'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    power = db.Column(db.Integer, nullable=False)
    accuracy = db.Column(db.Integer, nullable=False)  # percentage
    description = db.Column(db.Text, nullable=True)
    
    def __init__(self, name, type, power, accuracy, description=None):
        """Initialize a new move"""
        self.name = name
        self.type = type
        self.power = power
        self.accuracy = accuracy
        self.description = description
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'power': self.power,
            'accuracy': self.accuracy,
            'description': self.description
        }

# Many-to-many relationship between Pokémon and Moves
pokemon_moves = db.Table('pokemon_moves',
    db.Column('pokemon_id', db.Integer, db.ForeignKey('pokemon.id'), primary_key=True),
    db.Column('move_id', db.Integer, db.ForeignKey('move.id'), primary_key=True)
)