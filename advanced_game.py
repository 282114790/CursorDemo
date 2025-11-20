import pygame
import random
import sys
import os

# --- 配置与常量 ---
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60

# 颜色定义 (霓虹配色)
COLOR_BG = (10, 10, 20)          # 深蓝黑背景
COLOR_NEON_BLUE = (0, 240, 255)  # 主角颜色
COLOR_NEON_RED = (255, 50, 80)   # 障碍物颜色
COLOR_NEON_GREEN = (50, 255, 100) # 地面/装饰
COLOR_WHITE = (255, 255, 255)
COLOR_TRAIL = (0, 180, 200)      # 拖尾颜色

# 物理参数
GRAVITY = 0.6
JUMP_FORCE = -14
DOUBLE_JUMP_FORCE = -12
GAME_INITIAL_SPEED = 6
MAX_SPEED = 15
SPEED_INCREMENT = 0.001 # 每帧增加的速度

# --- 粒子系统 ---
class Particle:
    def __init__(self, x, y, color, velocity, life_time):
        self.x = x
        self.y = y
        self.color = color
        self.vx = velocity[0]
        self.vy = velocity[1]
        self.life = life_time
        self.original_life = life_time
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.05)

    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / self.original_life) * 255)
            # 创建一个支持透明度的表面
            s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
            surface.blit(s, (self.x - self.size, self.y - self.size))

class ParticleSystem:
    def __init__(self):
        self.particles = []

    def add_particle(self, x, y, color, velocity, life_time=30):
        self.particles.append(Particle(x, y, color, velocity, life_time))

    def create_explosion(self, x, y, color, count=20):
        for _ in range(count):
            vx = random.uniform(-3, 3)
            vy = random.uniform(-3, 3)
            self.add_particle(x, y, color, (vx, vy), random.randint(20, 40))

    def create_trail(self, x, y, color):
        self.add_particle(x, y, color, (-2, 0), 15)

    def update_and_draw(self, surface):
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)
            else:
                p.draw(surface)

# --- 游戏对象 ---

class Player(pygame.sprite.Sprite):
    def __init__(self, particle_system):
        super().__init__()
        self.original_image = pygame.Surface((40, 60))
        self.original_image.fill(COLOR_NEON_BLUE)
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.bottom = SCREEN_HEIGHT - 50
        
        self.velocity_y = 0
        self.jump_count = 0
        self.is_sliding = False
        self.particle_system = particle_system
        
        # 装饰：眼睛
        self.eye_rect = pygame.Rect(0, 0, 10, 5)

    def update(self):
        # 重力
        self.velocity_y += GRAVITY
        self.rect.y += self.velocity_y

        # 地面碰撞
        if self.rect.bottom >= SCREEN_HEIGHT - 50:
            self.rect.bottom = SCREEN_HEIGHT - 50
            self.velocity_y = 0
            self.jump_count = 0
            
            # 跑步粒子
            if not self.is_sliding and random.random() < 0.3:
                self.particle_system.add_particle(self.rect.left, self.rect.bottom, COLOR_WHITE, (-1, -0.5), 10)

        # 产生拖尾特效
        if self.jump_count > 0:
            self.particle_system.create_trail(self.rect.centerx, self.rect.centery, COLOR_TRAIL)

    def jump(self):
        if self.jump_count < 2: # 二段跳
            if self.jump_count == 0:
                self.velocity_y = JUMP_FORCE
            else:
                self.velocity_y = DOUBLE_JUMP_FORCE
                # 二段跳特效
                self.particle_system.create_explosion(self.rect.centerx, self.rect.bottom, COLOR_NEON_BLUE, 10)
            
            self.jump_count += 1
            self.is_sliding = False
            self.recover_shape()

    def slide(self, active):
        if active and not self.is_sliding and self.rect.bottom >= SCREEN_HEIGHT - 50:
            self.is_sliding = True
            self.image = pygame.transform.scale(self.original_image, (40, 30)) # 变矮
            old_bottom = self.rect.bottom
            self.rect = self.image.get_rect()
            self.rect.x = 100
            self.rect.bottom = old_bottom
        elif not active and self.is_sliding:
            self.recover_shape()

    def recover_shape(self):
        self.is_sliding = False
        self.image = self.original_image
        old_bottom = self.rect.bottom
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.bottom = old_bottom
        # 防止卡在地下
        if self.rect.bottom > SCREEN_HEIGHT - 50:
            self.rect.bottom = SCREEN_HEIGHT - 50

    def draw(self, surface):
        # 绘制发光效果（简单的多层绘制）
        shadow = pygame.Surface((self.rect.width + 4, self.rect.height + 4))
        shadow.fill((0, 100, 120))
        shadow.set_alpha(100)
        surface.blit(shadow, (self.rect.x - 2, self.rect.y - 2))
        surface.blit(self.image, self.rect)

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, game_speed):
        super().__init__()
        self.type = random.choice(['ground_box', 'ground_spike', 'sky_drone'])
        
        if self.type == 'ground_box':
            self.image = pygame.Surface((40, 60))
            self.image.fill(COLOR_NEON_RED)
            self.rect = self.image.get_rect()
            self.rect.bottom = SCREEN_HEIGHT - 50
        elif self.type == 'ground_spike':
            self.image = pygame.Surface((40, 30))
            self.image.fill(COLOR_NEON_RED)
            self.rect = self.image.get_rect()
            self.rect.bottom = SCREEN_HEIGHT - 50
        elif self.type == 'sky_drone':
            self.image = pygame.Surface((50, 30))
            self.image.fill(COLOR_NEON_RED)
            self.rect = self.image.get_rect()
            self.rect.y = SCREEN_HEIGHT - 140 # 需要滑铲才能过的高度

        self.rect.x = SCREEN_WIDTH + random.randint(0, 100)

    def update(self, speed):
        self.rect.x -= speed
        if self.rect.right < 0:
            self.kill()

