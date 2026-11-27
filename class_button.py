# Класс кнопки для Pygame. Кнопка — это спрайт с картинкой, расположением, размером, текстом и звуком.
import pygame


class Button(pygame.sprite.Sprite):
    def __init__(self, pos_center, width, height, image, text=None, sound=None):
        super().__init__()  # конструктор родительского класса pygame для спрайтов
        self.image = pygame.image.load(image)  # загружаем картинку кнопки
        self.image = pygame.transform.scale(self.image, (width, height))  # меняем размер картинки на заданный width и height

        # задаём расположение кнопки: center=pos_center означает, что кнопка будет расположена так, чтобы её центр совпал с точкой pos_center
        self.rect = self.image.get_rect(center=pos_center)
        self.text = text  # текст, который будет написан на кнопке
        
        # если указан звук — загружаем его
        if sound:
            self.sound = pygame.mixer.Sound(sound)
        else:
            self.sound = None

    # метод для отрисовки кнопки и её текста на экране
    def draw(self, screen):
        screen.blit(self.image, self.rect)
        if self.text:
            font = pygame.font.SysFont("Arial", 28, bold=True, italic=True)
            text_surf = font.render(self.text, True, (0, 0, 0))
            text_rect = text_surf.get_rect(center=self.rect.center)
            screen.blit(text_surf, text_rect)

    # метод для проверки, попал ли клик в кнопку
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)  # True/False

    # метод для включения звука кнопки, если он есть.
    def play_sound(self):
        if self.sound:
            self.sound.play()
