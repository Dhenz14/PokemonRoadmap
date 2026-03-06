/**
 * Pokémon Battle - Web Version
 * Main JavaScript file for handling battle logic and UI
 */

// Battle state and UI elements
let battleState = null;
const statusMessage = document.getElementById('status-message');
const battleLog = document.getElementById('battle-log');
const movesContainer = document.getElementById('moves-container');
const opponentActiveContainer = document.getElementById('opponent-active-container');
const opponentBenchContainer = document.getElementById('opponent-bench-container');
const playerActiveContainer = document.getElementById('player-active-container');
const playerBenchContainer = document.getElementById('player-bench-container');
const switchPokemonButton = document.getElementById('switch-pokemon-button');
const resetBattleButton = document.getElementById('reset-battle-button');
const switchModal = document.getElementById('switch-modal');
const closeModalButton = document.getElementById('close-modal');
const switchPokemonContainer = document.getElementById('switch-pokemon-container');

// Load the battle state when the page loads
document.addEventListener('DOMContentLoaded', () => {
    // Fetch initial battle state
    fetchBattleState();
    
    // Set up event listeners
    switchPokemonButton.addEventListener('click', openSwitchModal);
    closeModalButton.addEventListener('click', closeSwitchModal);
    resetBattleButton.addEventListener('click', resetBattle);
    
    // Close the modal if clicking outside of it
    window.addEventListener('click', (event) => {
        if (event.target === switchModal) {
            closeSwitchModal();
        }
    });
});

/**
 * Fetch the current battle state from the server
 */
async function fetchBattleState() {
    try {
        const response = await fetch('/api/battle-state');
        const data = await response.json();
        battleState = data;
        
        // Update the UI with the new battle state
        updateBattleUI();
    } catch (error) {
        console.error('Error fetching battle state:', error);
        setStatusMessage('Error loading battle. Please try again.', true);
    }
}

/**
 * Update the battle UI to reflect the current battle state
 */
function updateBattleUI() {
    // Clear all containers
    opponentActiveContainer.innerHTML = '';
    opponentBenchContainer.innerHTML = '';
    playerActiveContainer.innerHTML = '';
    playerBenchContainer.innerHTML = '';
    movesContainer.innerHTML = '';
    
    // If the game is over, show the result
    if (battleState.game.status === 'player_won') {
        setStatusMessage('You won the battle! Congratulations!');
        disableMoves();
    } else if (battleState.game.status === 'opponent_won') {
        setStatusMessage('You lost the battle. Better luck next time!');
        disableMoves();
    } else if (battleState.game.current_turn === 'player') {
        setStatusMessage('Your turn! Choose a move to attack.');
    } else {
        setStatusMessage('Opponent\'s turn. Please wait...');
    }
    
    // Update battle log
    updateBattleLog(battleState.game.battle_log);
    
    // Render opponent's active Pokémon
    if (battleState.opponent.active) {
        const card = createPokemonBattleCard(
            battleState.opponent.active,
            'opponent',
            true
        );
        opponentActiveContainer.appendChild(card);
    }
    
    // Render opponent's bench Pokémon
    battleState.opponent.bench.forEach((pokemon) => {
        const card = createPokemonBattleCard(
            pokemon,
            'opponent',
            false
        );
        opponentBenchContainer.appendChild(card);
    });
    
    // Render player's active Pokémon
    if (battleState.player.active) {
        const card = createPokemonBattleCard(
            battleState.player.active,
            'player',
            true
        );
        playerActiveContainer.appendChild(card);
    }
    
    // Render player's bench Pokémon
    battleState.player.bench.forEach((pokemon) => {
        const card = createPokemonBattleCard(
            pokemon,
            'player',
            false
        );
        playerBenchContainer.appendChild(card);
    });
    
    // Render moves for the player's active Pokémon
    if (battleState.player.moves) {
        battleState.player.moves.forEach((move) => {
            const moveButton = createMoveButton(move);
            movesContainer.appendChild(moveButton);
        });
    }
    
    // Disable moves if it's not the player's turn or game is over
    if (battleState.game.current_turn !== 'player' || battleState.game.status !== 'active') {
        disableMoves();
    }
}

/**
 * Create a Pokémon battle card element
 * @param {Object} pokemon - The Pokémon data
 * @param {string} owner - The owner ('player' or 'opponent')
 * @param {boolean} isActive - Whether this is the active Pokémon
 * @returns {HTMLElement} - The Pokémon battle card element
 */
