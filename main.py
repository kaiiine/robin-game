import asyncio
import os
import sys

# Le jeu charge ses ressources avec des chemins "../..." : on se place dans src/
SRC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
sys.path.insert(0, SRC_DIR)
os.chdir(SRC_DIR)

import pygame
from game import Game
from ui import Button, draw_text


async def menu(screen):
    background = pygame.transform.smoothscale(pygame.image.load("../sprites/robin_alone.png"), (800, 600))
    play = Button("Jouer", (400, 520))
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if play.clicked(event) or event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return True

        screen.blit(background, (0, 0))
        draw_text(screen, "New Super Robin Bros", (400, 60), 60, (0, 0, 0))
        play.draw(screen)
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


async def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("New Super Robin Bros")

    # "Accueil" dans le menu pause ramene ici ; "Jouer" relance une nouvelle partie
    while await menu(screen):
        if not await Game(screen).run():
            break

    pygame.quit()


asyncio.run(main())
