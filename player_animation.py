import pygame
import random
pygame.init()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# создаём игровое окно
w, h = 1200, 700
screen = pygame.display.set_mode((w, h))
pygame.display.set_caption('Player animation')

clock = pygame.time.Clock()  # таймер игры
font = pygame.font.SysFont('Courier', 35, bold=True)  # шрифт для надписей в игре

GROUND_H = 50  # высота поверхности земли
GROUND_Y = h - GROUND_H  # верхняя граница земли

# загружаем картинки для игры
bg = pygame.image.load('images/bg_sky.png')  # фон-небо

ground = pygame.image.load('images/ground_platform.png')  # земля
ground = pygame.transform.scale(ground, (w, GROUND_H))  # расширяем поверхность до ширины экрана w и высоты GROUND_H
puddle = pygame.image.load('images/water.png')  # лужа-препятствие
puddle = pygame.transform.scale(puddle, (150, GROUND_H))  # расширяем поверхность до 150px, высота совпадает с высотой земли

cats = pygame.image.load('images/cat_line8.png')  # картинка-лента с бегом кота
cats_in_jump = pygame.image.load('images/cat_jump9.png')  # картинка-лента с прыжком кота

# делаем белый фон на картинках прозрачным
cats.set_colorkey(WHITE)
cats_in_jump.set_colorkey(WHITE)


