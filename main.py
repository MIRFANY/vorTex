import pygame
import math
import random
import asyncio

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (100, 150, 255)
RED = (255, 50, 50)
CYAN = (0, 255, 255)
PURPLE = (150, 50, 200)

# Physics Constants
GRAVITY_STRENGTH = 150  # Inward pull toward vortex
CENTRIFUGAL_FORCE = 250  # Outward force when spacebar held
ORBITAL_SPEED = 2.5  # Angular velocity
DEBRIS_SPEED = 80  # Pixels per second toward center

# Game Constants
VORTEX_RADIUS = 30  # Danger zone radius
PLAYER_RADIUS = 8
DEBRIS_SIZE = 15
DEBRIS_SPAWN_INTERVAL = 1.5  # Seconds between debris spawns
INITIAL_ORBIT_DISTANCE = 200


class Player:
    """Player character - a circle orbiting the vortex center"""
    
    def __init__(self, center_x, center_y, distance):
        self.center_x = center_x
        self.center_y = center_y
        self.distance = distance  # Distance from vortex center
        self.angle = 0  # Current angle in radians
        self.radius = PLAYER_RADIUS
        
    def update(self, dt, spacebar_held):
        """Update player position based on physics"""
        # Apply angular velocity (orbit around center)
        self.angle += ORBITAL_SPEED * dt
        
        # Apply radial forces
        if spacebar_held:
            # Push outward
            self.distance += CENTRIFUGAL_FORCE * dt
        else:
            # Pull inward
            self.distance -= GRAVITY_STRENGTH * dt
        
        # Clamp distance to prevent going off-screen or too far
        max_distance = min(SCREEN_WIDTH, SCREEN_HEIGHT) // 2 - 50
        self.distance = max(0, min(self.distance, max_distance))
    
    def get_position(self):
        """Get current x, y coordinates"""
        x = self.center_x + self.distance * math.cos(self.angle)
        y = self.center_y + self.distance * math.sin(self.angle)
        return (x, y)
    
    def draw(self, screen):
        """Draw the player"""
        pos = self.get_position()
        pygame.draw.circle(screen, CYAN, (int(pos[0]), int(pos[1])), self.radius)
        # Add a glow effect
        pygame.draw.circle(screen, WHITE, (int(pos[0]), int(pos[1])), self.radius // 2)
    
    def is_touching_vortex(self, vortex_radius):
        """Check if player is touching the vortex center"""
        return self.distance <= vortex_radius + self.radius


class Debris:
    """Obstacle - red square moving toward the vortex center"""
    
    def __init__(self, center_x, center_y):
        self.center_x = center_x
        self.center_y = center_y
        self.size = DEBRIS_SIZE
        
        # Spawn from random edge
        edge = random.choice(['top', 'bottom', 'left', 'right'])
        if edge == 'top':
            self.x = random.randint(0, SCREEN_WIDTH)
            self.y = 0
        elif edge == 'bottom':
            self.x = random.randint(0, SCREEN_WIDTH)
            self.y = SCREEN_HEIGHT
        elif edge == 'left':
            self.x = 0
            self.y = random.randint(0, SCREEN_HEIGHT)
        else:  # right
            self.x = SCREEN_WIDTH
            self.y = random.randint(0, SCREEN_HEIGHT)
        
        # Calculate direction toward center
        dx = self.center_x - self.x
        dy = self.center_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Normalize and set velocity
        self.vx = (dx / distance) * DEBRIS_SPEED
        self.vy = (dy / distance) * DEBRIS_SPEED
    
    def update(self, dt):
        """Move debris toward center"""
        self.x += self.vx * dt
        self.y += self.vy * dt
    
    def draw(self, screen):
        """Draw the debris"""
        rect = pygame.Rect(
            int(self.x - self.size // 2),
            int(self.y - self.size // 2),
            self.size,
            self.size
        )
        pygame.draw.rect(screen, RED, rect)
        # Add border
        pygame.draw.rect(screen, (255, 150, 150), rect, 2)
    
    def is_off_center(self, vortex_radius):
        """Check if debris reached the vortex center"""
        dx = self.center_x - self.x
        dy = self.center_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        return distance <= vortex_radius
    
    def collides_with_player(self, player_pos, player_radius):
        """Check collision with player"""
        px, py = player_pos
        dx = self.x - px
        dy = self.y - py
        distance = math.sqrt(dx**2 + dy**2)
        return distance <= (self.size // 2 + player_radius)


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Vortex - Survive the Pull!")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_over = False
        
        # Game objects
        self.center_x = SCREEN_WIDTH // 2
        self.center_y = SCREEN_HEIGHT // 2
        self.player = Player(self.center_x, self.center_y, INITIAL_ORBIT_DISTANCE)
        self.debris_list = []
        
        # Timing
        self.debris_timer = 0
        self.score = 0.0
        
        # Font
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
    
    def handle_events(self):
        """Handle input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r and self.game_over:
                    self.reset_game()
    
    def reset_game(self):
        """Reset game to initial state"""
        self.game_over = False
        self.player = Player(self.center_x, self.center_y, INITIAL_ORBIT_DISTANCE)
        self.debris_list = []
        self.debris_timer = 0
        self.score = 0.0
    
    def update(self, dt):
        """Update game state"""
        if self.game_over:
            return
        
        # Update score (survival time)
        self.score += dt
        
        # Check if spacebar is held
        keys = pygame.key.get_pressed()
        spacebar_held = keys[pygame.K_SPACE]
        
        # Update player
        self.player.update(dt, spacebar_held)
        
        # Check if player touched vortex
        if self.player.is_touching_vortex(VORTEX_RADIUS):
            self.game_over = True
            return
        
        # Spawn debris
        self.debris_timer += dt
        if self.debris_timer >= DEBRIS_SPAWN_INTERVAL:
            self.debris_list.append(Debris(self.center_x, self.center_y))
            self.debris_timer = 0
        
        # Update debris
        player_pos = self.player.get_position()
        debris_to_remove = []
        
        for debris in self.debris_list:
            debris.update(dt)
            
            # Check collision with player
            if debris.collides_with_player(player_pos, self.player.radius):
                self.game_over = True
                return
            
            # Remove debris that reached center
            if debris.is_off_center(VORTEX_RADIUS):
                debris_to_remove.append(debris)
        
        # Remove old debris
        for debris in debris_to_remove:
            self.debris_list.remove(debris)
    
    def draw(self):
        """Draw everything"""
        # Background
        self.screen.fill(BLACK)
        
        # Draw orbit trail (visual guide)
        pygame.draw.circle(self.screen, (40, 40, 60), 
                         (self.center_x, self.center_y), 
                         int(self.player.distance), 1)
        
        # Draw vortex center (danger zone)
        for i in range(5, 0, -1):
            alpha = int(255 * (i / 5))
            radius = int(VORTEX_RADIUS * (i / 5))
            color = (alpha // 2, 0, alpha)
            pygame.draw.circle(self.screen, color, 
                             (self.center_x, self.center_y), radius)
        
        # Draw vortex core
        pygame.draw.circle(self.screen, PURPLE, 
                         (self.center_x, self.center_y), VORTEX_RADIUS)
        pygame.draw.circle(self.screen, WHITE, 
                         (self.center_x, self.center_y), VORTEX_RADIUS // 3)
        
        # Draw debris
        for debris in self.debris_list:
            debris.draw(self.screen)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Draw HUD
        score_text = self.font_small.render(f"Time: {self.score:.2f}s", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        instruction_text = self.font_small.render("HOLD SPACE to push out", True, WHITE)
        self.screen.blit(instruction_text, (10, SCREEN_HEIGHT - 40))
        
        # Game over screen
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font_large.render("GAME OVER", True, RED)
            score_text = self.font_medium.render(f"Survived: {self.score:.2f}s", True, WHITE)
            restart_text = self.font_small.render("Press R to Restart", True, CYAN)
            
            self.screen.blit(game_over_text, 
                           (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 - 100))
            self.screen.blit(score_text, 
                           (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2))
            self.screen.blit(restart_text, 
                           (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 + 80))
        
        pygame.display.flip()
    
    async def run(self):
        """Main game loop with async support for web"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds
            
            self.handle_events()
            self.update(dt)
            self.draw()
            
            await asyncio.sleep(0)  # Yield control for web browser
        
        pygame.quit()


# Main entry point
async def main():
    game = Game()
    await game.run()


if __name__ == "__main__":
    asyncio.run(main())
