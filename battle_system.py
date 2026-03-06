"""
Battle system for the Pokémon game
"""

import random
from models import db, PokemonModel, PlayerPokemon, OpponentPokemon, Game, Move, pokemon_moves

class BattleSystem:
    """Manages Pokémon battles between player and opponent"""
    
    # Type effectiveness chart (simplified)
    TYPE_CHART = {
        "Normal": {"Fighting": 2.0, "Ghost": 0.0},
        "Fire": {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 2.0, "Bug": 2.0, "Rock": 0.5, "Dragon": 0.5},
        "Water": {"Fire": 2.0, "Water": 0.5, "Grass": 0.5, "Ground": 2.0, "Rock": 2.0, "Dragon": 0.5},
        "Electric": {"Water": 2.0, "Electric": 0.5, "Grass": 0.5, "Ground": 0.0, "Flying": 2.0, "Dragon": 0.5},
        "Grass": {"Fire": 0.5, "Water": 2.0, "Grass": 0.5, "Poison": 0.5, "Ground": 2.0, "Flying": 0.5, "Bug": 0.5, "Rock": 2.0, "Dragon": 0.5},
        "Ice": {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 0.5, "Ground": 2.0, "Flying": 2.0, "Dragon": 2.0},
        "Fighting": {"Normal": 2.0, "Ice": 2.0, "Poison": 0.5, "Flying": 0.5, "Psychic": 0.5, "Bug": 0.5, "Rock": 2.0, "Ghost": 0.0},
        "Poison": {"Grass": 2.0, "Poison": 0.5, "Ground": 0.5, "Bug": 2.0, "Rock": 0.5, "Ghost": 0.5},
        "Ground": {"Fire": 2.0, "Electric": 2.0, "Grass": 0.5, "Poison": 2.0, "Flying": 0.0, "Bug": 0.5, "Rock": 2.0},
        "Flying": {"Electric": 0.5, "Grass": 2.0, "Fighting": 2.0, "Bug": 2.0, "Rock": 0.5},
        "Psychic": {"Fighting": 2.0, "Poison": 2.0, "Psychic": 0.5},
        "Bug": {"Fire": 0.5, "Grass": 2.0, "Fighting": 0.5, "Poison": 2.0, "Flying": 0.5, "Psychic": 2.0, "Ghost": 0.5},
        "Rock": {"Fire": 2.0, "Ice": 2.0, "Fighting": 0.5, "Ground": 0.5, "Flying": 2.0, "Bug": 2.0},
        "Ghost": {"Normal": 0.0, "Psychic": 0.0, "Ghost": 2.0},
        "Dragon": {"Dragon": 2.0},
        "Dark": {"Psychic": 2.0, "Ghost": 2.0, "Dark": 0.5},
        "Steel": {"Ice": 2.0, "Rock": 2.0, "Steel": 0.5},
        "Fairy": {"Fighting": 2.0, "Dragon": 2.0, "Dark": 2.0, "Steel": 0.5}
    }
    
    @staticmethod
    def get_type_effectiveness(move_type, defender_type1, defender_type2=None):
        """Calculate type effectiveness multiplier"""
        effectiveness = 1.0
        
        # Check primary type effectiveness
        if move_type in BattleSystem.TYPE_CHART and defender_type1 in BattleSystem.TYPE_CHART.get(move_type, {}):
            effectiveness *= BattleSystem.TYPE_CHART[move_type][defender_type1]
        
        # Check secondary type effectiveness
        if defender_type2 and move_type in BattleSystem.TYPE_CHART and defender_type2 in BattleSystem.TYPE_CHART.get(move_type, {}):
            effectiveness *= BattleSystem.TYPE_CHART[move_type][defender_type2]
        
        return effectiveness
    
    @staticmethod
    def calculate_damage(attacker, defender, move):
        """Calculate damage for an attack"""
        # Get Pokémon data
        attacker_data = PokemonModel.query.get(attacker.pokemon_id)
        defender_data = PokemonModel.query.get(defender.pokemon_id)
        
        # Base damage calculation (simplified from actual Pokémon formula)
        level = 50  # Fixed level for simplicity
        base_damage = ((2 * level / 5 + 2) * move.power * attacker_data.attack / defender_data.defense / 50) + 2
        
        # Critical hit (1/16 chance)
        critical = 1.5 if random.random() < 0.0625 else 1.0
        
        # Type effectiveness
        effectiveness = BattleSystem.get_type_effectiveness(move.type, defender_data.type1, defender_data.type2)
        
        # STAB (Same Type Attack Bonus)
        stab = 1.5 if move.type == attacker_data.type1 or move.type == attacker_data.type2 else 1.0
        
        # Random factor (0.85 to 1.0)
        random_factor = random.uniform(0.85, 1.0)
        
        # Calculate final damage
        damage = int(base_damage * critical * effectiveness * stab * random_factor)
        
        # Create result with combat information
        result = {
            'damage': damage,
            'critical': critical > 1.0,
            'effectiveness': effectiveness,
            'effectiveness_message': BattleSystem.get_effectiveness_message(effectiveness),
            'stab': stab > 1.0
        }
        
        return result
    
    @staticmethod
    def get_effectiveness_message(effectiveness):
        """Get message based on attack effectiveness"""
        if effectiveness == 0:
            return "It has no effect..."
        elif effectiveness < 1.0:
            return "It's not very effective..."
        elif effectiveness > 1.0:
            return "It's super effective!"
        else:
            return ""
    
    @staticmethod
    def perform_attack(game_id, attacker_id, defender_id, move_id):
        """Perform an attack and update HP"""
        game = Game.query.get(game_id)
        if not game or game.status != 'active':
            return {'success': False, 'message': 'Invalid or inactive game'}
        
        move = Move.query.get(move_id)
        if not move:
            return {'success': False, 'message': 'Invalid move'}
        
        # Determine if attacker is player or opponent
        attacker_type = 'player' if PlayerPokemon.query.get(attacker_id) else 'opponent'
        defender_type = 'opponent' if attacker_type == 'player' else 'player'
        
        # Get attacker and defender
        if attacker_type == 'player':
            attacker = PlayerPokemon.query.get(attacker_id)
            defender = OpponentPokemon.query.get(defender_id)
        else:
            attacker = OpponentPokemon.query.get(attacker_id)
            defender = PlayerPokemon.query.get(defender_id)
        
        if not attacker or not defender:
            return {'success': False, 'message': 'Invalid attacker or defender'}
        
        # Check if it's the correct turn
        if game.current_turn != attacker_type:
            return {'success': False, 'message': f"It's not {attacker_type}'s turn"}
        
        # Check if move hits (based on accuracy)
        hit = random.random() * 100 < move.accuracy
        if not hit:
            game.add_to_battle_log(f"{attacker_type.capitalize()}'s {attacker.pokemon_data.name} used {move.name}, but it missed!")
            db.session.commit()
            return {
                'success': True,
                'hit': False,
                'message': 'Attack missed!',
                'game': game.to_dict()
            }
        
        # Calculate damage
        damage_result = BattleSystem.calculate_damage(attacker, defender, move)
        damage = damage_result['damage']
        
        # Apply damage
        old_hp = defender.current_hp
        defender.current_hp = max(0, defender.current_hp - damage)
        
        # Check for faint
        fainted = defender.current_hp == 0
        
        # Create message
        attacker_name = attacker.pokemon_data.name
        defender_name = defender.pokemon_data.name
        message = f"{attacker_type.capitalize()}'s {attacker_name} used {move.name} on {defender_type}'s {defender_name}!"
        
        if damage_result['critical']:
            message += " Critical hit!"
        
        message += f" {damage_result['effectiveness_message']}"
        
        if fainted:
            message += f" {defender_name} fainted!"
        
        # Add to battle log
        game.add_to_battle_log(message)
        
        # Switch turn
        game.current_turn = 'opponent' if attacker_type == 'player' else 'player'
        
        # Check if game is over
        if fainted:
            # Check if all Pokémon fainted
            if defender_type == 'player':
                active_pokemon = PlayerPokemon.query.filter_by(player_id=game.player_id, position='active').first()
                bench_pokemon = PlayerPokemon.query.filter_by(player_id=game.player_id, position='bench').all()
                
                # If no active Pokémon and no bench Pokémon with HP > 0, player lost
                if not active_pokemon.current_hp > 0 and not any(p.current_hp > 0 for p in bench_pokemon):
                    game.status = 'opponent_won'
                    game.add_to_battle_log("Opponent won the battle!")
            else:
                active_pokemon = OpponentPokemon.query.filter_by(game_id=game.id, position='active').first()
                bench_pokemon = OpponentPokemon.query.filter_by(game_id=game.id, position='bench').all()
                
                # If no active Pokémon and no bench Pokémon with HP > 0, opponent lost
                if not active_pokemon.current_hp > 0 and not any(p.current_hp > 0 for p in bench_pokemon):
                    game.status = 'player_won'
                    game.add_to_battle_log("Player won the battle!")
        
        # Save changes
        db.session.commit()
        
        # Return result
        return {
            'success': True,
            'hit': True,
            'damage': damage,
            'old_hp': old_hp,
            'new_hp': defender.current_hp,
            'fainted': fainted,
            'message': message,
            'critical': damage_result['critical'],
            'effectiveness': damage_result['effectiveness'],
            'effectiveness_message': damage_result['effectiveness_message'],
            'stab': damage_result['stab'],
            'game': game.to_dict()
        }
    
    @staticmethod
    def ai_choose_move(game_id):
        """AI opponent chooses a move"""
        import sys
        print(f"AI CHOOSING MOVE FOR GAME {game_id}", file=sys.stderr)
        
        game = Game.query.get(game_id)
        
        if not game or game.status != 'active':
            print(f"GAME NOT ACTIVE: {game and game.status}", file=sys.stderr)
            return None
        
        # Force the turn to be the opponent's turn for this attack
        game.current_turn = 'opponent'
        db.session.commit()
        print(f"SET TURN TO OPPONENT", file=sys.stderr)
        
        # Get opponent's active Pokémon
        opponent_pokemon = OpponentPokemon.query.filter_by(game_id=game.id, position='active').first()
        
        if not opponent_pokemon or opponent_pokemon.current_hp <= 0:
            print(f"NO ACTIVE OPPONENT POKEMON OR FAINTED", file=sys.stderr)
            return None
        
        # Get player's active Pokémon
        player_pokemon = PlayerPokemon.query.filter_by(player_id=game.player_id, position='active').first()
        
        if not player_pokemon or player_pokemon.current_hp <= 0:
            print(f"NO ACTIVE PLAYER POKEMON OR FAINTED", file=sys.stderr)
            return None
        
        print(f"OPPONENT: {opponent_pokemon.pokemon_data.name}, PLAYER: {player_pokemon.pokemon_data.name}", file=sys.stderr)
        
        # Get available moves for the opponent's Pokémon
        pokemon = PokemonModel.query.get(opponent_pokemon.pokemon_id)
        moves = Move.query.join(pokemon_moves).filter(pokemon_moves.c.pokemon_id == pokemon.id).all()
        
        if not moves:
            # If no moves found, use some default moves
            moves = Move.query.limit(4).all()
            print(f"USING DEFAULT MOVES", file=sys.stderr)
        
        print(f"AVAILABLE MOVES: {len(moves)}", file=sys.stderr)
        
        # Choose a move (simple AI for now)
        chosen_move = random.choice(moves)
        print(f"CHOSE MOVE: {chosen_move.name}", file=sys.stderr)
        
        # Perform the attack
        print(f"AI PERFORMING ATTACK...", file=sys.stderr)
        result = BattleSystem.perform_attack(game.id, opponent_pokemon.id, player_pokemon.id, chosen_move.id)
        print(f"AI ATTACK RESULT: {result and result.get('success')}", file=sys.stderr)
        
        # Ensure the turn is set back to player after the AI attack
        if result and result.get('success'):
            game = Game.query.get(game_id)
            if game and game.status == 'active':
                game.current_turn = 'player'
                db.session.commit()
                print(f"SET TURN BACK TO PLAYER", file=sys.stderr)
        
        return result
    
    @staticmethod
    def initialize_battle_moves():
        """Initialize battle moves in the database"""
        # Check if moves already exist
        if Move.query.count() > 0:
            return
        
        # Create basic moves
        moves = [
            Move("Tackle", "Normal", 40, 100, "A physical attack in which the user charges and slams into the target with its whole body."),
            Move("Scratch", "Normal", 40, 100, "Hard, pointed, sharp claws rake the target to inflict damage."),
            Move("Pound", "Normal", 40, 100, "The target is physically pounded with a long tail, a foreleg, or the like."),
            Move("Quick Attack", "Normal", 40, 100, "The user lunges at the target at a speed that makes it almost invisible."),
            Move("Ember", "Fire", 40, 100, "The target is attacked with small flames. This may also leave the target with a burn."),
            Move("Water Gun", "Water", 40, 100, "The target is blasted with a forceful shot of water."),
            Move("Thundershock", "Electric", 40, 100, "A jolt of electricity is hurled at the target to inflict damage."),
            Move("Vine Whip", "Grass", 45, 100, "The target is struck with slender, whiplike vines to inflict damage."),
            Move("Ice Shard", "Ice", 40, 100, "The user flash-freezes chunks of ice and hurls them at the target."),
            Move("Karate Chop", "Fighting", 50, 100, "The target is attacked with a sharp chop. Critical hits land more easily."),
            Move("Poison Sting", "Poison", 15, 100, "The user stabs the target with a poisonous stinger."),
            Move("Mud-Slap", "Ground", 20, 100, "The user hurls mud in the target's face to inflict damage and lower its accuracy."),
            Move("Gust", "Flying", 40, 100, "A gust of wind is whipped up by wings and launched at the target to inflict damage."),
            Move("Confusion", "Psychic", 50, 100, "The target is hit by a weak telekinetic force."),
            Move("Bug Bite", "Bug", 60, 100, "The user bites the target. If the target is holding a Berry, the user eats it and gains its effect."),
            Move("Rock Throw", "Rock", 50, 90, "The user picks up and throws a small rock at the target to inflict damage."),
            Move("Lick", "Ghost", 30, 100, "The target is licked with a long tongue, causing damage."),
            Move("Dragon Rage", "Dragon", 0, 100, "This attack hits the target with a shock wave of pure rage. This attack always inflicts 40 HP damage."),
            Move("Bite", "Dark", 60, 100, "The target is bitten with viciously sharp fangs."),
            Move("Metal Claw", "Steel", 50, 95, "The target is raked with steel claws."),
            Move("Fairy Wind", "Fairy", 40, 100, "The user stirs up a fairy wind and strikes the target with it.")
        ]
        
        # Add to database
        for move in moves:
            db.session.add(move)
        
        # Commit changes
        db.session.commit()
    
    @staticmethod
    def assign_moves_to_pokemon():
        """Assign moves to Pokémon based on their types"""
        # Get all Pokémon
        pokemon_list = PokemonModel.query.all()
        if not pokemon_list:
            return
        
        # Get all moves
        moves = Move.query.all()
        if not moves:
            return
        
        # Group moves by type
        moves_by_type = {}
        for move in moves:
            if move.type not in moves_by_type:
                moves_by_type[move.type] = []
            moves_by_type[move.type].append(move)
        
        # Make sure we have Normal type moves as fallback
        normal_moves = moves_by_type.get('Normal', [])
        
        # Only clear and reassign moves if needed
        # Check if moves are already assigned
        existing_moves = db.session.execute(
            db.select(pokemon_moves).limit(1)
        ).first()
        
        # If moves are already assigned, skip this step
        if existing_moves:
            return
            
        # For each Pokémon, assign appropriate moves
        for pokemon in pokemon_list:
            pokemon_moves_list = []
            
            # Add moves matching primary type
            if pokemon.type1 in moves_by_type:
                pokemon_moves_list.extend(moves_by_type[pokemon.type1])
            
            # Add moves matching secondary type
            if pokemon.type2 and pokemon.type2 in moves_by_type:
                pokemon_moves_list.extend(moves_by_type[pokemon.type2])
            
            # Add some Normal type moves if needed
            pokemon_moves_list.extend(normal_moves)
            
            # Limit to 4 moves maximum, selected randomly if too many
            if len(pokemon_moves_list) > 4:
                pokemon_moves_list = random.sample(pokemon_moves_list, 4)
            
            # Assign moves to Pokémon
            for move in pokemon_moves_list:
                # Check if this combination already exists to avoid duplicates
                existing = db.session.execute(
                    db.select(pokemon_moves).where(
                        pokemon_moves.c.pokemon_id == pokemon.id,
                        pokemon_moves.c.move_id == move.id
                    )
                ).first()
                
                if not existing:
                    db.session.execute(
                        pokemon_moves.insert().values(
                            pokemon_id=pokemon.id,
                            move_id=move.id
                        )
                    )
        
        # Commit changes
        db.session.commit()
    
    @staticmethod
    def initialize_opponent(game_id, num_pokemon=6):
        """Initialize an opponent with random Pokémon for a game"""
        game = Game.query.get(game_id)
        if not game:
            return False
        
        # Get random Pokémon from the database
        pokemon_list = PokemonModel.query.order_by(db.func.random()).limit(num_pokemon).all()
        
        if len(pokemon_list) < num_pokemon:
            return False
        
        # Create opponent's active Pokémon
        active = OpponentPokemon(
            pokemon_id=pokemon_list[0].id,
            position='active',
            position_index=0,
            game_id=game.id
        )
        db.session.add(active)
        
        # Create opponent's bench Pokémon
        for i in range(1, min(6, len(pokemon_list))):
            bench = OpponentPokemon(
                pokemon_id=pokemon_list[i].id,
                position='bench',
                position_index=i-1,
                game_id=game.id
            )
            db.session.add(bench)
        
        # Commit changes
        db.session.commit()
        
        return True