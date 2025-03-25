import pygame
from assets.pokedata import COLORS

class UI:
    """Handles the user interface for the Pokémon game"""
    
    def __init__(self, game_state, width, height):
        self.game_state = game_state
        self.width = width
        self.height = height
        
        # Layout dimensions for different areas
        self.active_area = (50, 50, 150, 150)  # x, y, width, height
        self.bench_area = (50, 220, 550, 150)
        self.reserve_area = (50, 390, 550, 150)
        
        # Calculate UI configurations for hit detection
        self.ui_config = {
            "active_area": self.active_area,
            "bench_area": self.bench_area,
            "reserve_area": self.reserve_area
        }
        
        # Initialize fonts
        pygame.font.init()
        self.title_font = pygame.font.Font(None, 36)
        self.card_font = pygame.font.Font(None, 20)
        self.label_font = pygame.font.Font(None, 24)
    
    def draw(self, screen, sprites):
        """Draw the game UI with all Pokémon"""
        # Fill background
        screen.fill(COLORS["BACKGROUND"])
        
        # Draw section backgrounds
        self._draw_background(screen)
        
        # Draw section labels
        self._draw_labels(screen)
        
        # Draw Pokémon in each section
        self._draw_active_pokemon(screen, sprites)
        self._draw_bench_pokemon(screen, sprites)
        self._draw_reserve_pokemon(screen, sprites)
        
        # Draw instructions
        self._draw_instructions(screen)
    
    def _draw_background(self, screen):
        """Draw the background sections for different areas"""
        # Active Pokémon area
        pygame.draw.rect(screen, COLORS["ACTIVE_AREA"], self.active_area, border_radius=10)
        pygame.draw.rect(screen, COLORS["DARK_BLUE"], self.active_area, width=2, border_radius=10)
        
        # Bench Pokémon area
        pygame.draw.rect(screen, COLORS["BENCH_AREA"], self.bench_area, border_radius=10)
        pygame.draw.rect(screen, COLORS["GREEN"], self.bench_area, width=2, border_radius=10)
        
        # Reserve Pokémon area
        pygame.draw.rect(screen, COLORS["RESERVE_AREA"], self.reserve_area, border_radius=10)
        pygame.draw.rect(screen, COLORS["RED"], self.reserve_area, width=2, border_radius=10)
    
    def _draw_labels(self, screen):
        """Draw labels for each area"""
        # Active Pokémon label
        active_label = self.label_font.render("ACTIVE POKÉMON", True, COLORS["DARK_BLUE"])
        screen.blit(active_label, (self.active_area[0] + 15, self.active_area[1] - 25))
        
        # Bench Pokémon label
        bench_label = self.label_font.render("BENCH POKÉMON", True, COLORS["GREEN"])
        screen.blit(bench_label, (self.bench_area[0] + 15, self.bench_area[1] - 25))
        
        # Reserve Pokémon label
        reserve_label = self.label_font.render("RESERVE POKÉMON", True, COLORS["RED"])
        screen.blit(reserve_label, (self.reserve_area[0] + 15, self.reserve_area[1] - 25))
    
    def _draw_active_pokemon(self, screen, sprites):
        """Draw the active Pokémon"""
        if self.game_state.active_pokemon:
            x = self.active_area[0] + (self.active_area[2] - 100) // 2
            y = self.active_area[1] + 15
            self.game_state.active_pokemon.draw(screen, x, y, sprites, self.card_font)
    
    def _draw_bench_pokemon(self, screen, sprites):
        """Draw the bench Pokémon"""
        card_width = 100
        card_spacing = 10
        start_x = self.bench_area[0] + 10
        y = self.bench_area[1] + 15
        
        for i, pokemon in enumerate(self.game_state.bench_pokemon):
            x = start_x + i * (card_width + card_spacing)
            pokemon.draw(screen, x, y, sprites, self.card_font)
    
    def _draw_reserve_pokemon(self, screen, sprites):
        """Draw the reserve Pokémon"""
        card_width = 100
        card_spacing = 10
        start_x = self.reserve_area[0] + 10
        y = self.reserve_area[1] + 15
        
        for i, pokemon in enumerate(self.game_state.reserve_pokemon):
            x = start_x + i * (card_width + card_spacing)
            pokemon.draw(screen, x, y, sprites, self.card_font)
    
    def _draw_instructions(self, screen):
        """Draw game instructions"""
        instructions = [
            "Instructions:",
            "1. Click a Pokémon to select it",
            "2. Click another Pokémon to swap positions",
            "3. Press ESC to quit"
        ]
        
        y = 10
        for line in instructions:
            text = self.card_font.render(line, True, COLORS["BLACK"])
            screen.blit(text, (650, y))
            y += 20
        
        # Draw selected Pokémon info
        if self.game_state.selected_pokemon:
            y += 20
            selected_text = self.card_font.render("Selected: " + self.game_state.selected_pokemon.name, 
                                                True, COLORS["BLUE"])
            screen.blit(selected_text, (650, y))
    
    def handle_click(self, x, y):
        """Handle mouse clicks on Pokémon"""
        position, index = self.game_state.get_pokemon_at_position(x, y, self.ui_config)
        
        if position:
            if self.game_state.selected_pokemon:
                # If we already have a Pokémon selected, try to swap
                return self.game_state.swap_pokemon(position, index)
            else:
                # Otherwise, select the clicked Pokémon
                return self.game_state.select_pokemon(position, index)
        
        return False