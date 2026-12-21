"""Paused overview of the active level, drawn from its current terrain and sprites."""
import math

import pygame

import globals as G
from level_format import EMPTY
from settings import game_stats
from ui import keycap, level_name


INK = (19, 23, 33)
PAPER = (249, 235, 204)
GOLD = (249, 207, 122)
EDGE = (102, 82, 63)
TERRAIN = {"1": (73, 111, 85), "2": (87, 65, 63), "3": (143, 88, 69), "#": (56, 65, 83)}

# Names, colours and glyphs shared by the map and its legend.
MARKERS = {
    "player": ("Konumun", (112, 244, 225), "ring"),
    "goal": ("Bölüm sonu", (154, 226, 123), "B"),
    "checkpoint": ("Kontrol noktası", (111, 199, 249), "K"),
    "active": ("Etkin kontrol noktası", (182, 230, 255), "K"),
    "tunnel": ("Tünel çifti", (199, 165, 246), "T"),
    "chest": ("Sandık", (238, 165, 104), "S"),
    "shop": ("Bakkal", (255, 185, 154), "B"),
    "hint": ("İpucu", (205, 196, 178), "?"),
    "elder": ("Hoca", (163, 231, 155), "D"),
    "enemy": ("Düşman", (255, 122, 120), "triangle"),
    "bead": ("Altın boncuk", (255, 218, 94), "diamond"),
    "coin": ("Altın", (239, 176, 92), "dot"),
    "kimiz": ("Kımız", (245, 237, 208), "I"),
    "health potion": ("Can iksiri", (249, 152, 194), "+"),
    "ammo": ("Mermi", (178, 199, 224), "M"),
    "wallet": ("Cüzdan", (238, 207, 150), "C"),
}


