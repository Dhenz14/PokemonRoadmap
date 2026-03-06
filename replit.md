# Pokemon Game Project

## Overview
A multi-platform Pokemon game featuring a web-based Flask application, a Pygame desktop version, and various CLI versions (ASCII, Text). The game includes a battle system with type advantages, an AI opponent, and database persistence.

## Features
- **Real Graphics:** Uses PokeAPI for authentic Pokemon sprites in the web version.
- **Battle System:** Turn-based combat with moves, type effectiveness (18 types), accuracy, and critical hits.
- **AI Opponent:** Automated counter-attacks and random move selection.
- **Team Management:** Active Pokemon, bench (up to 5), and reserve (7) system.
- **Persistence:** PostgreSQL database (via SQLAlchemy) for saving game state and player teams.
- **Multi-platform:** Web (Flask), Desktop (Pygame/Pyxel), and Terminal (ASCII/Text).

## Tech Stack
- **Backend:** Python, Flask, SQLAlchemy, PostgreSQL.
- **Frontend:** HTML, CSS, JavaScript (Vanilla).
- **Desktop/CLI:** Pygame, Pyxel, Colorama.
- **Data Source:** PokeAPI for sprites and Pokemon data.

## Project Structure
- `web_pokemon_game.py`: Main Flask application.
- `battle_system.py`: Core battle logic and AI.
- `models.py`: Database schema.
- `static/js/battle.js`: Frontend battle logic.
- `assets/pokedata.py`: Static data for types and Pokemon stats.

## Status
The project is highly functional and robust, with a complete battle loop, team management, and persistence layer. The web version is the most feature-rich, providing a modern graphical experience.
