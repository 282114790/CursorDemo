import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
FPS = 60
GRAVITY = 0.8
JUMP_STRENGTH = -15
GAME_SPEED = 5

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (200, 200, 200)

# 设置屏幕
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("经典2D横版跑酷游戏")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = SCREEN_HEIGHT - 100
        self.velocity_y = 0
        self.is_jumping = False

    def update(self):
        # 应用重力
        self.velocity_y += GRAVITY
        self.rect.y += self.velocity_y

        # 地面碰撞检测
        if self.rect.bottom >= SCREEN_HEIGHT - 40:
            self.rect.bottom = SCREEN_HEIGHT - 40
            self.velocity_y = 0
            self.is_jumping = False

    def jump(self):
        if not self.is_jumping:
            self.velocity_y = JUMP_STRENGTH
            self.is_jumping = True

class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        width = random.randint(30, 50)
        height = random.randint(40, 70)
        self.image = pygame.Surface((width, height))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(0, 200)
        self.rect.y = SCREEN_HEIGHT - 40 - height

    def update(self):
        self.rect.x -= GAME_SPEED
        if self.rect.right < 0:
            self.kill()

class Game:
    def __init__(self):
        self.player = Player()
        self.all_sprites = pygame.sprite.Group()
        self.all_sprites.add(self.player)
        self.obstacles = pygame.sprite.Group()
        self.score = 0
        self.game_over = False
        self.spawn_timer = 0

    def run(self):
        running = True
        while running:
            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if self.game_over:
                            self.__init__()  # 重置游戏
                        else:
                            self.player.jump()

            if not self.game_over:
                # 更新游戏状态
                self.all_sprites.update()
                self.obstacles.update()

                # 生成障碍物
                self.spawn_timer += 1
                if self.spawn_timer > random.randint(60, 120): # 随机生成间隔
                    obstacle = Obstacle()
                    self.obstacles.add(obstacle)
                    self.all_sprites.add(obstacle)
                    self.spawn_timer = 0

                # 碰撞检测
                if pygame.sprite.spritecollide(self.player, self.obstacles, False):
                    self.game_over = True
                
                self.score += 1

            # 绘制
            screen.fill(WHITE)
            
            # 绘制地面
            pygame.draw.rect(screen, GRAY, (0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40))

            self.all_sprites.draw(screen)

            # 显示分数
            score_text = font.render(f"Score: {self.score // 10}", True, BLACK)
            screen.blit(score_text, (10, 10))

            if self.game_over:
                game_over_text = font.render("GAME OVER - Press SPACE to Restart", True, BLACK)
                text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
                screen.blit(game_over_text, text_rect)

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()

