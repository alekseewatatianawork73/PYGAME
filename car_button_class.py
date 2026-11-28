# Игра «Гонка на дороге»
# Игрок управляет машиной стрелками вверх и вниз. По дороге едут другие машины. Нужно избегать столкновений.
# После пяти столкновений игра заканчивается.
# ============================================================
import random
import pygame
from button import Button  # загружаем класс кнопки из файла button.py
pygame.init()


# Начало новой игры
def start_game():
    # берём из основной программы все нужные переменные
    global game_state
    global collisions
    global distance
    global player

    cars.empty()  # убираем все машины-препятствия
    all_cars.empty()  # убираем все машины из группы all_cars
    player = PlayerCar(player_image_1)  # создаём нового игрока
    collisions = 0  # обнуляем количество столкновений
    distance = 0  # обнуляем преодоленное расстояние
    # создаём первую машину-препятствие: выбираем случайную высоту для появления машины и случайную картинку машины из списка car_images
    Car(random.randint(50, HEIGHT - 50), random.choice(car_images), cars)
    # включаем таймеры
    pygame.time.set_timer(SPAWN_CAR, 800)
    pygame.time.set_timer(INCREASE_DISTANCE, 500)

    game_state = GAME  # переходим к процессу игры


# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)

# создаём игровое окно
WIDTH, HEIGHT = 800, 586
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Гонка на дороге")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28, bold=True, italic=True)

# загружаем картинки
road = pygame.image.load("images/road.png")  # фон
car_images = [pygame.image.load("images/car1.png"), pygame.image.load("images/car2.png"), pygame.image.load("images/car3.png")]  # картинки машин-препятствий
player_image_1 = pygame.image.load("images/my_car.png")  # первая машина игрока
player_image_2 = pygame.image.load("images/my_car_2.png")  # вторая машина игрока
player_image_2.set_colorkey(WHITE)

cars = pygame.sprite.Group()  # группа для машин-препятствий
all_cars = pygame.sprite.Group()  # группа для всех машин: препятствий и игрока


# Класс машины-препятствия
class Car(pygame.sprite.Sprite):
    def __init__(self, y, image, group):
        super().__init__()
        self.image = image  # картинка машины
        self.rect = self.image.get_rect(center=(WIDTH + 50, y))  # машины появляются за правым краем экрана
        self.add(group)  # добавляем машину в группу, указанную при создании объекта
        self.add(all_cars)  # добавляем машину в группу всех машин
        self.speed = random.randint(6, 9)  # у каждой машины случайная скорость от 6 до 9 пикселей за кадр

    # машина едет справа налево (по оси x)
    def update(self):
        self.rect.x -= self.speed
        # если машина полностью уехала за левый край экрана, удаляем её из всех групп
        if self.rect.right < 0:
            self.kill()


