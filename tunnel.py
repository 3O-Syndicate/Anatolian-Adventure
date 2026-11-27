"""Tunnel footprint and texture shared by the game and editor."""
import pygame

from settings import TILESIZE

TUNNEL_SIZE = (3 * TILESIZE, TILESIZE)


def tunnel_rect(entity):
    return pygame.Rect((entity["x"] - 1) * TILESIZE, entity["y"] * TILESIZE, *TUNNEL_SIZE)


def load_tunnel_image():
    try:
        image = pygame.image.load("objects/tunnel.png").convert_alpha()
    except FileNotFoundError:
        return pygame.Surface(TUNNEL_SIZE, pygame.SRCALPHA)
    return pygame.transform.scale(image, TUNNEL_SIZE)
