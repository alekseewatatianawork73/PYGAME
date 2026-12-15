# Пример использования камеры в игре (размер игрового поля больше размера окна)
#---------------------------------------------------------------------------
# Ранее размеры главного окна мы всегда подстраивали под размеры игрового поля, чтобы в процессе игры 
# видеть всю доступную нам область. Но если игровое поле очень большое, то подстроить под него окно уже не получится 
# без уменьшения размера поля. Это не всегда удобно.

# Когда игровое поле настолько большое, что не помещается в главном окне screen, мы можем отображать его в окне 
# не полностью, а лишь ту часть, где расположен игрок. Эту часть игрового поля называют видимой областью. 
# Вся оставшаяся часть поля при этом остаётся скрытой за границами окна.

# Эта идея реализуется следующим образом: сначала мы рисуем всё игрове поле на отдельной большой поверхности, 
# а в процессе игры при передвижении по полю игрока мы вместе с ним двигаем и наше окно screen. Если перефразировать: 
# мы отображаем в окне только ту область игрового поля, в которой находится наш игрок (видимую область или камеру).
#---------------------------------------------------------------------------

import pygame
import random
pygame.init()

# цвета в формате RGB
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# создание главного окна (w, h - размеры окна)
w, h = 1200, 800
screen = pygame.display.set_mode((w, h))
pygame.display.set_caption('Bee Game')
clock = pygame.time.Clock()  # таймер игры

# загружаем картинки для игры
bg = pygame.image.load('images/bg.png')  # фон
bee = pygame.image.load('images/bee.png')  # игрок-пчела
danger = pygame.image.load('images/danger.png')  # препятствие

# Рисуем игровое поле: это большая карта игры из 16 картинок фона bg (4 по X и 4 по Y)
#---------------------------------------------------------------------------
W, H = w * 4, h * 4  # размеры игрового поля (4800x3200)
big_bg = pygame.Surface((W, H))  # поверхность игровго поля
for col in range(4):
    for row in range(4):
        big_bg.blit(bg, (col * w, row * h))  # отображаем друг за другом квадратики фона на поверхности игрового поля big_bg
pygame.draw.rect(big_bg, BLACK, (0, 0, W, H), 7)  # рамка по краю игрового поля, чтобы по ней можно было определить его границы

# создаём на поле препятствия в случайных координатах
rects = []
start_zone = (w // 2 - 150, h // 2 - 150, 300, 300)  # начальное положение игрока (точнее квадрат 300x300 вокруг игрока при запуске игры)
# добавляем в список препятствия, пока их не станет 25 штук
while len(rects) < 25:
    # случайные координаты (целые числа в диапазоне размеров игрового поля)
    x = random.randint(0, W - danger.get_width())
    y = random.randint(0, H - danger.get_height())
    rect = pygame.Rect(x, y, danger.get_width(), danger.get_height())  # область расположения препятствия
    # добавляем препятствие, только если оно не в области игрока и не пересекается с другими уже созданными
    if not rect.colliderect(start_zone) and rect.collidelist(rects) == -1:
        rects.append(rect)  # добавляем
        big_bg.blit(danger, rect)  # рисуем на игровом поле
#---------------------------------------------------------------------------

big_danger = pygame.transform.scale(danger, (w, h))  # увеличенная картинка для экрана проигрыша

# класс игрока
class Player(pygame.sprite.Sprite):
    def __init__(self, image, width, height):
        super().__init__()
        self.current_character = image  # исходная картинка персонажа
        self.x_step, self.y_step = 0, -5  # текущий шаг по осям x и y
        self.image = pygame.transform.scale(image, (width, height))  # текущий вид персонажа
        self.angle = 0  # направление движения игрока (0 - вверх, 90 - влево, -90 - вправо, 180 - вниз)
        self.alive = True  # жив игрок или нет
        self.rect = self.image.get_rect(center=(w // 2, h // 2))  # прямоугольная область игрока

    def update(self):
        # обработка нажатий на стрелки на клавиатуре - направление движения игрока
        p = pygame.key.get_pressed()
        if p[pygame.K_LEFT]:
            self.x_step, self.y_step = -5, 0
            self.angle = 90  # поворот налево
        elif p[pygame.K_RIGHT]:
            self.x_step, self.y_step = 5, 0
            self.angle = -90  # поворот направо
        elif p[pygame.K_UP]:
            self.x_step, self.y_step = 0, -5
            self.angle = 0  # поворот вверх
        elif p[pygame.K_DOWN]:
            self.x_step, self.y_step = 0, 5
            self.angle = 180  # поворот вниз

        self.rect.x += self.x_step
        self.rect.y += self.y_step
        # поворачиваем картинку в зависимости от текущего направления angle
        self.image = pygame.transform.rotate(self.current_character, self.angle)
        self.rect = self.image.get_rect(center=self.rect.center)
        # проверка на выход за границы игрового поля (не экрана!!!)
        if not (0 < self.rect.x < W and 0 < self.rect.y < H):
            self.alive = False

    def draw(self, screen):
        # вычисляем позицию игрока на экране в зависимости от его расположения на игровом поле и от координат видимой области
        screen_x = self.rect.x - camera_x
        screen_y = self.rect.y - camera_y
        screen.blit(self.image, (screen_x, screen_y))  # рисуем игрока


# создаём мини-карту игрового поля с масштабом x20
rdc = 20
mini_map = pygame.Surface((W // rdc, H // rdc))
mini_bg = pygame.transform.scale(big_bg, (W // rdc, H // rdc))  # уменьшенная в 20 раз копия игрового поля

player = Player(bee, 90, 90)  # игрок
game_over = False  # игра пока не закончена
run = True
while run:
    clock.tick(60)  # 60 кадр/сек

    # цикл событий (проверяем только нажатие на крестик)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    # вычисляем координаты левого верхнего угла видимой областти в зависимости от положения игрока
    # располагаем камеру так, счтобы игрок был всегда посередине экрана, только если не приближается к границам
    camera_x = player.rect.x - w // 2
    camera_y = player.rect.y - h // 2
    # поверка на приближение камеры (и игрока) к границам
    if camera_x < 0: camera_x = 0  # левая граница камеры
    if camera_x > w * 3: camera_x = w * 3      # правая граница камеры
    if camera_y < 0: camera_y = 0  # верхняя граница камеры
    if camera_y > h * 3: camera_y = h * 3  # нижняя граница камеры

    if not game_over:
        # отображаем игровое на экране, но только его видимую область размером с окно (3 параметр - Rect)
        screen.blit(big_bg, (0, 0), (camera_x, camera_y, w, h))
        for rct in rects:  # проверка столкновений
            if rct.colliderect(player.rect):
                player.alive = False
        if not player.alive:  # жив ли игрок
            game_over = True
        player.update()  # обновление положения игрока
        player.draw(screen)  # отрисовка игрока
    
        # мини-карта игрового поля
        mini_map.blit(mini_bg, (0, 0))
        pygame.draw.rect(mini_map, BLACK, (0, 0, W // rdc, H // rdc), 3)  # рамка
        # красная точка для отображения передвижений игрока на мини-карте
        pygame.draw.circle(mini_map, RED, (player.rect.centerx // rdc, player.rect.centery // rdc), 5)
        screen.blit(mini_map, (w - W // rdc, h - H // rdc))  # отображаем карту в правом нижнем углу
    else:
        screen.blit(big_danger, (0, 0))  # перекрываем фон большой картинкой препятствия, если game_over

    pygame.display.flip()  # обновление текущего кадра

pygame.quit()
