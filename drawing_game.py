import pygame
pygame.init()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)

# главное окно screen
w, h = 1000, 700
screen = pygame.display.set_mode((w, h))
clock = pygame.time.Clock()  # таймер игры
font = pygame.font.SysFont('Courier', 25, italic=True)  # шрифт игры

bg = pygame.image.load('images/board.png')
bg = pygame.transform.scale(bg, (w, h))


# ==================================================================================
# Создаём собственный курсор в игре
# ==================================================================================

# загрузка нового изображения для курсора
cur = pygame.image.load('images/pencil.png')
# создаём объект-курсор с новым видом cur
cursor = pygame.cursors.Cursor((30, 20), cur)
# меняем классический курсор-стрелку на наш новый курсор cursor
pygame.mouse.set_cursor(cursor)


# ==================================================================================
# Загрузка музыкальных эффектов в игру
# ==================================================================================

short_click = pygame.mixer.Sound('pic.mp3')  # короткий звук для переключения цветов
pygame.mixer.music.load('draw_music.mp3')  # фоновая музыка
pygame.mixer.music.play(-1)  # проигрываем фоновую композицию постоянно


# ==================================================================================
# Игровой цикл (обработка событий)
# ==================================================================================

# отображаем фон
screen.blit(bg, (0, 0))

ind = 0  # позиция выбранного цвета в палитре
run = True
while run:
    clock.tick(60)  # частота смены кадров (60 кадр/сек)

    coords = [(40, 70), (120, 70), (200, 70), (280, 70), (360, 70)]  # позиции цветов палитры
    colors = [RED, GREEN, YELLOW, PURPLE, BLUE]  # цвета палитры
    # рисуем палитру
    for i in range(len(coords)):
        pygame.draw.circle(screen, colors[i], coords[i], 30)

    # обводим белым контуром круг выбранного цвета (с позицией ind)
    pygame.draw.circle(screen, WHITE, coords[ind], 30, 5)

    # имитация кнопки для очистки экрана
    button = font.render('Очистить', True, WHITE)
    button_rect = button.get_rect(bottomright=(w - 10, h - 10))
    screen.blit(button, button_rect)

    p_mouse = pygame.mouse.get_pressed()  # список событий с кнопками мыши
    pos = pygame.mouse.get_pos()  # позиция мыши
    # рисуем при удержании левой кнопки мыши
    if p_mouse[0]:
        # если находимся примерно в границах доски, рисуем
        if 100 <= pos[1] <= h - 200 and 50 <= pos[0] <= w - 50:
            pygame.draw.circle(screen, colors[ind], pos, 5)
        # если щёлкнули в пределах кнопки очистить, очищаем экран (рисуем исходный фон bg поверх экрана)
        if button_rect.collidepoint(pos):
            screen.blit(bg, (0, 0))
            short_click.play(0)

    # цикл обработки событий в кадре
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            # при нажатии на правую стрелку на клавиатуре переходим к следующему цвету в палитре
            if event.key == pygame.K_RIGHT:
                if ind < len(coords) - 1:
                    ind += 1
                else:
                    ind = 0  # если дошли до последнего цвета, возвращаемся к началу

    # создаём надпись-инструкцию
    instruction = 'Рисовалка'
    mssg = font.render(instruction, True, WHITE)
    rct_mssg = mssg.get_rect(center=(w // 2, h - 50))
    screen.blit(mssg, rct_mssg)

    pygame.display.flip()  # обновление кадра

pygame.mixer.music.stop()  # останавливаем музыку перед завершением игры
pygame.quit()
