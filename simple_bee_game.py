# Пример управления игроком
import pygame
pygame.init()

# цвета в формате RGB
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# создание главного окна
w, h = 1200, 800
screen = pygame.display.set_mode((w, h))
pygame.display.set_caption('Bee Game')
clock = pygame.time.Clock()  # таймер игры

bg = pygame.image.load('images/bg.png')  # фон
bee = pygame.image.load('images/bee.png')  # игрок-пчела
danger = pygame.image.load('images/danger.png')  # препятствие


# класс игрока
class Player(pygame.sprite.Sprite):
    def __init__(self, image, width, height):
        super().__init__()
        self.current_character = image  # исходная картинка персонажа
        self.x_step, self.y_step = 0, -3  # текущий шаг по осям x и y
        self.image = image  # текущий вид персонажа
        self.angle = 0  # направление движения игрока (0 - вверх, 90 - влево, -90 - вправо, 180 - вниз)
        self.alive = True  # жив игрок или нет
        self.rect = self.image.get_rect(topleft=(w // 2 - width // 2, h // 2 - height // 2))  # область игрока

    def update(self):
        # обработка нажатий на стрелки на клавиатуре - движение игрока
        p = pygame.key.get_pressed()
        if p[pygame.K_LEFT]:
            self.x_step, self.y_step = -3, 0
            self.angle = 90  # поворот налево
        elif p[pygame.K_RIGHT]:
            self.x_step, self.y_step = 3, 0
            self.angle = -90  # поворот направо
        elif p[pygame.K_UP]:
            self.x_step, self.y_step = 0, -3
            self.angle = 0  # поворот вверх
        elif p[pygame.K_DOWN]:
            self.x_step, self.y_step = 0, 3
            self.angle = 180  # поворот вниз

        self.rect.x += self.x_step
        self.rect.y += self.y_step
        # поворачиваем картинку в зависимости от текущего направления angle
        self.image = pygame.transform.rotate(self.current_character, self.angle)
        self.rect = self.image.get_rect(center=self.rect.center)
        # проверка на выход за границы экрана
        if not (0 < self.rect.x < w and 0 < self.rect.y < h):
            self.alive = False

    def draw(self):
        screen.blit(self.image, self.rect)


rects = []  # прямоугольные области для препятствий danger
for x, y in [(0, 0), (200, 500), (800, 300)]:
    rects.append(pygame.Rect(x, y, danger.get_width(), danger.get_height()))
big_danger = pygame.transform.scale(danger, (w, h))   # увеличенная картинка для экрана проигрыша

player = Player(bee, 100, 92)  # игрок

game_over = False  # игра пока не закончена
run = True
while run:
    clock.tick(60)  # 60 кадр/сек
    screen.blit(bg, (0, 0))  # фон
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    if not game_over:
        # отрисовка препятствий и обработка столкновения с ними игрока
        for rct in rects:
            screen.blit(danger, rct)
            if rct.colliderect(player.rect):
                player.alive = False
        if not player.alive:  # жив ли игрок
            game_over = True
        player.update()  # обновление положения игрока
        player.draw()  # отрисовка игрока
    else:
        screen.blit(big_danger, (0, 0))  # перекрываем фон большой картинкой препятствия

    pygame.display.flip()  # обновление кадра

pygame.quit()