# класс игрока
class Player(pygame.sprite.Sprite):
    def __init__(self, images, count, jump_images, count_j, width, height):
        super().__init__()
        self.images, self.jump_images = images, jump_images  # картинки для бега и для прыжка
        self.count, self.count_j = count, count_j  # количество движений для бега и прыжка
        self.index = 0  # текущее движение на картинке-ленте
        self.frame = 0  # сколько кадров прошло с последней смены действия
        self.w, self.h = width, height  # размеры игрока
        '''
        расстояние между картинками для бега 300px, высота ленты - 198px
        расстояние между картинками для прыжка 215px, высота ленты - 196px
        '''
        self.image = images.subsurface(pygame.Rect(0, 0, 300, 198))  # вырезаем из ленты первую картинку-движение в координатах (0,0) размером 300x198
        self.image = pygame.transform.scale(self.image, (width, height))  # приводим к размеру игрока
        self.rect = self.image.get_rect(center=(w // 2, GROUND_Y - self.h // 2))  # получаем прямоугольную область игрока
        self.jump = False  # проверка, находимся ли мы в прыжке

    # метод для выполнения прыжка
    def do_jump(self):
        if not self.jump:
            self.jump = True  # переходим в состояние прыжка
            self.index = 0  # берём первую картинку в ленте прыжка
            self.frame = 0  # с начала прыжка сменилось 0 кадров в игре

    # метод для обновления положения игрока
    def update(self):
        self.frame += 1  # применили update => один кадр в игре сменился (один шаг игрового цикла выполнился)
        
        # если мы в прыжке
        if self.jump:
            # меняем движение каждые 7 кадров в игре (иначе мы будем менять картинки по fps - это 60 раз в секунду)
            if self.frame == 7:
                self.index += 1  # переходим к следующей картинке
                self.frame = 0  # обнуляем кол-во прошедших со смены картинки кадров
                
            # если дошли до последней картинки - прыжок завершился
            if self.index > self.count_j - 1:
                self.index = 0  # возвращаемся к первому движению на картинке
                self.jump = False  # выходим из состояния прыжка
                
            # если не дошли - прыжок продолжается => обновляем картинку игрока
            else:
                self.image = self.jump_images.subsurface(pygame.Rect(self.index * 215, 0, 210, 196))  # вырезаем из ленты картинку-движение под номером self.index размером 210x196 (расстояние между картинками примерно 215px)
                self.image = pygame.transform.scale(self.image, (self.w, self.h))  # приводим к размеру игрока
                self.rect = self.image.get_rect(center=(w // 2, GROUND_Y - self.h // 2 - 50))  # обновляем прямоугольную область игрока
        
        # если мы не в прыжке
        else:
            # меняем движение каждые 3 кадра в игре (то есть бег выглядит быстрее, чем прыжок)
            if self.frame == 3:
                # переходим к следующему движению, если не дошли до последнего; иначе возвращаемся к первому
                if self.index < self.count - 1:
                    self.index += 1
                else:
                    self.index = 0
                self.frame = 0    # обнуляем кол-во прошедших со смены картинки кадров
            self.image = self.images.subsurface(pygame.Rect(self.index * 300, 0, 300, 198))  # вырезаем из ленты картинку-движение под номером self.index размером 300x198px
            self.image = pygame.transform.scale(self.image, (self.w, self.h))  # приводим к размеру игрока
            self.rect = self.image.get_rect(center=(w // 2, GROUND_Y - self.h // 2))  # обновляем прямоугольную область игрока

    # метод для отрисовки игрока на экране
    def draw(self, screen):
        screen.blit(self.image, self.rect)


player = Player(cats, 8, cats_in_jump, 9, 130, 90)  # создаём игрока

# создаём событие появления луж на земле, которое будет происходить раз 1,5 секунды
WATER = pygame.event.custom_type()
pygame.time.set_timer(WATER, 1500)

bg_x = 0  # переменная для имитации движения фона
game_speed = 7  # скорость игры (скорость движения фона в пикселях)
game_over = False  # игра пока не завершилась
run = True  # переменная для игрового цикла
puddles = []  # список областей луж, которые видны на экране

while run:
    clock.tick(60)  # FPS - 60 кадр/сек

    # цикл обработки событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        # если произошло событие WATER, нужно создать новую лужу-препятствие
        if event.type == WATER:
            puddles.append(pygame.Rect(w, GROUND_Y, puddle.get_width(), puddle.get_height()))  # создаём лужу за правой границей экрана (в координате w)
            pygame.time.set_timer(WATER, random.randint(1500, 3500))  # следующая лужа появится через случайное количество секунд (от 1,5 до 3,5 сек)
        
        # при нажатии на пробел выполняется прыжок (только если игра ещё не завершилась)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not game_over:
            player.do_jump()

    # если игра ещё не завершилась
    if not game_over:
        player.update()  # обновляем положение игрока на экране
        
        # имитация движения (двигаем фон)
        bg_x -= game_speed
        if bg_x <= -w:
            bg_x = 0
        
        # перебираем области луж
        for p in puddles:
            p.x -= game_speed  # лужи перемещаются влево со скоростью фона вместе с землёй и небом (имитация движения игрока)
            # если лужа скрылась за левой границей экрана - её можно удалить из списка
            if p.right < 0:
                puddles.remove(p)
                
            # проверяем попадание на лужу, если мы не находимся в прыжке
            if not player.jump:
                if player.rect.colliderect(p):
                    game_over = True

        # рисуем два фона и две земли друг за другом для имитации движения
        screen.blit(bg, (bg_x, 0))
        screen.blit(bg, (bg_x + w, 0))
        screen.blit(ground, (bg_x, GROUND_Y))
        screen.blit(ground, (bg_x + w, GROUND_Y))
        
        # рисуем лужи puddle в областях из списка для луж puddles
        for p in puddles:
            screen.blit(puddle, p)
        player.draw(screen)  # рисуем игрока
    
    # если проиграли, рисуем только неподвижный фон (небо, землю) и надпись Game Over!
    else:
        screen.blit(bg, (0, 0))
        screen.blit(ground, (0, GROUND_Y))
        txt_finish = font.render('Game Over!', True, BLACK)
        screen.blit(txt_finish, (w // 2 - txt_finish.get_width() // 2, h // 2))

    pygame.display.flip()  # обновляем кадр

pygame.quit()
