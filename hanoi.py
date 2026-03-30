import pygame
import sys
import time

# --- Configuration ---
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
FPS = 60

# Colors (Modern Palette)
COLOR_BG = (245, 247, 250)      # Soft off-white
COLOR_ROD = (160, 174, 192)     # Muted gray-blue
COLOR_UI_TEXT = (45, 55, 72)    # Dark gray
COLOR_UI_ACCENT = (74, 144, 226) # Bright blue
COLOR_UI_HOVER = (98, 161, 235)
COLOR_UI_SUCCESS = (72, 199, 142)

DISK_COLORS = [
    (255, 107, 107), # Coral Red
    (255, 159, 67),  # Orange
    (254, 202, 87),  # Yellow
    (29, 209, 161),  # Turquoise
    (72, 219, 251),  # Sky Blue
    (84, 160, 255),  # Periwinkle
    (95, 39, 205),   # Purple
    (238, 82, 160)   # Pink
]

# Sizes
ROD_WIDTH = 12
ROD_HEIGHT = 300
DISK_HEIGHT = 28
ROD_SPACING = 250
MAX_DISKS = 8

class Animation:
    def __init__(self, disk_size, start_pos, end_pos, duration=0.5):
        self.disk_size = disk_size
        self.start_pos = start_pos  # (x, y)
        self.end_pos = end_pos      # (x, y)
        self.duration = duration
        self.start_time = time.time()
        self.progress = 0
        self.finished = False
        
        # Path: Up -> Across -> Down
        # Peak height for transit
        self.peak_y = 120
        self.mid1 = (start_pos[0], self.peak_y)
        self.mid2 = (end_pos[0], self.peak_y)

    def update(self):
        elapsed = time.time() - self.start_time
        self.progress = min(1.0, elapsed / self.duration)
        
        if self.progress < 0.33: # Phase 1: Up
            p = self.progress / 0.33
            curr_x = self.start_pos[0]
            curr_y = self.start_pos[1] + (self.mid1[1] - self.start_pos[1]) * p
        elif self.progress < 0.66: # Phase 2: Across
            p = (self.progress - 0.33) / 0.33
            curr_x = self.mid1[0] + (self.mid2[0] - self.mid1[0]) * p
            curr_y = self.mid1[1]
        else: # Phase 3: Down
            p = (self.progress - 0.66) / 0.34
            curr_x = self.mid2[0]
            curr_y = self.mid2[1] + (self.end_pos[1] - self.mid2[1]) * p
            
        if self.progress >= 1.0:
            self.finished = True
            
        return (curr_x, curr_y)

