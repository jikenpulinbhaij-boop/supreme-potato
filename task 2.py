import random
import os
from termcolor import colored

# ---------- Function 1: Initialize Game ----------
def init_game():
    """
    Initializes the game state, including the map, UI elements, and colors.
    The map is converted to a list of lists for easier modification.
    A separate 'terrain' map is created to remember where pills are.
    """
    # Original map layout as a list of strings
    game_map_strings = [
        "|--------|",
        "|G..|..G.|",
        "|...PP...|",
        "|G....@|.|",
        "|...P..|.|",
        "|--------|"
    ]

    # Convert the map to a list of lists of characters for easier mutation
    game_map = [list(row) for row in game_map_strings]

    # Create a terrain map that stores the static elements (walls, pills, empty spaces)
    # This is used to restore the correct tile when a ghost moves.
    terrain_map = []
    pacman_pos = None
    ghosts_pos = []
    for r, row_list in enumerate(game_map):
        new_row = []
        for c, char in enumerate(row_list):
            if char == '@':
                pacman_pos = [r, c]
                new_row.append('.')
            elif char == 'G':
                ghosts_pos.append([r, c])
                new_row.append('.')
            else:
                new_row.append(char)
        terrain_map.append(new_row)

    # UI elements for drawing the game board
    ui = {
        "wall": ["......", "......", "......", "......"],
        "ghost": [" .-.  ", "| OO| ", "|   | ", "'^^^' "],
        "pacman": [" .--. ", "/ _.-'", "\\  '-.", " '--' "],
        "empty": ["      ", "      ", "      ", "      "],
        "pill": ["      ", " .-.  ", " '-'  ", "      "],
    }

    # Color mapping for different game elements
    colors = {
        "wall": "blue",
        "ghost": "red",
        "pacman": "yellow",
        "pill": "white",
    }

    return {
        "map": game_map,
        "terrain_map": terrain_map,
        "ui": ui,
        "colors": colors,
        "pacman_pos": pacman_pos,
        "ghosts_pos": ghosts_pos,
        "game_finished": False,
        "win": False,
    }


# ---------- Function 2: Draw Board ----------
def draw(state, final=False):
    """
    Clears the screen and draws the current state of the game board.
    """
    game_map, ui, colors = state["map"], state["ui"], state["colors"]
    final_color = "green" if final and state["win"] else \
                  "red" if final and not state["win"] else None

    # Clear the terminal screen
    os.system('cls' if os.name == 'nt' else 'clear')

    # Draw the map row by row, character by character
    for row in game_map:
        for piece_part_index in range(4): # Each character is 4 lines tall
            for char in row:
                if char == 'G':
                    color = final_color or colors["ghost"]
                    print(colored(ui["ghost"][piece_part_index], color), end='')
                elif char in ('|', '-'):
                    color = final_color or colors["wall"]
                    print(colored(ui["wall"][piece_part_index], color), end='')
                elif char == '@':
                    color = final_color or colors["pacman"]
                    print(colored(ui["pacman"][piece_part_index], color), end='')
                elif char == '.':
                    color = final_color or "white"
                    print(colored(ui["empty"][piece_part_index], color), end='')
                elif char == 'P':
                    color = final_color or colors["pill"]
                    print(colored(ui["pill"][piece_part_index], color), end='')
            print() # Newline after each part of the row
    print()


# ---------- Function 3: Run Game ----------
def run_game(state):
    """
    Main game loop that handles player input, character movement, and game logic.
    """
    while not state["game_finished"]:
        draw(state)

        # --- Ghost Movement ---
        new_ghost_positions = []
        # ERROR FIX: Track destinations to prevent ghosts from colliding or disappearing.
        claimed_destinations = set()

        for g_pos in state["ghosts_pos"]:
            gx, gy = g_pos
            # Ghosts move randomly
            dx, dy = random.choice([(0, 1), (1, 0), (0, -1), (-1, 0)])
            nx, ny = gx + dx, gy + dy

            # Check if the new position is valid and not claimed by another ghost this turn
            if (0 <= nx < len(state["map"]) and
                0 <= ny < len(state["map"][0]) and
                state["map"][nx][ny] not in ['|', '-', 'G'] and
                (nx, ny) not in claimed_destinations):
                
                # Restore the tile the ghost was on, using the terrain map
                state["map"][gx][gy] = state["terrain_map"][gx][gy]
                new_ghost_positions.append([nx, ny])
                claimed_destinations.add((nx, ny))
            else:
                # Ghost is blocked, it stays in its current position
                new_ghost_positions.append([gx, gy])

        state["ghosts_pos"] = new_ghost_positions
        
        # Apply ghost moves to the map and check for Pac-Man collision
        for gx, gy in state["ghosts_pos"]:
            if state["map"][gx][gy] == '@':
                state["game_finished"] = True
                state["win"] = False
            else:
                state["map"][gx][gy] = 'G'
        
        if state["game_finished"]:
            break

        # --- Pac-Man Movement ---
        px, py = state["pacman_pos"]
        
        # Get player input
        key = input("Move (WASD), or Q to quit: ").lower()
        if key == 'q':
            print("Quitting game.")
            return

        moves = {'w': (-1, 0), 's': (1, 0), 'a': (0, -1), 'd': (0, 1)}
        dx, dy = moves.get(key, (0, 0))
        nx, ny = px + dx, py + dy

        # Check for invalid moves
        if not (0 <= nx < len(state["map"]) and 0 <= ny < len(state["map"][0])):
            continue
        if state["map"][nx][ny] in ('|', '-'):
            continue
        
        # Check for collision with a ghost
        if state["map"][nx][ny] == 'G':
            state["game_finished"] = True
            state["win"] = False
            break

        # ERROR FIX: If Pacman eats a pill, update the terrain so it doesn't respawn.
        if state["map"][nx][ny] == 'P':
            state["terrain_map"][nx][ny] = '.'

        # Move Pac-Man
        state["map"][px][py] = '.'
        state["map"][nx][ny] = '@'
        state["pacman_pos"] = [nx, ny]

        # --- Win Condition Check ---
        pills = sum(row.count('P') for row in state["map"])
        if pills == 0:
            state["game_finished"] = True
            state["win"] = True

    # --- Game Over ---
    draw(state, final=True)
    print("You win! :)" if state["win"] else "You lost! :/")


# ---------- Main ----------
if __name__ == "__main__":
    game_state = init_game()
    run_game(game_state)
s