import sys
import random
import pygame
import math

# ------------------------------------------------------------
# N-Queens Hill Climbing Solver
# ------------------------------------------------------------
class NQueensHillClimbing:
    def __init__(self, n):
        self.n = n
        self.reset()

    def reset(self):
        """Initialize a random board (one queen per column)."""
        # board[col] = row (0 .. n-1)
        self.board = [random.randrange(self.n) for _ in range(self.n)]
        self.conflicts = self.compute_conflicts()
        self.steps = 0
        self.restarts = 0

    def compute_conflicts(self, board=None):
        """Return the number of attacking queen pairs."""
        if board is None:
            board = self.board
        conflicts = 0
        n = self.n
        for i in range(n):
            for j in range(i + 1, n):
                if board[i] == board[j]:
                    conflicts += 1
                elif abs(board[i] - board[j]) == abs(i - j):
                    conflicts += 1
        return conflicts

    def get_best_move(self):
        """Evaluate all possible moves (move one queen to another row in its column).
        Returns (best_conflicts, best_move_col, best_move_row) where best_move_col = -1 if no improvement."""
        best_conflicts = self.conflicts
        best_move = None  # (col, new_row)

        # Try moving each queen to every other row in its column
        for col in range(self.n):
            current_row = self.board[col]
            for new_row in range(self.n):
                if new_row == current_row:
                    continue
                # temporary move
                old_row = self.board[col]
                self.board[col] = new_row
                new_conflicts = self.compute_conflicts()
                self.board[col] = old_row  # revert

                if new_conflicts < best_conflicts:
                    best_conflicts = new_conflicts
                    best_move = (col, new_row)
        return best_conflicts, best_move

    def step(self):
        """Perform one hill-climbing step (or restart if stuck). Returns True if solution found."""
        if self.conflicts == 0:
            return True  # already solved

        best_conflicts, best_move = self.get_best_move()

        if best_move is not None and best_conflicts < self.conflicts:
            # Apply the best move
            col, new_row = best_move
            self.board[col] = new_row
            self.conflicts = best_conflicts
            self.steps += 1
            return self.conflicts == 0
        else:
            # Local minimum or plateau -> random restart
            self.reset()
            self.restarts += 1
            return False

# ------------------------------------------------------------
# Pygame Visualisation
# ------------------------------------------------------------
class Visualiser:
    def __init__(self, solver, screen_size=800):
        pygame.init()
        self.solver = solver
        self.n = solver.n
        self.screen_size = screen_size
        self.cell_size = screen_size // self.n
        self.screen = pygame.display.set_mode((screen_size, screen_size + 50))
        pygame.display.set_caption(f"N-Queens Hill Climbing (N={self.n})")
        self.font = pygame.font.SysFont("Arial", 20)
        self.clock = pygame.time.Clock()

    def draw_board(self):
        """Draw chessboard and queens."""
        colors = [pygame.Color(240, 217, 181), pygame.Color(181, 136, 99)]
        for row in range(self.n):
            for col in range(self.n):
                color = colors[(row + col) % 2]
                rect = pygame.Rect(col * self.cell_size, row * self.cell_size,
                                   self.cell_size, self.cell_size)
                pygame.draw.rect(self.screen, color, rect)

        # Draw queens (simple circles)
        for col, row in enumerate(self.solver.board):
            center_x = col * self.cell_size + self.cell_size // 2
            center_y = row * self.cell_size + self.cell_size // 2
            radius = self.cell_size // 3
            pygame.draw.circle(self.screen, (50, 50, 150), (center_x, center_y), radius)
            pygame.draw.circle(self.screen, (0, 0, 0), (center_x, center_y), radius, 2)

        # Draw conflict highlights (red corners on queens that are attacked)
        # compute attacked rows / diagonals simply (optional)
        conflicts = self.solver.conflicts
        # For a cleaner look we skip per-queen highlighting, only show total conflicts.

    def draw_info(self):
        """Show conflicts, steps, restarts."""
        info_y = self.screen_size + 5
        texts = [
            f"Conflicts: {self.solver.conflicts}",
            f"Steps: {self.solver.steps}",
            f"Restarts: {self.solver.restarts}"
        ]
        for i, text in enumerate(texts):
            label = self.font.render(text, True, (255, 255, 255))
            self.screen.blit(label, (10 + i * 180, info_y))

        if self.solver.conflicts == 0:
            solved_text = self.font.render("SOLVED!", True, (0, 255, 0))
            self.screen.blit(solved_text, (self.screen_size // 2 - 40, info_y))

    def run(self, delay_ms=300):
        """Main loop: performs one hill climbing step every `delay_ms` milliseconds."""
        running = True
        solved = False
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break

            if not solved:
                solved = self.solver.step()
                self.draw_board()
                self.draw_info()
                pygame.display.flip()
                self.clock.tick(60)
                pygame.time.wait(delay_ms)
            else:
                # keep displaying the final board
                self.draw_board()
                self.draw_info()
                pygame.display.flip()
                self.clock.tick(60)

        pygame.quit()

# ------------------------------------------------------------
# Main
# ------------------------------------------------------------
if __name__ == "__main__":
    n = 8
    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
            if n < 4:
                print("N must be at least 4. Using N=4.")
                n = 4
        except ValueError:
            print("Invalid N. Using default N=8.")

    solver = NQueensHillClimbing(n)
    visual = Visualiser(solver, screen_size=min(800, 50 * n))
    visual.run(delay_ms=300)
