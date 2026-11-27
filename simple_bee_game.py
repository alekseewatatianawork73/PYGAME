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

bg = pygame.image.load('images/bg.png')  # установка фона
bee = pygame.image.load('images/bee.png')  # размер: 100x92
bee_width, bee_height = bee.get_size()


class Bee:
    def __init__(self, image, width, height):
        self.x = w // 2 - width // 2
        self.y = h // 2 - height // 2
        self.x_step, self.y_step = 0, -5
        self.player = image
        self.image = self.player
        self.alive = True
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self):
        p = pygame.key.get_pressed()
        if p[pygame.K_LEFT]:
            self.x_step, self.y_step = -3, 0
            self.image = pygame.transform.rotate(self.player, 90)
        elif p[pygame.K_RIGHT]:
            self.x_step, self.y_step = 3, 0
            self.image = pygame.transform.rotate(self.player, -90)
        elif p[pygame.K_UP]:
            self.x_step, self.y_step = 0, -3
            self.image = self.player
        elif p[pygame.K_DOWN]:
            self.x_step, self.y_step = 0, 3
            self.image = pygame.transform.rotate(self.player, 180)

        self.x += self.x_step
        self.y += self.y_step
        if not (0 < self.x < w and 0 < self.y < h):
            self.alive = False

    def draw(self):
        screen.blit(self.image, (self.x, self.y))


clock = pygame.time.Clock()

danger = pygame.image.load('images/danger.png')
rects = [(0, 0), (200, 500), (800, 300)]
big_danger = None   # увеличенная картинка для экрана проигрыша

player = Bee(bee, bee_width, bee_height)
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
        player.update()
        if not player.alive:
            game_over = True
        for rct in rects:
            rct = danger.get_rect(topleft=rct)
            screen.blit(danger, rct)
            if rct.colliderect(player.rect):
                game_over = True
                big_danger = pygame.transform.scale(danger, (w, h))  # один раз

    if not game_over:
        player.draw()
    else:
        screen.blit(big_danger, (0, 0))

    pygame.display.flip()

pygame.quit()