function createPokemonBattleCard(pokemon, owner, isActive) {
    // Clone the template
    const template = document.getElementById('pokemon-battle-card-template');
    const card = template.content.cloneNode(true).children[0];
    
    // Set data attributes
    card.dataset.id = pokemon.id;
    card.dataset.owner = owner;
    card.dataset.active = isActive;
    
    // Add fainted class if HP is 0
    if (pokemon.current_hp <= 0) {
        card.classList.add('fainted');
    }
    
    // Calculate HP percentage
    const hpPercentage = (pokemon.current_hp / pokemon.max_hp) * 100;
    
    // Set HP class based on percentage
    let hpClass = '';
    if (hpPercentage <= 25) {
        hpClass = 'hp-low';
    } else if (hpPercentage <= 50) {
        hpClass = 'hp-medium';
    } else {
        hpClass = 'hp-high';
    }
    card.querySelector('.pokemon-hp-container').classList.add(hpClass);
    
    // Set card content
    card.querySelector('.pokemon-id').textContent = `#${pokemon.pokedex_id.toString().padStart(3, '0')}`;
    card.querySelector('.pokemon-name').textContent = pokemon.name;
    
    // Set Pokémon image (using PokeAPI)
    const img = card.querySelector('.pokemon-image img');
    img.src = `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.pokedex_id}.png`;
    img.alt = pokemon.name;
    
    // Set HP text and bar
    card.querySelector('.current-hp').textContent = pokemon.current_hp;
    card.querySelector('.max-hp').textContent = pokemon.max_hp;
    card.querySelector('.pokemon-hp-fill').style.width = `${hpPercentage}%`;
    
    // Clear and add types
    const typesContainer = card.querySelector('.pokemon-types');
    typesContainer.innerHTML = '';
    
    // Add primary type
    const type1Span = document.createElement('span');
    type1Span.className = `type type-${pokemon.type1.toLowerCase()}`;
    type1Span.textContent = pokemon.type1;
    typesContainer.appendChild(type1Span);
    
    // Add secondary type if it exists
    if (pokemon.type2) {
        const type2Span = document.createElement('span');
        type2Span.className = `type type-${pokemon.type2.toLowerCase()}`;
        type2Span.textContent = pokemon.type2;
        typesContainer.appendChild(type2Span);
    }
    
    return card;
}

/**
 * Create a move button
 * @param {Object} move - The move data
 * @returns {HTMLElement} - The move button element
 */
function createMoveButton(move) {
    // Clone the template
    const template = document.getElementById('move-button-template');
    const button = template.content.cloneNode(true).children[0];
    
    // Set data attributes
    button.dataset.id = move.id;
    
    // Set button content
    button.querySelector('.move-name').textContent = move.name;
    
    // Set move type
    const typeSpan = button.querySelector('.move-type');
    typeSpan.textContent = move.type;
    typeSpan.className = `move-type type-${move.type.toLowerCase()}`;
    
    // Set move power
    button.querySelector('.move-power').textContent = `Power: ${move.power}`;
    
    // Add click event listener
    button.addEventListener('click', () => handleMoveClick(move.id));
    
    return button;
}

/**
 * Handle a click on a move button
 * @param {number} moveId - The ID of the move
 */