class HanoiGame:
    def __init__(self, num_disks=5):
        self.num_disks = num_disks
        self.rod_positions = [SCREEN_WIDTH // 4, SCREEN_WIDTH // 2, 3 * SCREEN_WIDTH // 4]
        self.base_y = SCREEN_HEIGHT - 120
        self.reset()
        
    def reset(self):
        self.rods = [list(range(self.num_disks, 0, -1)), [], []]
        self.selected_rod = None
        self.moves = 0
        self.start_time = None
        self.won = False
        self.message = "Goal: Move all disks to the third rod!"
        self.animation = None
        self.animating_disk = None
        self.pending_move = None

    def select_rod(self, index):
        if self.won or self.animation: return
        
        if self.selected_rod is None:
            if self.rods[index]:
                self.selected_rod = index
                self.message = "Pick destination rod."
        else:
            if self.selected_rod == index:
                self.selected_rod = None
                self.message = "Deselected."
            else:
                self.start_move(self.selected_rod, index)
                self.selected_rod = None

    def start_move(self, from_idx, to_idx):
        if not self.rods[from_idx]: return
        
        disk = self.rods[from_idx][-1]
        
        # Check validation
        if self.rods[to_idx] and self.rods[to_idx][-1] < disk:
            self.message = "Smaller disks cannot support larger ones!"
            return
        
        # Initialize Animation
        start_x = self.rod_positions[from_idx]
        start_y = self.base_y - len(self.rods[from_idx]) * DISK_HEIGHT
        
        end_x = self.rod_positions[to_idx]
        end_y = self.base_y - (len(self.rods[to_idx]) + 1) * DISK_HEIGHT
        
        self.animation = Animation(disk, (start_x, start_y), (end_x, end_y))
        self.animating_disk = disk
        self.pending_move = (from_idx, to_idx)
        
        # Optimistic pop for visual
        self.rods[from_idx].pop()
        
        if self.start_time is None:
            self.start_time = time.time()

    def finalize_move(self):
        if not self.pending_move: return
        from_idx, to_idx = self.pending_move
        self.rods[to_idx].append(self.animating_disk)
        self.animation = None
        self.animating_disk = None
        self.pending_move = None
        self.moves += 1
        self.check_win()

    def check_win(self):
        if len(self.rods[2]) == self.num_disks:
            self.won = True
            self.message = "Incredible Job!"

def draw_disk(screen, x, y, size):
    disk_width = 40 + size * 22
    disk_color = DISK_COLORS[(size - 1) % len(DISK_COLORS)]
    dx = x - disk_width // 2
    dy = y
    
    # Shadow
    pygame.draw.rect(screen, (max(0, disk_color[0]-40), max(0, disk_color[1]-40), max(0, disk_color[2]-40)), 
                    (dx, dy + 3, disk_width, DISK_HEIGHT), border_radius=10)
    # Body
    pygame.draw.rect(screen, disk_color, (dx, dy, disk_width, DISK_HEIGHT), border_radius=10)
    # Highlight
    pygame.draw.rect(screen, (min(255, disk_color[0]+30), min(255, disk_color[1]+30), min(255, disk_color[2]+30)), 
                    (dx + 10, dy + 5, disk_width - 20, 4), border_radius=5)

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Tower of Hanoi - Modern")
    clock = pygame.time.Clock()
    
    # Fonts
    try:
        font_main = pygame.font.SysFont("Verdana", 18)
        font_medium = pygame.font.SysFont("Verdana", 24, bold=True)
        font_large = pygame.font.SysFont("Verdana", 42, bold=True)
    except:
        font_main = pygame.font.SysFont("Arial", 18)
        font_medium = pygame.font.SysFont("Arial", 24, bold=True)
        font_large = pygame.font.SysFont("Arial", 42, bold=True)
    
    game = HanoiGame(5)
    
    while True:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    # Check Rod clicks
                    found_rod = False
                    for i, x in enumerate(game.rod_positions):
                        rod_rect = pygame.Rect(x - 80, game.base_y - ROD_HEIGHT, 160, ROD_HEIGHT + 40)
                        if rod_rect.collidepoint(mouse_pos):
                            game.select_rod(i)
                            found_rod = True
                            break
                    
                    if not found_rod:
                        # Difficulty Buttons
                        for i in range(3, 9):
                            btn_rect = pygame.Rect(80 + (i-3)*45, 105, 35, 35)
                            if btn_rect.collidepoint(mouse_pos):
                                game.num_disks = i
                                game.reset()
                        
                        # Reset Button
                        reset_rect = pygame.Rect(SCREEN_WIDTH - 130, 22, 110, 45)
                        if reset_rect.collidepoint(mouse_pos):
                            game.reset()
                            
                elif event.button == 3: # Right click
                    game.selected_rod = None
                    game.message = "Deselected."

        # --- Update Animation ---
        anim_pos = None
        if game.animation:
            anim_pos = game.animation.update()
            if game.animation.finished:
                game.finalize_move()
                anim_pos = None

        # --- Rendering ---
        screen.fill(COLOR_BG)
        
        # Base
        pygame.draw.rect(screen, COLOR_ROD, (40, game.base_y, SCREEN_WIDTH - 80, 12), border_radius=6)
        
        # Drawing Rods
        for i, x in enumerate(game.rod_positions):
            color = COLOR_ROD
            if game.selected_rod == i:
                color = COLOR_UI_ACCENT
                pygame.draw.circle(screen, COLOR_UI_ACCENT, (x, game.base_y - ROD_HEIGHT - 30), 8)
            
            # Hover Area
            rod_rect = pygame.Rect(x - 80, game.base_y - ROD_HEIGHT, 160, ROD_HEIGHT + 40)
            if rod_rect.collidepoint(mouse_pos) and not game.won and not game.animation:
                pygame.draw.rect(screen, (235, 240, 250), rod_rect, border_radius=20)

            # Rod
            pygame.draw.rect(screen, color, (x - ROD_WIDTH//2, game.base_y - ROD_HEIGHT, ROD_WIDTH, ROD_HEIGHT), border_radius=6)
            
            # Disks
            for j, disk_size in enumerate(game.rods[i]):
                dy = game.base_y - (j + 1) * DISK_HEIGHT
                draw_disk(screen, x, dy, disk_size)

        # Draw Animating Disk separately
        if anim_pos:
            draw_disk(screen, anim_pos[0], anim_pos[1], game.animating_disk)

        # --- UI Overlay ---
        # Header bar
        pygame.draw.rect(screen, (255, 255, 255), (0, 0, SCREEN_WIDTH, 90))
        pygame.draw.line(screen, (220, 220, 220), (0, 90), (SCREEN_WIDTH, 90), 2)
        
        title_txt = font_large.render("TOWER OF HANOI", True, COLOR_UI_ACCENT)
        screen.blit(title_txt, (20, 20))
        
        # Stats
        moves_txt = font_medium.render(f"Moves: {game.moves}", True, COLOR_UI_TEXT)
        screen.blit(moves_txt, (SCREEN_WIDTH // 2 - 60, 30))
        
        if game.start_time and not game.won:
            elapsed = int(time.time() - game.start_time)
            time_txt = font_medium.render(f"Time: {elapsed}s", True, COLOR_UI_TEXT)
            screen.blit(time_txt, (SCREEN_WIDTH // 2 + 100, 30))

        # Difficulty Buttons
        diff_label = font_main.render("Disks:", True, COLOR_UI_TEXT)
        screen.blit(diff_label, (25, 110))
        for i in range(3, 9):
            btn_rect = pygame.Rect(80 + (i-3)*45, 105, 35, 35)
            # Active color
            btn_bg = (255, 255, 255)
            txt_color = COLOR_UI_TEXT
            if game.num_disks == i:
                btn_bg = COLOR_UI_ACCENT
                txt_color = (255, 255, 255)
            elif btn_rect.collidepoint(mouse_pos):
                btn_bg = (235, 245, 255)
                
            pygame.draw.rect(screen, btn_bg, btn_rect, border_radius=5)
            pygame.draw.rect(screen, COLOR_UI_ACCENT, btn_rect, 2, border_radius=5)
            
            num_txt = font_main.render(str(i), True, txt_color)
            screen.blit(num_txt, (btn_rect.centerx - num_txt.get_width()//2, btn_rect.centery - num_txt.get_height()//2))

        # Message
        msg_color = COLOR_UI_TEXT
        if "cannot" in game.message or "Smaller" in game.message: msg_color = (220, 80, 80)
        elif game.won: msg_color = COLOR_UI_SUCCESS
        
        msg_surface = font_medium.render(game.message, True, msg_color)
        screen.blit(msg_surface, (SCREEN_WIDTH // 2 - msg_surface.get_width() // 2, game.base_y + 60))

        # Reset button
        reset_rect = pygame.Rect(SCREEN_WIDTH - 130, 22, 110, 45)
        btn_color = COLOR_UI_ACCENT
        if reset_rect.collidepoint(mouse_pos): btn_color = COLOR_UI_HOVER
        pygame.draw.rect(screen, btn_color, reset_rect, border_radius=10)
        reset_txt = font_medium.render("RESET", True, (255, 255, 255))
        screen.blit(reset_txt, (reset_rect.centerx - reset_txt.get_width()//2, reset_rect.centery - reset_txt.get_height()//2))

        # Win State Overlay
        if game.won:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 200))
            screen.blit(overlay, (0, 0))
            
            win_banner = font_large.render("VICTORY!", True, COLOR_UI_SUCCESS)
            screen.blit(win_banner, (SCREEN_WIDTH // 2 - win_banner.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
            
            score_txt = font_medium.render(f"Solved in {game.moves} moves!", True, COLOR_UI_TEXT)
            screen.blit(score_txt, (SCREEN_WIDTH // 2 - score_txt.get_width() // 2, SCREEN_HEIGHT // 2 - 10))
            
            instr_txt = font_main.render("Press RESET to play again", True, COLOR_ROD)
            screen.blit(instr_txt, (SCREEN_WIDTH // 2 - instr_txt.get_width() // 2, SCREEN_HEIGHT // 2 + 40))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
