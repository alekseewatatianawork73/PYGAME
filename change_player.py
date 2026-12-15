# Пример смены персонажей в игре
import pygame
pygame.init()
from button import Button  # класс кнопки из файла button.py

# цвета в формате RGB
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

# создание главного окна
w, h = 1200, 800
screen = pygame.display.set_mode((w, h))
pygame.display.set_caption('Bee Game')
clock = pygame.time.Clock()  # таймер игры

bg = pygame.image.load('images/bg.png')  # фон
danger = pygame.image.load('images/danger.png')  # препятствие

player_files = ['images/bee.png', 'images/turtle.png', 'images/rocket_player.png']  # картинки персонажей
player_speeds = [3, 2, 5]  # скорости движения персонажей
player_size = (100, 92)  # размер всех персонажей в игре

player_images = []  # картинки персонажей в нормальном размере
mini_images = []    # маленькие картинки-копии для панели выбора персонажа
for i in range(len(player_files)):
    img = pygame.image.load(player_files[i])  # загрузка картинки
    player_images.append(pygame.transform.scale(img, player_size))  # добавление большой картинки в список для персонажей
    mini_images.append(pygame.transform.scale(img, (60, 60)))  # добавление маленькой картинки в список для мини-копий

BUTTON_Y = h - 30  # координата кнопки (по оси Y)
PANEL_Y = BUTTON_Y - 130  # координата панели над кнопкой (по оси Y)

mini_rects = []  # области мини-картинок на панели
for i in range(len(mini_images)):
    mini_rects.append(pygame.Rect(15 + i * 85, PANEL_Y + 10, 60, 60))  # между картинками по 25px (85 - 60), 15 - это отступ от левой границы панели, 10 - от верхней
panel_rect = pygame.Rect(5, PANEL_Y, 3 * 85 + 15, 90)  # прямоугольная область для панели выбора

button = Button((130, BUTTON_Y), 250, 50, 'images/yellow_button.png', 'Сменить игрока')  # кнопка из файла button.py


# класс игрока
class Player(pygame.sprite.Sprite):
    def __init__(self, images, width, height):
        super().__init__()
        self.images = images  # список персонажей
        self.index = 0  # номер выбранного персонажа в списке
        self.image = self.images[0]  # выбранный персонаж
        self.speed = player_speeds[0]  # скорость персонажа
        self.x_step, self.y_step = 0, -1  # направление движения персонажа по X и Y
        self.angle = 0  # направление движения игрока (0 - вверх, 90 - влево, -90 - вправо, 180 - вниз)
        self.alive = True  # жив игрок или нет
        self.rect = self.image.get_rect(topleft=(w // 2 - width // 2, h // 2 - height // 2))  # область игрока

    def change(self, index):
        self.index = index  # меняем персонажа (номер в списке персонажей)

    def update(self):
        # обработка нажатий на стрелки на клавиатуре - движение игрока
        p = pygame.key.get_pressed()
        if p[pygame.K_LEFT]:
            self.x_step, self.y_step = -1, 0
            self.angle = 90  # поворот налево
        elif p[pygame.K_RIGHT]:
            self.x_step, self.y_step = 1, 0
            self.angle = -90  # поворот направо
        elif p[pygame.K_UP]:
            self.x_step, self.y_step = 0, -1
            self.angle = 0  # поворот вверх
        elif p[pygame.K_DOWN]:
            self.x_step, self.y_step = 0, 1
            self.angle = 180  # поворот вниз

        self.image = self.images[self.index]  # текущий персонаж
        self.speed = player_speeds[self.index]  # его скорость
        self.rect.x += self.x_step * self.speed  # движение по оси X со скоростью self.speed
        self.rect.y += self.y_step * self.speed  # движение по оси Y со скоростью self.speed
      
        # поворачиваем картинку в зависимости от текущего направления angle
        self.image = pygame.transform.rotate(self.image, self.angle)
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

player = Player(player_images, 100, 92)  # игрок
game_over = False  # игра пока не закончена
panel_open = False  # панель для выбора игрока сначала закрыта

run = True
while run:
    clock.tick(60)  # 60 кадр/сек
    screen.blit(bg, (0, 0))  # фон
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        # если нажата левая кнопка мыши
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # проверяем, что курсор попал на кнопку
            if button.is_clicked(event.pos):
                panel_open = not panel_open  # меняем состояние панели (открыта/закрыта)
            # если панель уже открыта, проверяем столкновение курсора с картинками
            elif panel_open:
                for i in range(len(mini_rects)):
                    if mini_rects[i].collidepoint(event.pos):
                        player.change(i)  # замена персонажа

    # пока не проиграли, отрисовываем и обновляем игру
    if not game_over:
        # отрисовка препятствий
        for rct in rects:
            screen.blit(danger, rct)
        player.draw()  # отрисовка игрока
        button.draw(screen)  # отрисовка кнопки

        # обновляем состояние игрока только если панель выбора персонажа закрыта, иначе игру нужно приостановить
        if not panel_open:
            if not player.alive:  # жив ли игрок
                game_over = True
            player.update()  # обновление положения игрока
            for rct in rects:  # проверка столкновений с препятствиями
                if rct.colliderect(player.rect):
                    game_over = True

        # иначе (если открыта)
        else:
            pygame.draw.rect(screen, BLACK, panel_rect)  # панель выбора - черный прямоугольник
            pygame.draw.rect(screen, WHITE, panel_rect, 2)  # белый контур 2px вокруг панели
            # отображаем мини-копии картинок персонажей
            for i in range(len(mini_images)):
                screen.blit(mini_images[i], mini_rects[i])
                if i == player.index:
                    pygame.draw.rect(screen, YELLOW, mini_rects[i], 2)  # выбранный персонаж в жёлтой рамке
                else:
                    pygame.draw.rect(screen, WHITE, mini_rects[i], 2)  # остальные в белой рамке

    # иначе (если game_over)
    else:
        screen.blit(big_danger, (0, 0))  # перекрываем фон большой картинкой препятствия

    pygame.display.flip()  # обновление кадра

pygame.quit()
