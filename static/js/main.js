/**
 * Pokémon Game - Web Version
 * Main JavaScript file for handling game logic and UI
 */

// Game state and UI elements
let gameState = null;
const statusMessage = document.getElementById('status-message');
const resetButton = document.getElementById('reset-button');
const activeContainer = document.getElementById('active-container');
const benchContainer = document.getElementById('bench-container');
const reserveContainer = document.getElementById('reserve-container');

// Load the game state when the page loads
document.addEventListener('DOMContentLoaded', () => {
    // Fetch initial game state
    fetchGameState();
    
    // Set up event listeners
    resetButton.addEventListener('click', resetGame);
});

/**
 * Fetch the current game state from the server
 */
async function fetchGameState() {
    try {
        const response = await fetch('/api/game-state');
        const data = await response.json();
        gameState = data;
        
        // Update the UI with the new game state
        updateUI();
    } catch (error) {
        console.error('Error fetching game state:', error);
        setStatusMessage('Error loading game. Please try again.', true);
    }
}

/**
 * Update the UI to reflect the current game state
 */
function updateUI() {
    // Clear all containers
    activeContainer.innerHTML = '';
    benchContainer.innerHTML = '';
    reserveContainer.innerHTML = '';
    
    // Render active Pokémon
    if (gameState.active_pokemon) {
        const card = createPokemonCard(
            gameState.active_pokemon,
            'active',
            0,
            gameState.selected_position === 'active' && gameState.selected_index === 0
        );
        activeContainer.appendChild(card);
    }
    
    // Render bench Pokémon
    gameState.bench_pokemon.forEach((pokemon, index) => {
        const card = createPokemonCard(
            pokemon,
            'bench',
            index,
            gameState.selected_position === 'bench' && gameState.selected_index === index
        );
        benchContainer.appendChild(card);
    });
    
    // Render reserve Pokémon
    gameState.reserve_pokemon.forEach((pokemon, index) => {
        const card = createPokemonCard(
            pokemon,
            'reserve',
            index,
            gameState.selected_position === 'reserve' && gameState.selected_index === index
        );
        reserveContainer.appendChild(card);
    });
    
    // Update status message
    if (gameState.selected_position) {
        setStatusMessage('Pokémon selected! Click another Pokémon to swap.');
    } else {
        setStatusMessage('Select a Pokémon to begin!');
    }
}

/**
 * Create a Pokémon card element
 * @param {Object} pokemon - The Pokémon data
 * @param {string} position - The position ('active', 'bench', or 'reserve')
 * @param {number} index - The index in the position
 * @param {boolean} selected - Whether the Pokémon is selected
 * @returns {HTMLElement} - The Pokémon card element
 */
function createPokemonCard(pokemon, position, index, selected) {
    // Clone the template
    const template = document.getElementById('pokemon-card-template');
    const card = template.content.cloneNode(true).children[0];
    
    // Set data attributes
    card.dataset.position = position;
    card.dataset.index = index;
    
    // Set selected class if needed
    if (selected) {
        card.classList.add('selected');
    }
    
    // Set card content
    card.querySelector('.pokemon-id').textContent = `#${pokemon.id.toString().padStart(3, '0')}`;
    card.querySelector('.pokemon-name').textContent = pokemon.name;
    
    // Set Pokémon image (using PokeAPI)
    const img = card.querySelector('.pokemon-image img');
    img.src = `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.id}.png`;
    img.alt = pokemon.name;
    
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
    
    // Add click event listener
    card.addEventListener('click', () => handleCardClick(position, index));
    
    return card;
}

/**
 * Handle a click on a Pokémon card
 * @param {string} position - The position ('active', 'bench', or 'reserve')
 * @param {number} index - The index in the position
 */
async function handleCardClick(position, index) {
    try {
        // If no Pokémon is selected, select this one
        if (!gameState.selected_position) {
            await selectPokemon(position, index);
        } else {
            // Otherwise, try to swap with the selected Pokémon
            await swapPokemon(position, index);
        }
    } catch (error) {
        console.error('Error handling card click:', error);
        setStatusMessage('An error occurred. Please try again.', true);
    }
}

/**
 * Select a Pokémon
 * @param {string} position - The position ('active', 'bench', or 'reserve')
 * @param {number} index - The index in the position
 */
async function selectPokemon(position, index) {
    try {
        const response = await fetch('/api/select', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ position, index }),
        });
        
        const data = await response.json();
        
        if (data.success) {
            gameState = data.game_state;
            updateUI();
            setStatusMessage('Pokémon selected! Click another Pokémon to swap.');
        } else {
            setStatusMessage('Could not select that Pokémon. Try another one.', true);
        }
    } catch (error) {
        console.error('Error selecting Pokémon:', error);
        setStatusMessage('Error selecting Pokémon. Please try again.', true);
    }
}

/**
 * Swap the selected Pokémon with another one
 * @param {string} position - The position ('active', 'bench', or 'reserve')
 * @param {number} index - The index in the position
 */
async function swapPokemon(position, index) {
    try {
        const response = await fetch('/api/swap', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ position, index }),
        });
        
        const data = await response.json();
        
        if (data.success) {
            gameState = data.game_state;
            updateUI();
            setStatusMessage('Pokémon swapped successfully!');
        } else {
            setStatusMessage('Cannot swap those Pokémon. Try another combination.', true);
        }
    } catch (error) {
        console.error('Error swapping Pokémon:', error);
        setStatusMessage('Error swapping Pokémon. Please try again.', true);
    }
}

/**
 * Reset the game
 */
async function resetGame() {
    try {
        const response = await fetch('/api/reset', {
            method: 'POST',
        });
        
        const data = await response.json();
        
        if (data.success) {
            gameState = data.game_state;
            updateUI();
            setStatusMessage('Game reset! Select a Pokémon to begin.');
        } else {
            setStatusMessage('Could not reset the game. Please try again.', true);
        }
    } catch (error) {
        console.error('Error resetting game:', error);
        setStatusMessage('Error resetting game. Please try again.', true);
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