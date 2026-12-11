# Пример управления игроком
import pygame
pygame.init()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

w, h = 1200, 800
screen = pygame.display.set_mode((w, h))
pygame.display.set_caption('Bee Game')
clock = pygame.time.Clock()

bg = pygame.image.load('images/bg.png')
bee = pygame.image.load('images/bee.png')


class Bee(pygame.sprite.Sprite):
    def __init__(self, image, width, height):
        super().__init__()
        self.current_character = image
        self.x_step, self.y_step = 0, -3
        self.image = image
        self.angle = 0
        self.alive = True
        self.rect = self.image.get_rect(topleft=(w // 2 - width // 2, h // 2 - height // 2))

    def update(self):
        p = pygame.key.get_pressed()
        if p[pygame.K_LEFT]:
            self.x_step, self.y_step = -3, 0
            self.angle = 90
        elif p[pygame.K_RIGHT]:
            self.x_step, self.y_step = 3, 0
            self.angle = -90
        elif p[pygame.K_UP]:
            self.x_step, self.y_step = 0, -3
            self.angle = 0
        elif p[pygame.K_DOWN]:
            self.x_step, self.y_step = 0, 3
            self.angle = 180

        self.rect.x += self.x_step
        self.rect.y += self.y_step
        self.image = pygame.transform.rotate(self.current_character, self.angle)

        if not (0 < self.rect.x < w and 0 < self.rect.y < h):
            self.alive = False

    def draw(self):
        screen.blit(self.image, self.rect)




danger = pygame.image.load('images/danger.png')
rects = []
for x, y in [(0, 0), (200, 500), (800, 300)]:
    rects.append(pygame.Rect(x, y, danger.get_width(), danger.get_height()))
big_danger = pygame.transform.scale(danger, (w, h))   # увеличенная картинка для экрана проигрыша

player = Bee(bee, 100, 92)
run = True
game_over = False

while run:
    clock.tick(60)

    # фон
    screen.blit(bg, (0, 0))
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    if not game_over:
        for rct in rects:
            screen.blit(danger, rct)
        player.update()
        if not player.alive:
            game_over = True
        for rct in rects:
            if rct.colliderect(player.rect):
                game_over = True
        player.draw()
    else:
        screen.blit(big_danger, (0, 0))

    pygame.display.flip()

pygame.quit()
