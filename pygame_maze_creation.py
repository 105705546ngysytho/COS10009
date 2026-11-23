import os
import pygame
import sys

DEBUG = len(sys.argv) > 1
if DEBUG:
    print("Debug mode ON")

# Window & Maze Parameters
SCREEN_WIDTH, SCREEN_HEIGHT = 600, 600
MAP_WIDTH = SCREEN_WIDTH
MAP_HEIGHT = SCREEN_HEIGHT
CELL_DIM = 60

x_cell_count = MAP_WIDTH // CELL_DIM
y_cell_count = MAP_HEIGHT // CELL_DIM

# Setup Colours
GREEN = (0, 255, 0)
YELLOW = (255, 255, 100)
RED = (255, 0, 0)


class Cell:
    def __init__(self):
        # Set pointers to None
        self.north = None
        self.south = None
        self.east = None
        self.west = None
        # record whether this cell is vacant
        # default is not vacant i.e is a wall.
        self.vacant = False
        # this stops cycles - set when you travel through a cell
        self.visited = False
        self.on_path = False

    def copy_from(self, other: "Cell"):
        """Copy attributes from another Cell instance."""
        self.north = other.north
        self.south = other.south
        self.east = other.east
        self.west = other.west
        self.vacant = other.vacant
        self.visited = other.visited
        self.on_path = other.on_path


# Create Maze Grid (dimensions: columns x rows)
maze: list[list[Cell]] = []


def create_maze_grid():
    """Populate the 2D maze grid with Cell instances."""
    maze.clear()
    for i in range(x_cell_count):
        maze.append([])
        for j in range(y_cell_count):
            maze[i].append(Cell())


# Task: Neighbour Links
# Set up the neighbour links using a while loop with a nested while loop inside.
def setup_neighbour_links():
    """Connect each cell in the maze to its north, south, east, and west neighbours."""
    x = 0
    while x < x_cell_count:
        y = 0
        while y < y_cell_count:
            cell = maze[x][y]

            if y > 0:                       # not on the top row
                cell.north = maze[x][y - 1]
            if y < y_cell_count - 1:        # not on the bottom row
                cell.south = maze[x][y + 1]
            if x < x_cell_count - 1:        # not on the right-most column
                cell.east = maze[x + 1][y]
            if x > 0:                       # not on the left-most column
                cell.west = maze[x - 1][y]

            y += 1
        x += 1


# Task: Print Maze
# Create a function to print out the maze and display the neighbour links.
def print_maze():
    """Print every cell and show 1 if the neighbour reference exists,
    0 if the reference is None."""
    x = 0
    while x < x_cell_count:
        y = 0
        while y < y_cell_count:
            cell = maze[x][y]
            print(
                "Cell x:", x, "y:", y,
                "north:", 0 if cell.north is None else 1,
                "south:", 0 if cell.south is None else 1,
                "east:", 0 if cell.east is None else 1,
                "west:", 0 if cell.west is None else 1,
            )
            y += 1
        print("------------ End of Column ------------")
        x += 1


# Start a recursive search for paths from the selected cell.
# Completing this function is NOT NECESSARY for the Maze Creation task
# (complete it later for the Maze Search task after covering Recursion).
def search(cell_x, cell_y):
    dead_end = False
    path_found = False

    # Base case: reached the east wall (exit)
    if cell_x == (MAP_WIDTH // CELL_DIM) - 1:
        if DEBUG:
            print("End of one path x:", cell_x, "y:", cell_y)

        return [[cell_x, cell_y]]  # We are at the east wall - exit

    else:
        north_path = None
        west_path = None
        east_path = None
        south_path = None

        if DEBUG:
            print("Searching. In cell x:", cell_x, "y:", cell_y)

        # INSERT MISSING CODE HERE (for Maze Search task later)

        # Pick one of the possible paths that is not None (if any):
        path = None
        if north_path is not None:
            path = north_path
        elif south_path is not None:
            path = south_path
        elif east_path is not None:
            path = east_path
        elif west_path is not None:
            path = west_path

        # A path was found:
        if path is not None:
            if DEBUG:
                print("Added x:", cell_x, "y:", cell_y)

            return [[cell_x, cell_y]] + path

        else:
            if DEBUG:
                print("Dead end x:", cell_x, "y:", cell_y)

            return None  # dead end


def walk(path):
    """Mark the cells on the given path."""
    if path is None:
        return

    for position in path:
        cell_x, cell_y = position
        cell = maze[cell_x][cell_y]
        cell.on_path = True


def main():
    """Initialize Pygame, build and print the maze, and run the main event loop."""
    pygame.init()

    # Put the game window at the RIGHT edge of the desktop so the terminal
    # (with the printed maze) stays visible on the left side for the screenshot.
    desktop_width = pygame.display.get_desktop_sizes()[0][0]
    window_x = max(0, desktop_width - SCREEN_WIDTH - 20)
    window_y = 60
    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{window_x},{window_y}"

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Maze Creation")
    clock = pygame.time.Clock()

    # Build the grid, link neighbours, and print the maze once at the start
    create_maze_grid()
    setup_neighbour_links()
    print_maze()

    # Pygame main loop
    running = True
    while running:
        # Process player inputs
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:   # Left click toggles cell vacancy
                    mouse_pos = event.pos
                    col = mouse_pos[0] // CELL_DIM
                    row = mouse_pos[1] // CELL_DIM
                    cell = maze[col][row]
                    cell.vacant = not cell.vacant
                elif event.button == 3: # Right click starts search
                    mouse_pos = event.pos
                    col = mouse_pos[0] // CELL_DIM
                    row = mouse_pos[1] // CELL_DIM
                    path = search(col, row)
                    walk(path)

        # Draw the cells onto the screen
        screen.fill((0, 0, 0))  # Clear screen with black
        for col in range(x_cell_count):
            for row in range(y_cell_count):
                cell = maze[col][row]
                color = YELLOW if cell.vacant else GREEN
                if cell.on_path:
                    color = RED
                pygame.draw.rect(
                    screen,
                    color,
                    (col * CELL_DIM, row * CELL_DIM, CELL_DIM, CELL_DIM),
                )

        pygame.display.flip()  # Update the full display Surface to the screen
        clock.tick(60)         # Wait until next frame (at 60 FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()