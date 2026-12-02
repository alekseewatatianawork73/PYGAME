# Физика в играх: движение, прыжки и столкновения на примере простой игры с платформами
import pygame as pg
pg.init()

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 220, 0)
BROWN = (139, 69, 19)

# Создаём игровое окно
WIDTH, HEIGHT = 1500, 600
screen = pg.display.set_mode((WIDTH, HEIGHT))
pg.display.set_caption("Physics in games")

# Создаём таймер игры и загружаем шрифт из файла
clock = pg.time.Clock()
font = pg.font.Font('fonts/dewberry-bold.ttf', 25)

# Загружаем картинки для фона, игрока, платформ
bg_image = pg.image.load('images/long_sky.jpg')
bg_image = pg.transform.scale(bg_image, (WIDTH, HEIGHT))

player_image = pg.image.load('images/black_cat.png')
player_image.set_colorkey(WHITE)

stone_platform = pg.image.load('images/full_platform.png')
ground_platform = pg.image.load('images/ground_platform.png')

# Группы спрайтов
all_sprites = pg.sprite.Group()  # для всех спрайтов
platforms = pg.sprite.Group()  # только для платформ

# Физические константы
GRAVITY = 1           # гравитация: каждый кадр скорость падения увеличивается vy += 1 (т.е. ускорение свободного падения берём g = 1)
JUMP = -20            # сила прыжка (мгновенная скорость вверх 20px - Y уменьшается при движении вверх, поэтому значение отрицательное)
ACCELERATION = 1.5    # горизонтальное ускорение (увеличение скорости при непрерывном горизонтальном движении - разгон)
FRICTION = 0.8        # трение: vx *= 0.8 каждый кадр (постепенное замедление при торможении)
MAX_SPEED = 8         # максимально возможная скорость движения
MAX_FALL = 20         # максимально возможная скорость падения
GROUND_Y = HEIGHT - 60  # координата поверхности земли по оси Y


# Класс игрока-кота
class Cat(pg.sprite.Sprite):
    def __init__(self, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 60))  # начальное положение - в середине экрана на земле
        self.add(all_sprites)
        self.vx = 0  # скорость за кадр по оси X
        self.vy = 0  # скорость за кадр по оси Y
        self.on_ground = True  # изначально игрок стоит на земле
        self.jumps = 0  # количество прыжков, сделанных во время игры

    # управление движением игрока
    def update(self):
        keys = pg.key.get_pressed()  # список событий клавиатуры (нажатий)

        # 1. Горизонтальное движение - увеличиваем скорость по модулю на 1.5px при постоянном движении
        if keys[pg.K_LEFT]:
            self.vx -= ACCELERATION  # при движении влево X уменьшается => скорость отрицательная
        if keys[pg.K_RIGHT]:
            self.vx += ACCELERATION  # при движении вправо X уменьшается => скорость положительная
        self.vx *= FRICTION  # добавляем трение - оставляем только 80% от скорости (умножаем на 0.8)

        # проверяем, что скорость движения не превышает максимально возможную по модулю
        if self.vx > MAX_SPEED:
            self.vx = MAX_SPEED
        elif self.vx < -MAX_SPEED:
            self.vx = -MAX_SPEED

        # 2. Прыжок - возможен, только если игрок ещё не в воздухе (on_ground = True)
        if keys[pg.K_SPACE] and self.on_ground:
            self.vy = JUMP  # резкое движение вверх на 20px за кадр (сила прыжка)
            self.on_ground = False  # игрок больше не на земле
            self.jumps += 1  # количество прыжков стало больше

        # 3. Гравитация - притяжение игрока к земле (Y при движении вниз увеличивается => скорость положительная)
        self.vy += GRAVITY  # скорость падения постоянно увеличивается на 1px (ускорение свободного падения)
        if self.vy > MAX_FALL:  # проверяем, что скорость не превышает максимально возможную
            self.vy = MAX_FALL

        # 4. Движение по X + столкновения
        self.rect.x = round(self.rect.x + self.vx)  # изменяем координату X на скорость в текущем кадре и округляем до ближайшего целого

        # проверка выхода за границы экрана (при столкновении с границей скорость обнуляется, игрок не может двигаться
        if self.rect.left < 0:
            self.rect.left = 0
            self.vx = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
            self.vx = 0

        # проверка столкновения с платформами
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # если скорость положительная - движение вправо => останавливаемся у левой границы платформы
                if self.vx > 0:
                    self.rect.right = platform.rect.left
                # если скорость отрицательная - движение влево => останавливаемся у правой границы платформы
                elif self.vx < 0:
                    self.rect.left = platform.rect.right
                self.vx = 0  # при столкновении игрок резко останавливается (обнуляем скорость)

        # 5. Движение по Y + столкновения
        self.on_ground = False  # движение по вертикали возможно, только если мы не стоим на земле
        self.rect.y = round(self.rect.y + self.vy)  # изменяем координату Y на скорость в текущем кадре и округляем до ближайшего целого

        # проверка столкновения с платформами
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # если скорость положительная - движение вниз => останавливаемся на верхней границе платформы (top)
                if self.vy > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True  # если столкнулись сверху, значит, стоим на платформе - движение по вертикали отсутствует
                # если скорость отрицательная - движение вверх => врезаемся в нижнюю границу платформы (bottom)
                elif self.vy < 0:
                    self.rect.top = platform.rect.bottom
                self.vy = 0  # при столкновении игрок резко останавливается (обнуляем скорость)

        # 6. Игрок не падает ниже земли, а останавливается на её поверхности (скорость по вертикали обнуляется)
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vy = 0
            self.on_ground = True

    # начальное состояние игрока
    def reset(self):
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.jumps = 0