async function handleMoveClick(moveId) {
    try {
        // Disable all move buttons while processing
        disableMoves();
        
        // Set status message
        setStatusMessage('Attacking...', false);
        
        // Send attack request to server
        const response = await fetch('/api/attack', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ move_id: moveId }),
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update battle state
            battleState = {
                game: data.game,
                player: battleState.player,
                opponent: battleState.opponent
            };
            
            // Update battle log
            updateBattleLog(data.game.battle_log);
            
            // If the attack missed, show a message
            if (!data.hit) {
                setStatusMessage('Your attack missed!', false);
                setTimeout(() => {
                    // Fetch updated battle state
                    fetchBattleState();
                }, 1500);
                return;
            }
            
            // Calculate damage percentage for animation
            const oldHpPercentage = (data.old_hp / battleState.opponent.active.max_hp) * 100;
            const newHpPercentage = (data.new_hp / battleState.opponent.active.max_hp) * 100;
            
            // Animate HP bar
            animateHpBar(opponentActiveContainer, oldHpPercentage, newHpPercentage);
            
            // Update opponent's HP
            battleState.opponent.active.current_hp = data.new_hp;
            
            // Show attack result message
            let messageText = data.message;
            if (data.critical) {
                messageText += ' Critical hit!';
            }
            if (data.effectiveness !== 1.0) {
                messageText += ` ${data.effectiveness_message}`;
            }
            setStatusMessage(messageText, false);
            
            // If opponent fainted
            if (data.fainted) {
                setTimeout(() => {
                    setStatusMessage(`${battleState.opponent.active.name} fainted!`, false);
                }, 1500);
            }
            
            // Check for AI counter-attack
            if (data.ai_attack && data.ai_attack.success) {
                console.log("AI attack data received:", data.ai_attack);
                // Immediately process AI attack (faster response)
                // Update battle log for AI attack
                updateBattleLog(data.ai_attack.game.battle_log);
                
                // If the AI attack hit
                if (data.ai_attack.hit) {
                    console.log("AI attack hit! Old HP:", data.ai_attack.old_hp, "New HP:", data.ai_attack.new_hp);
                    
                    // Calculate damage percentage for animation
                    const aiOldHpPercentage = (data.ai_attack.old_hp / battleState.player.active.max_hp) * 100;
                    const aiNewHpPercentage = (data.ai_attack.new_hp / battleState.player.active.max_hp) * 100;
                    
                    console.log("HP percentages:", aiOldHpPercentage, aiNewHpPercentage);
                    
                    // Animate HP bar
                    animateHpBar(playerActiveContainer, aiOldHpPercentage, aiNewHpPercentage);
                    
                    // Update player's HP
                    battleState.player.active.current_hp = data.ai_attack.new_hp;
                    
                    // Show AI attack message
                    setStatusMessage(data.ai_attack.message, false);
                    
                    // If player's Pokémon fainted
                    if (data.ai_attack.fainted) {
                        setTimeout(() => {
                            setStatusMessage(`Your ${battleState.player.active.name} fainted!`, false);
                        }, 500);
                    }
                } else {
                    setStatusMessage('Opponent\'s attack missed!', false);
                    console.log("AI attack missed");
                }
                
                // Fetch updated battle state after animations (reduced delay)
                setTimeout(fetchBattleState, 800);
            } else {
                // No AI attack or it failed
                console.log("No AI attack data in response or attack failed");
                // Fetch updated battle state
                setTimeout(fetchBattleState, 2000);
            }
        } else {
            setStatusMessage(data.message || 'Attack failed. Try again.', true);
            // Re-enable moves
            setTimeout(() => {
                fetchBattleState();
            }, 1500);
        }
    } catch (error) {
        console.error('Error performing attack:', error);
        setStatusMessage('Error attacking. Please try again.', true);
        // Re-enable moves
        setTimeout(() => {
            fetchBattleState();
        }, 1500);
    }
}

/**
 * Animate the HP bar
 * @param {HTMLElement} container - The container of the Pokémon card
 * @param {number} oldPercentage - The old HP percentage
 * @param {number} newPercentage - The new HP percentage
 */
function animateHpBar(container, oldPercentage, newPercentage) {
    // Get the HP bar
    const hpBar = container.querySelector('.pokemon-hp-fill');
    
    // Get the HP text
    const hpText = container.querySelector('.current-hp');
    
    // Get the HP container
    const hpContainer = container.querySelector('.pokemon-hp-container');
    
    // Remove old HP classes
    hpContainer.classList.remove('hp-high', 'hp-medium', 'hp-low');
    
    // Add new HP class based on percentage
    if (newPercentage <= 25) {
        hpContainer.classList.add('hp-low');
    } else if (newPercentage <= 50) {
        hpContainer.classList.add('hp-medium');
    } else {
        hpContainer.classList.add('hp-high');
    }
    
    // Animate the HP bar
    hpBar.style.width = `${newPercentage}%`;
    
    // Update the HP text
    const maxHp = parseInt(container.querySelector('.max-hp').textContent);
    const newHp = Math.round((newPercentage / 100) * maxHp);
    hpText.textContent = newHp;
}

/**
 * Update the battle log
 * @param {Array} logEvents - The battle log events
 */
function updateBattleLog(logEvents) {
    // Clear the battle log
    battleLog.innerHTML = '';
    
    // Add each log event
    for (const event of logEvents) {
        const logEntry = document.createElement('p');
        
        // Add classes based on event text
        if (event.event.includes('Critical hit')) {
            logEntry.classList.add('critical');
        }
        if (event.event.includes('super effective')) {
            logEntry.classList.add('super-effective');
        }
        if (event.event.includes('not very effective')) {
            logEntry.classList.add('not-effective');
        }
        if (event.event.includes('no effect')) {
            logEntry.classList.add('no-effect');
        }
        if (event.event.includes('fainted')) {
            logEntry.classList.add('fainted');
        }
        
        logEntry.textContent = event.event;
        battleLog.appendChild(logEntry);
    }
    
    // Scroll to the bottom of the log
    battleLog.scrollTop = battleLog.scrollHeight;
}

/**
 * Disable all move buttons
 */
