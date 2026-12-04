import pygame


class Button:
    def __init__(self, text, center, size=(170, 45)):
        self.text = text
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = center

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

    def draw(self, screen):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (70, 70, 70) if hover else (0, 0, 0), self.rect, border_radius=6)
        draw_text(screen, self.text, self.rect.center, 30)


def draw_text(screen, text, center, size, color=(255, 255, 255)):
    image = pygame.font.Font(None, size).render(text, True, color)
    screen.blit(image, image.get_rect(center=center))


def draw_dialog(screen, text, buttons):
    box = pygame.Rect(0, 0, 580, 180)
    box.center = (400, 280)
    pygame.draw.rect(screen, (0, 96, 173), box, border_radius=10)
    draw_text(screen, text, (400, 240), 30)
    for button in buttons:
        button.draw(screen)