# Класс машины-игрока
class PlayerCar(pygame.sprite.Sprite):
    def __init__(self, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT // 2))  # расположена примерно по центру
        self.add(all_cars)  # добавляем игрока в группу всех машин

    # управляем машиной верхней и нижней стрелками со скоростью 5px
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.rect.y -= 5
        if keys[pygame.K_DOWN]:
            self.rect.y += 5
        # не даём машине уехать за края экрана
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT


# Кнопка «Начать игру» в начальном меню
start_button = Button(pos_center=(WIDTH // 2, HEIGHT // 2), width=300, height=100, image="images/button.png", text="НАЧАТЬ ИГРУ", sound="click.mp3")
# Кнопка «Продолжить игру» в паузе.
continue_button = Button(pos_center=(WIDTH // 2, HEIGHT // 2 - 100), width=300, height=100, image="images/button.png", text="ПРОДОЛЖИТЬ", sound="click.mp3")
# Кнопка «Сменить машину» в паузе.
change_car_button = Button(pos_center=(WIDTH // 2, HEIGHT // 2), width=300, height=100, image="images/button.png", text="СМЕНИТЬ МАШИНУ", sound="click.mp3")
# Кнопка «Начать заново» в паузе.
restart_button = Button(pos_center=(WIDTH // 2, HEIGHT // 2 + 100), width=300, height=100, image="images/button.png", text="НАЧАТЬ ЗАНОВО", sound="click.mp3")
# Кнопка «Начать заново» на экране проигрыша.
game_over_button = Button(pos_center=(WIDTH // 2, HEIGHT // 2 + 150), width=300, height=100, image="images/button.png", text="НАЧАТЬ ЗАНОВО", sound="click.mp3")

player = PlayerCar(player_image_1)  # создаём машину игрока (пока используем 1 картинку)

SPAWN_CAR = pygame.event.custom_type()  # собственное событие: появление новой машины
INCREASE_DISTANCE = pygame.event.custom_type()  # собственное событие: увеличение пройденной дистанции

pygame.time.set_timer(SPAWN_CAR, 800)  # новая машина появляется каждые 800 миллисекунд.
pygame.time.set_timer(INCREASE_DISTANCE, 500)  # дистанция увеличивается каждые 500 миллисекунд.

result_text = font.render("", True, BLACK)  # сообщение с результатом игры (счёт)
MAX_COLLISIONS = 5  # сколько столкновений можно пережить
collisions = 0  # текущее количество столкновений
distance = 0  # преодоленное расстояние (счёт игры)
road_x = 0  # координата для имитации движения (дорога двигается влево)

# Состояния игры
MENU = "menu"  # начало игры (меню)
GAME = "game"  # процесс игры
PAUSE = "pause"  # поставили на паузу (пробел)
GAME_OVER = "game_over"  # конец игры
game_state = MENU  # текущее состояние (в начале открывается меню)

# игровой цикл
run = True
while run:
    clock.tick(60)  # устанавливаем максимальную частоту кадров (до 60 кадр/сек)

    # Анимация дороги: дорога движется влево, скорость 3px
    road_x -= 3
    if road_x <= -WIDTH:
        road_x = 0

    #  цикл обработки событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        # если нажата кнопка клавиатуры
        if event.type == pygame.KEYDOWN:
            # пробел ставит игру на паузу
            if event.key == pygame.K_SPACE and game_state == GAME:
                # отключаем таймеры, чтобы машины не появлялись во время паузы
                pygame.time.set_timer(SPAWN_CAR, 0)
                pygame.time.set_timer(INCREASE_DISTANCE, 0)
                game_state = PAUSE  # переходим на экран паузы

        # если нажата левая кнопка мыши, проверяем пересечение с кнопками
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # В меню
            if game_state == MENU:
                if start_button.is_clicked(event.pos):
                    start_button.play_sound()
                    start_game()

            # В паузе
            elif game_state == PAUSE:
                if continue_button.is_clicked(event.pos):  # если нажали "Продолжить игру"
                    continue_button.play_sound()
                    # включаем таймеры снова
                    pygame.time.set_timer(SPAWN_CAR, 800)
                    pygame.time.set_timer(INCREASE_DISTANCE, 500)
                    game_state = GAME  # возвращаемся к игре

                elif change_car_button.is_clicked(event.pos):  # если нажали "Изменить машину"
                    change_car_button.play_sound()
                    player.kill()  # удаляем старую машину игрока
                    player_image_1, player_image_2 = player_image_2, player_image_1  # меняем картинки машин местами
                    player = PlayerCar(player_image_1)  # создаём новую машину игрока

                elif restart_button.is_clicked(event.pos):  # если нажали "Начать заново"
                    restart_button.play_sound()
                    start_game()

            # Если конец игры
            elif game_state == GAME_OVER:
                if game_over_button.is_clicked(event.pos):
                    game_over_button.play_sound()
                    start_game()

        # появление новой машины-препятствия (событие SPAWN_CAR)
        if event.type == SPAWN_CAR and game_state == GAME:
            Car(random.randint(50, HEIGHT - 50), random.choice(car_images), cars)
        # увеличение дистанции (событие INCREASE_DISTANCE)
        if event.type == INCREASE_DISTANCE and game_state == GAME:
            distance += 10

    # обновляем экран только в процессе игры
    if game_state == GAME:
        all_cars.update()
        # Проверяем столкновение игрока с машинами (удаляем препятствия при столкновении => True)
        if pygame.sprite.spritecollide(player, cars, True):
            collisions += 1
            # если столкновений больше 5, игра заканчивается
            if collisions >= MAX_COLLISIONS:
                # отключаем таймеры
                pygame.time.set_timer(SPAWN_CAR, 0)
                pygame.time.set_timer(INCREASE_DISTANCE, 0)
                result_text = font.render(f"ТВОЙ РЕЗУЛЬТАТ: {distance} М", True, BLACK)  # обновляем результат игрока
                game_state = GAME_OVER  # переходим на экран проигрыша

    # рисуем нужный экран в зависимости от состояния игры
    if game_state == MENU:
        screen.fill((20, 20, 40))
        title = font.render("ГОНКА НА ДОРОГЕ", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, 120))
        screen.blit(title, title_rect)
        start_button.draw(screen)
    elif game_state == GAME:
        # рисуем дорогу два раза для имитации движения игрока
        screen.blit(road, (road_x, 0))
        screen.blit(road, (WIDTH + road_x, 0))
        all_cars.draw(screen)  # рисуем все машины
        # надписи о столкновениях и пройденном расстоянии
        collisions_text = font.render(f"Столкновения: {collisions}/{MAX_COLLISIONS}", True, BLACK)
        distance_text = font.render(f"Дистанция: {distance} м", True, BLACK)
        screen.blit(collisions_text, (WIDTH - 280, 10))
        screen.blit(distance_text, (10, 10))
    elif game_state == PAUSE:
        # затемняем экран (черный полупрозрачный экран)
        dark_area = pygame.Surface((WIDTH, HEIGHT))
        dark_area.fill(BLACK)
        dark_area.set_alpha(120)
        screen.blit(dark_area, (0, 0))
        # надпись «ПАУЗА»
        pause_text = font.render("PAUSE", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WIDTH // 2, 120))
        screen.blit(pause_text, pause_rect)
        # три кнопки на экране паузы
        continue_button.draw(screen)
        change_car_button.draw(screen)
        restart_button.draw(screen)
    elif game_state == GAME_OVER:
        screen.fill((230, 230, 230))  # заливка фона
        # надпись «GAME OVER»
        game_over_text = font.render("GAME OVER", True, BLACK)
        game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, 150))
        screen.blit(game_over_text, game_over_rect)
        # надпись о результате игры
        result_rect = result_text.get_rect(center=(WIDTH // 2, 250))
        screen.blit(result_text, result_rect)
        game_over_button.draw(screen)  # кнопка "Начать заново"

    pygame.display.flip()  # обновляем кадр

pygame.quit()