function disableMoves() {
    const moveButtons = movesContainer.querySelectorAll('.move-button');
    for (const button of moveButtons) {
        button.disabled = true;
        button.classList.add('disabled');
    }
}

/**
 * Enable all move buttons
 */
function enableMoves() {
    const moveButtons = movesContainer.querySelectorAll('.move-button');
    for (const button of moveButtons) {
        button.disabled = false;
        button.classList.remove('disabled');
    }
}

/**
 * Open the switch Pokémon modal
 */
function openSwitchModal() {
    // Clear the switch Pokémon container
    switchPokemonContainer.innerHTML = '';
    
    // Add each bench Pokémon that isn't fainted
    battleState.player.bench.forEach((pokemon, index) => {
        if (pokemon.current_hp > 0) {
            const card = createPokemonBattleCard(pokemon, 'player', false);
            
            // Add click event to switch Pokémon
            card.addEventListener('click', () => handleSwitchPokemon(index));
            
            switchPokemonContainer.appendChild(card);
        }
    });
    
    // Show the modal
    switchModal.style.display = 'block';
}

/**
 * Close the switch Pokémon modal
 */
function closeSwitchModal() {
    switchModal.style.display = 'none';
}

/**
 * Handle switching Pokémon
 * @param {number} benchIndex - The index of the bench Pokémon to switch with
 */
async function handleSwitchPokemon(benchIndex) {
    try {
        // Close the modal
        closeSwitchModal();
        
        // Send switch request to server
        const response = await fetch('/api/switch-battle-pokemon', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ bench_index: benchIndex }),
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update battle state
            battleState = data;
            
            // Update battle UI
            updateBattleUI();
            
            // If the AI attacked after switching - immediate processing
            if (data.ai_attack && data.ai_attack.success) {
                console.log("AI attack data received after switch:", data.ai_attack);
                // If the AI attack hit
                if (data.ai_attack.hit) {
                    console.log("AI attack hit! Old HP:", data.ai_attack.old_hp, "New HP:", data.ai_attack.new_hp);
                    
                    // Calculate damage percentage for animation
                    const aiOldHpPercentage = (data.ai_attack.old_hp / battleState.player.active.max_hp) * 100;
                    const aiNewHpPercentage = (data.ai_attack.new_hp / battleState.player.active.max_hp) * 100;
                    
                    console.log("HP percentages:", aiOldHpPercentage, aiNewHpPercentage);
                    
                    // Animate HP bar
                    animateHpBar(playerActiveContainer, aiOldHpPercentage, aiNewHpPercentage);
                    
                    // Update player's HP
                    battleState.player.active.current_hp = data.ai_attack.new_hp;
                    
                    // Show AI attack message
                    setStatusMessage(data.ai_attack.message, false);
                    
                    // If player's Pokémon fainted
                    if (data.ai_attack.fainted) {
                        setTimeout(() => {
                            setStatusMessage(`Your ${battleState.player.active.name} fainted!`, false);
                        }, 500);
                    }
                } else {
                    setStatusMessage('Opponent\'s attack missed!', false);
                    console.log("AI attack missed after switch");
                }
                
                // Fetch updated battle state after animations (reduced delay)
                setTimeout(fetchBattleState, 800);
            } else {
                console.log("No AI attack data in response after switch or attack failed");
                // Fetch updated battle state normally
                setTimeout(fetchBattleState, 1500);
            }
        } else {
            setStatusMessage(data.message || 'Switch failed. Try again.', true);
            // Fetch updated battle state
            setTimeout(fetchBattleState, 1500);
        }
    } catch (error) {
        console.error('Error switching Pokémon:', error);
        setStatusMessage('Error switching Pokémon. Please try again.', true);
        // Fetch updated battle state
        setTimeout(fetchBattleState, 1500);
    }
}

/**
 * Reset the battle
 */
async function resetBattle() {
    try {
        const response = await fetch('/api/reset-battle', {
            method: 'POST',
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update battle state
            battleState = data;
            
            // Update battle UI
            updateBattleUI();
            
            // Show message
            setStatusMessage('Battle reset! Choose a move to begin.', false);
        } else {
            setStatusMessage('Could not reset the battle. Please try again.', true);
        }
    } catch (error) {
        console.error('Error resetting battle:', error);
        setStatusMessage('Error resetting battle. Please try again.', true);
    }
}

/**
 * Set the status message
 * @param {string} message - The message to display
 * @param {boolean} isError - Whether the message is an error
 */
function setStatusMessage(message, isError = false) {
    statusMessage.textContent = message;
    statusMessage.style.color = isError ? '#dc3545' : '#333';
}