class LevelMap:
    """Snapshot the map when opened, while the simulation is paused."""

    def __init__(self, screen, level, player):
        self.surface = screen.copy()
        scrim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        scrim.fill((11, 13, 20, 220))
        self.surface.blit(scrim, (0, 0))
        panel = self.surface.get_rect().inflate(-96, -64)
        pygame.draw.rect(self.surface, EDGE, panel, border_radius=10)
        pygame.draw.rect(self.surface, INK, panel.inflate(-4, -4), border_radius=8)
        pygame.draw.rect(self.surface, GOLD, (panel.left + 32, panel.top, 64, 4))

        font_path = "font/PublicPixel.ttf"
        title_font = pygame.font.Font(font_path, 28)
        label_font = pygame.font.Font(font_path, 11)
        self.marker_font = pygame.font.Font(font_path, 8)
        self.world = level.floor.get_rect()
        area = panel.inflate(-64, 0)
        chart = pygame.Rect(area.left, panel.top + 85, area.width, panel.height - 225)
        self.bounds = self.world.fit(chart.inflate(-16, -16))

        title = title_font.render("Harita", False, GOLD)
        subtitle = label_font.render(level_name(game_stats["current_level"]), False, PAPER)
        self.surface.blit(title, title.get_rect(midleft=(area.left, panel.top + 46)))
        self.surface.blit(subtitle, subtitle.get_rect(midleft=(area.left + title.get_width() + 28, panel.top + 46)))
        x = area.right
        for part in (label_font.render("Kapat", False, PAPER), keycap("Esc", label_font), keycap("M", label_font)):
            rect = part.get_rect(midright=(x, panel.top + 46))
            self.surface.blit(part, rect)
            x = rect.left - 10

        pygame.draw.rect(self.surface, (15, 19, 28), chart)
        pygame.draw.rect(self.surface, EDGE, chart, 1)
        self.draw_terrain(level.terrain_rows)
        self.draw_markers(level, player, chart, label_font)

    def project(self, position):
        x, y = position
        return (self.bounds.left + round(x * self.bounds.width / self.world.width),
                self.bounds.top + round(y * self.bounds.height / self.world.height))

    def draw_terrain(self, rows):
        pygame.draw.rect(self.surface, (36, 47, 62), self.bounds)
        terrain = pygame.Surface((len(rows[0]), len(rows)))
        terrain.fill(INK)
        for y, row in enumerate(rows):
            for x, tile in enumerate(row):
                if tile != EMPTY:
                    terrain.set_at((x, y), TERRAIN.get(tile, (99, 93, 109)))
        # Scale the tile grid with nearest-neighbour filtering so pits and thin walls stay crisp.
        terrain = pygame.transform.scale(terrain, self.bounds.size)
        terrain.set_colorkey(INK)
        scale_x = self.bounds.width / len(rows[0])
        scale_y = self.bounds.height / len(rows)
        for col in range(8, len(rows[0]), 8):
            x = self.bounds.left + round(col * scale_x)
            pygame.draw.line(self.surface, (42, 54, 70), (x, self.bounds.top), (x, self.bounds.bottom - 1))
        for row in range(8, len(rows), 8):
            y = self.bounds.top + round(row * scale_y)
            pygame.draw.line(self.surface, (42, 54, 70), (self.bounds.left, y), (self.bounds.right - 1, y))
        self.surface.blit(terrain, self.bounds)

    def draw_marker(self, kind, pos, glyph=None):
        _, color, default = MARKERS[kind]
        x, y = pos
        if default == "dot":
            pygame.draw.circle(self.surface, INK, pos, 3)
            pygame.draw.circle(self.surface, color, pos, 2)
        elif default in ("diamond", "triangle"):
            points = [(x, y - 5), (x + 4, y + 3), (x - 4, y + 3)]
            if default == "diamond":
                points = [(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)]
            pygame.draw.polygon(self.surface, color, points)
            pygame.draw.polygon(self.surface, INK, points, 1)
        elif default == "ring":
            pygame.draw.circle(self.surface, INK, pos, 10)
            pygame.draw.circle(self.surface, color, pos, 9, 2)
            pygame.draw.circle(self.surface, PAPER, pos, 3)
        else:
            label = self.marker_font.render(glyph or default, False, INK)
            badge = label.get_rect(center=pos).inflate(6, 4)
            pygame.draw.rect(self.surface, INK, badge.inflate(2, 2), border_radius=3)
            pygame.draw.rect(self.surface, color, badge, border_radius=2)
            self.surface.blit(label, label.get_rect(center=pos))

    def draw_markers(self, level, player, chart, font):
        present = {"player"}
        self.surface.set_clip(chart)
        for pair, (entrance, exit_) in level.tunnels.items():
            start = pygame.Vector2(self.project(entrance.center))
            end = pygame.Vector2(self.project(exit_.center))
            count = max(1, math.ceil(start.distance_to(end) / 6))
            for step in range(1, count):
                pygame.draw.circle(self.surface, (143, 116, 176), start.lerp(end, step / count), 1)
            self.draw_marker("tunnel", start, str(pair))
            self.draw_marker("tunnel", end, str(pair))
            present.add("tunnel")

        markers = [(item.type, item.rect.center) for item in G.items_group]
        markers.extend(("enemy", enemy.rect.center) for enemy in G.enemy_group)
        markers.extend(("wallet", wallet.rect.center) for wallet in level.wallets if wallet.alive())
        markers.extend(("chest", chest.rect.center) for chest in level.chests if not chest.activated)
        markers.extend(("shop", shop.center) for shop in level.shop.buildings)
        markers.extend(("hint", sign.anchor) for sign in level.hint_signs if sign is not level.npc)
        markers.extend(("active" if flag is level.last_checkpoint else "checkpoint", flag.rect.center)
                       for flag in level.checkpoints)
        if level.npc is not None:
            markers.append(("elder", level.npc.rect.center))
        if level.goal is not None:
            markers.append(("goal", level.goal.rect.center))
        for kind, pos in markers:
            if kind in MARKERS:
                self.draw_marker(kind, self.project(pos))
                present.add(kind)
        self.draw_marker("player", self.project(player.base_player_rect.center))
        self.surface.set_clip(None)

        keys = (kind for kind in MARKERS if kind in present)
        for index, kind in enumerate(keys):
            row, col = divmod(index, 4)
            x = chart.left + 12 + col * (chart.width // 4)
            y = chart.bottom + 24 + row * 26
            self.draw_marker(kind, (x, y))
            name = font.render(MARKERS[kind][0], False, PAPER)
            self.surface.blit(name, name.get_rect(midleft=(x + 19, y)))

    def draw(self, screen):
        screen.blit(self.surface, (0, 0))