class ParallaxBackground:
    def __init__(self):
        self.stars = []
        for _ in range(50):
            self.stars.append([random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT - 50), random.uniform(0.2, 0.5), random.randint(1, 3)])
        
        self.buildings = []
        for i in range(0, SCREEN_WIDTH + 100, 40):
            h = random.randint(50, 200)
            self.buildings.append([i, SCREEN_HEIGHT - 50 - h, 40, h])

    def update(self, speed):
        # 更新星星（慢速）
        for star in self.stars:
            star[0] -= speed * star[2]
            if star[0] < 0:
                star[0] = SCREEN_WIDTH
                star[1] = random.randint(0, SCREEN_HEIGHT - 100)
        
        # 更新远景建筑（中速）
        # 这里为了简化，我们只模拟一种流动的线条感
        pass

    def draw(self, surface):
        for star in self.stars:
            pygame.draw.circle(surface, (100, 100, 150), (int(star[0]), int(star[1])), star[3])
        
        # 绘制地平线霓虹光
        pygame.draw.line(surface, COLOR_NEON_GREEN, (0, SCREEN_HEIGHT - 50), (SCREEN_WIDTH, SCREEN_HEIGHT - 50), 2)
        
        # 绘制网格地面效果
        for i in range(0, SCREEN_WIDTH, 100):
             # 简单的透视线条
             p1 = (i - (pygame.time.get_ticks() // 5) % 100, SCREEN_HEIGHT - 50)
             p2 = (p1[0] - 300, SCREEN_HEIGHT)
             pygame.draw.line(surface, (0, 50, 20), p1, p2, 1)


# --- 游戏主类 ---

class AdvancedGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Neon Runner: Overdrive")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 24)
        self.title_font = pygame.font.SysFont("arial", 64, bold=True)
        
        # 游戏状态
        self.state = "MENU" # MENU, PLAYING, GAME_OVER
        self.high_score = self.load_high_score()
        
        self.reset_game()

    def load_high_score(self):
        try:
            if os.path.exists("highscore.txt"):
                with open("highscore.txt", "r") as f:
                    return int(f.read())
            return 0
        except:
            return 0

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = int(self.score)
            with open("highscore.txt", "w") as f:
                f.write(str(self.high_score))

    def reset_game(self):
        self.particle_system = ParticleSystem()
        self.player = Player(self.particle_system)
        self.obstacles = pygame.sprite.Group()
        self.game_speed = GAME_INITIAL_SPEED
        self.score = 0
        self.spawn_timer = 0

    def handle_input(self):
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == "MENU":
                    if event.key == pygame.K_SPACE:
                        self.state = "PLAYING"
                        self.reset_game()
                
                elif self.state == "PLAYING":
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        self.player.jump()
                    if event.key == pygame.K_DOWN:
                        self.player.slide(True)
                        
                elif self.state == "GAME_OVER":
                    if event.key == pygame.K_SPACE:
                        self.state = "PLAYING"
                        self.reset_game()

            if event.type == pygame.KEYUP:
                if self.state == "PLAYING":
                    if event.key == pygame.K_DOWN:
                        self.player.slide(False)

    def update(self):
        if self.state == "PLAYING":
            # 增加速度
            self.game_speed = min(self.game_speed + SPEED_INCREMENT, MAX_SPEED)
            self.score += self.game_speed / 10

            self.player.update()
            
            # 障碍物生成逻辑
            self.spawn_timer += 1
            spawn_threshold = max(40, 120 - int(self.score / 100)) # 随着分数增加，生成变快
            if self.spawn_timer > random.randint(spawn_threshold, spawn_threshold + 40):
                self.obstacles.add(Obstacle(self.game_speed))
                self.spawn_timer = 0

            self.obstacles.update(self.game_speed)
            
            # 碰撞检测
            if pygame.sprite.spritecollide(self.player, self.obstacles, False):
                # 也可以使用 mask 碰撞检测来更精确，这里用矩形碰撞足够了
                self.particle_system.create_explosion(self.player.rect.centerx, self.player.rect.centery, COLOR_NEON_BLUE, 50)
                self.save_high_score()
                self.state = "GAME_OVER"

        # 始终更新粒子，即使在 Game Over 时也要播放完爆炸效果
        self.particle_system.update_and_draw(self.screen)

    def draw(self):
        self.screen.fill(COLOR_BG)
        
        # 绘制背景
        if not hasattr(self, 'bg'):
            self.bg = ParallaxBackground()
        self.bg.update(self.game_speed if self.state == "PLAYING" else 1)
        self.bg.draw(self.screen)

        # 绘制游戏元素
        if self.state == "PLAYING" or self.state == "GAME_OVER":
            self.player.draw(self.screen)
            self.obstacles.draw(self.screen)
            self.particle_system.update_and_draw(self.screen)
            
            # UI HUD
            score_surf = self.font.render(f"SCORE: {int(self.score)}", True, COLOR_WHITE)
            self.screen.blit(score_surf, (20, 20))
            speed_surf = self.font.render(f"SPEED: {int(self.game_speed)}", True, COLOR_NEON_GREEN)
            self.screen.blit(speed_surf, (20, 50))

        # 绘制菜单界面
        if self.state == "MENU":
            title = self.title_font.render("NEON RUNNER", True, COLOR_NEON_BLUE)
            sub = self.font.render("Press SPACE to Start", True, COLOR_WHITE)
            
            # 简单的标题动画
            offset_y =  random.randint(-2, 2)
            
            title_rect = title.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 50 + offset_y))
            sub_rect = sub.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 50))
            
            self.screen.blit(title, title_rect)
            self.screen.blit(sub, sub_rect)
            
            # 显示最高分
            high_surf = self.font.render(f"High Score: {self.high_score}", True, COLOR_NEON_RED)
            high_rect = high_surf.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT - 100))
            self.screen.blit(high_surf, high_rect)

        # 绘制结束界面
        if self.state == "GAME_OVER":
            over_text = self.title_font.render("GAME OVER", True, COLOR_NEON_RED)
            score_text = self.font.render(f"Final Score: {int(self.score)}", True, COLOR_WHITE)
            restart_text = self.font.render("Press SPACE to Restart", True, COLOR_WHITE)
            
            over_rect = over_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 60))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 60))
            
            self.screen.blit(over_text, over_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            self.handle_input()
            self.update()
            self.draw()

if __name__ == "__main__":
    game = AdvancedGame()
    game.run()