# Класс платформ
class Platform(pg.sprite.Sprite):
    def __init__(self, x, y, width, height, image):
        super().__init__()
        self.image = pg.transform.scale(image, (width, height))  # размеры платформы
        self.rect = self.image.get_rect(topleft=(x, y))  # координаты платформы
        self.add(platforms, all_sprites)  # добавляем платформы в группы


# Создание всех объектов в игре
cat = Cat(player_image)  # основной игрок
Platform(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y, ground_platform)  # земля

# разные мини-платформы в воздухе
Platform(200, 450, 200, 20, stone_platform)
Platform(500, 350, 200, 20, ground_platform)
Platform(800, 250, 200, 20, stone_platform)
Platform(1100, 400, 200, 20, stone_platform)
Platform(350, 180, 150, 20, ground_platform)

# Игровой цикл
run = True
while run:
    clock.tick(60)  # ограничиваем FPS до 60 кадр/сек

    for event in pg.event.get():
        if event.type == pg.QUIT:
            run = False
        if event.type == pg.KEYDOWN:
            # при нажатии на "R" возращаем игру к исходному состоянию (см. метод reset() в классе игрока)
            if event.key == pg.K_r:
                cat.reset()

    all_sprites.update()  # обновляем положение всех спрайтов

    # Рисуем фон игрового окна и все спрайты
    screen.blit(bg_image, (0, 0))
    all_sprites.draw(screen)

    # Текстовая информация на экране
    info = font.render("Стрелки — движение,  пробел — прыжок", True, BLACK)
    screen.blit(info, (20, 20))

    jumps_text = font.render(f"Прыжков: {cat.jumps}", True, BLACK)
    screen.blit(jumps_text, (20, 60))

    vy_text = font.render(f"Скорость по Y: {cat.vy:.1f}", True, BLACK)
    screen.blit(vy_text, (20, 100))

    player_pos = "На земле" if cat.on_ground else "В воздухе"
    state_text = font.render(player_pos, True, BLACK)
    screen.blit(state_text, (20, 140))

    pg.display.flip()  # обновление кадра

pg.quit()
