# Pokemon data with proper sprite information for Pygame
POKEMON_DATA = [
    {"id": 1, "name": "Bulbasaur", "type1": "Grass", "type2": "Poison", "sprite_index": 0},
    {"id": 4, "name": "Charmander", "type1": "Fire", "type2": None, "sprite_index": 1},
    {"id": 7, "name": "Squirtle", "type1": "Water", "type2": None, "sprite_index": 2},
    {"id": 25, "name": "Pikachu", "type1": "Electric", "type2": None, "sprite_index": 3},
    {"id": 54, "name": "Psyduck", "type1": "Water", "type2": None, "sprite_index": 4},
    {"id": 133, "name": "Eevee", "type1": "Normal", "type2": None, "sprite_index": 5},
    {"id": 150, "name": "Mewtwo", "type1": "Psychic", "type2": None, "sprite_index": 6},
    {"id": 151, "name": "Mew", "type1": "Psychic", "type2": None, "sprite_index": 7},
    {"id": 39, "name": "Jigglypuff", "type1": "Normal", "type2": "Fairy", "sprite_index": 8},
    {"id": 143, "name": "Snorlax", "type1": "Normal", "type2": None, "sprite_index": 9},
    {"id": 129, "name": "Magikarp", "type1": "Water", "type2": None, "sprite_index": 10},
    {"id": 130, "name": "Gyarados", "type1": "Water", "type2": "Flying", "sprite_index": 11},
    {"id": 94, "name": "Gengar", "type1": "Ghost", "type2": "Poison", "sprite_index": 12},
]

# Color definitions
TYPE_COLORS = {
    "Normal": (168, 168, 120),
    "Fire": (240, 128, 48),
    "Water": (104, 144, 240),
    "Electric": (248, 208, 48),
    "Grass": (120, 200, 80),
    "Ice": (152, 216, 216),
    "Fighting": (192, 48, 40),
    "Poison": (160, 64, 160),
    "Ground": (224, 192, 104),
    "Flying": (168, 144, 240),
    "Psychic": (248, 88, 136),
    "Bug": (168, 184, 32),
    "Rock": (184, 160, 56),
    "Ghost": (112, 88, 152),
    "Dragon": (112, 56, 248),
    "Dark": (112, 88, 72),
    "Steel": (184, 184, 208),
    "Fairy": (238, 153, 172),
}

# UI colors
COLORS = {
    "WHITE": (255, 255, 255),
    "BLACK": (0, 0, 0),
    "LIGHT_GRAY": (200, 200, 200),
    "DARK_GRAY": (100, 100, 100),
    "BLUE": (30, 144, 255),
    "DARK_BLUE": (0, 0, 139),
    "RED": (255, 0, 0),
    "GREEN": (0, 128, 0),
    "YELLOW": (255, 255, 0),
    "BACKGROUND": (240, 240, 255),
    "ACTIVE_AREA": (180, 220, 255),
    "BENCH_AREA": (200, 240, 200),
    "RESERVE_AREA": (255, 220, 220),
    "SELECTED": (255, 255, 150),
}