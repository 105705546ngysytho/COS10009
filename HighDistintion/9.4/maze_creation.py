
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
        self.north = None
        self.south = None
        self.east = None
        self.west = None
        self.vacant = False
        self.visited = False
        self.on_path = False

    def copy_from(self, other: "Cell"):
        self.north = other.north
        self.south = other.south
        self.east = other.east
        self.west = other.west
        self.vacant = other.vacant
        self.visited = other.visited
        self.on_path = other.on_path


# Create Maze Grid
maze: list[list[Cell]] = []


def create_maze_grid():
    maze.clear()

    for i in range(x_cell_count):
        maze.append([])
        for j in range(y_cell_count):
            maze[i].append(Cell())


# Set up neighbour links using nested while loops
def setup_neighbour_links():
    x = 0

    while x < x_cell_count:
        y = 0

        while y < y_cell_count:
            cell = maze[x][y]

            if y > 0:
                cell.north = maze[x][y - 1]

            if y < y_cell_count - 1:
                cell.south = maze[x][y + 1]

            if x < x_cell_count - 1:
                cell.east = maze[x + 1][y]

            if x > 0:
                cell.west = maze[x - 1][y]

            y += 1

        x += 1


# Print Maze
def print_maze():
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
                "west:", 0 if cell.west is None else 1
            )

            y += 1

        print("------------ End of Column ------------")
        x += 1


# Recursive search for a path to the right side
def search(cell_x, cell_y):
    cell = maze[cell_x][cell_y]

    # Check if the cell is a wall or already visited
    if not cell.vacant or cell.visited:
        return None

    # Mark current cell as visited
    cell.visited = True

    # Base case: reached the east wall (exit)
    if cell_x == x_cell_count - 1:
        if DEBUG:
            print("End of one path x:", cell_x, "y:", cell_y)

        return [[cell_x, cell_y]]

    else:
        north_path = None
        west_path = None
        east_path = None
        south_path = None

        if DEBUG:
            print("Searching. In cell x:", cell_x, "y:", cell_y)

        # Check North
        if cell.north is not None:
            if cell.north.vacant and not cell.north.visited:
                north_path = search(cell_x, cell_y - 1)

        # Check South
        if north_path is None and cell.south is not None:
            if cell.south.vacant and not cell.south.visited:
                south_path = search(cell_x, cell_y + 1)

        # Check East
        if north_path is None and south_path is None:
            if cell.east is not None:
                if cell.east.vacant and not cell.east.visited:
                    east_path = search(cell_x + 1, cell_y)

        # Check West
        if north_path is None and south_path is None and east_path is None:
            if cell.west is not None:
                if cell.west.vacant and not cell.west.visited:
                    west_path = search(cell_x - 1, cell_y)

        # Pick one of the possible paths
        path = None

        if north_path is not None:
            path = north_path
        elif south_path is not None:
            path = south_path
        elif east_path is not None:
            path = east_path
        elif west_path is not None:
            path = west_path

        # A path was found
        if path is not None:
            if DEBUG:
                print("Added x:", cell_x, "y:", cell_y)

            return [[cell_x, cell_y]] + path

        else:
            if DEBUG:
                print("Dead end x:", cell_x, "y:", cell_y)

            return None


# Mark cells on the found path
def walk(path):
    if path is None:
        return

    for position in path:
        cell_x, cell_y = position
        cell = maze[cell_x][cell_y]
        cell.on_path = True


def main():
    pygame.init()

    desktop_width = pygame.display.get_desktop_sizes()[0][0]
    window_x = max(0, desktop_width - SCREEN_WIDTH - 20)
    window_y = 60
    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{window_x},{window_y}"

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Maze Creation")
    clock = pygame.time.Clock()

    # Build maze and neighbour links
    create_maze_grid()
    setup_neighbour_links()
    print_maze()

    running = True

    while running:
        # Process player inputs
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos
                col = mouse_pos[0] // CELL_DIM
                row = mouse_pos[1] // CELL_DIM

                if 0 <= col < x_cell_count and 0 <= row < y_cell_count:

                    # Left click: toggle cell vacancy
                    if event.button == 1:
                        cell = maze[col][row]
                        cell.vacant = not cell.vacant

                        # Clear previous search results
                        for x in range(x_cell_count):
                            for y in range(y_cell_count):
                                maze[x][y].visited = False
                                maze[x][y].on_path = False

                    # Right click: start recursive search
                    elif event.button == 3:

                        # Start only from a yellow cell
                        # on the left-most side
                        if col == 0 and maze[col][row].vacant:

                            # Reset previous search
                            for x in range(x_cell_count):
                                for y in range(y_cell_count):
                                    maze[x][y].visited = False
                                    maze[x][y].on_path = False

                            path = search(col, row)
                            walk(path)

        # Draw the maze
        screen.fill((0, 0, 0))

        for col in range(x_cell_count):
            for row in range(y_cell_count):
                cell = maze[col][row]

                color = YELLOW if cell.vacant else GREEN

                if cell.on_path:
                    color = RED

                pygame.draw.rect(
                    screen,
                    color,
                    (
                        col * CELL_DIM,
                        row * CELL_DIM,
                        CELL_DIM - 1,
                        CELL_DIM - 1
                    )
                )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
