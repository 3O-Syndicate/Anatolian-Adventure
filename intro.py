"""The opening crawl: the story told before a new game starts with the tutorial.

A line in blue fades in and out, the title shrinks away into the night sky,
then the story scrolls up and away on a tilted plane. Enter, Space or Esc
skips it. main.py shows it before level 0 of a new game (and from the start
menu with H); runs started with --level never show it.

pygame has no 3D, so the tilt is faked one screen row at a time: each row
takes the matching row of the pre-rendered story page and squeezes it to the
width that row would have at that distance.
"""
import random
import math

import pygame

from settings import WIDTH, HEIGHT

FONT_PATH = "font/PublicPixel.ttf"

OPENING_LINE = "Evvel zaman içinde, kalbur saman içinde…"
EPISODE = "Bölüm 0"
EPISODE_TITLE = "GALAKTİK TESBİH"
STORY = (
    "Gökyüzünün ötesindeki Ay Hanedanı bin yıldır yıldızların tahtını korur.",
    "Tahtın varisi Prenses Ay Ben, kimliğini gizleyerek Anadolu'nun ücra bir "
    "köyüne sığınmıştır. Köylüler onu yalnızca \"köydeki çinli kız\" olarak tanır.",
    "Ama bir adam onu farklı görür. Köyün en inatçı, en kalın bıyıklı adamı "
    "İSMAİL DOĞAN, ilk görüşte prensese gönlünü kaptırır.",
    "Tahtı ele geçirmek isteyen karanlık lord SUM TIN WONG prensesin izini bulur. "
    "Dolunay gecesi Wong'un goblin muhafızları köye iner ve Ay Ben'i kaçırır.",
    "Wong'un kalesine giden yolu yalnızca bir şey açabilir: yıldız tozundan "
    "dövülmüş GALAKTİK TESBİH. Ama tesbihin 33 altın boncuğu dağlara, "
    "mağaralara ve yerin altına saçılmıştır.",
    "Köyün bilgesi NASREDDİN HOCA tek bir şey söyler: \"33 boncuğu getir evlat. "
    "Gerisini tesbih halleder.\"",
    "Atletini giyen İsmail cebindeki son liralarla yola çıkar. Önünde goblinler, "
    "karanlık mağaralar ve kıyameti bekleyen bir galaksi vardır.",
    "Bir de her gece rüyasında kendisine seslenen bir prenses…",
)

SKY = (6, 8, 24)
BLUE = (92, 196, 240)
GOLD = (255, 214, 72)
GREY = (150, 150, 170)

# timeline, in milliseconds
OPENING_FADE = 900
OPENING_END = 5000  # the blue line is gone
TITLE_TIME = 7500  # the title shrinks away over this long
CRAWL_DELAY = 1200  # the story starts this long after the title
CRAWL_SPEED = 42  # page pixels per second along the tilted plane
FADE_OUT = 1500  # the last part of the crawl fades to black

PAGE_WIDTH = 1000
HORIZON = 40  # screen y the plane vanishes at
NEAREST = HEIGHT - HORIZON
FAR_SCALE = 0.08  # rows smaller than this are not drawn
READ_SCALE = 0.45  # the crawl ends once the last line is this small
SKIP_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE)


def plane_distance(scale):
    """How far along the plane (page pixels) a row drawn at this scale is."""
    return NEAREST * (1 / scale - 1)


def justify(words, font, width):
    """Render one line of words spread to exactly `width` pixels."""
    images = [font.render(word, False, GOLD) for word in words]
    line = pygame.Surface((width, font.get_linesize()), pygame.SRCALPHA)
    gap = (width - sum(image.get_width() for image in images)) / max(1, len(images) - 1)
    x = 0.0
    for image in images:
        line.blit(image, (round(x), 0))
        x += image.get_width() + gap
    return line


def wrap(text, font, width):
    """Split text into lines of words that fit in `width` pixels."""
    lines, line = [], []
    for word in text.split():
        if line and font.size(" ".join(line + [word]))[0] > width:
            lines.append(line)
            line = []
        line.append(word)
    if line:
        lines.append(line)
    return lines


def build_page(width=PAGE_WIDTH):
    """The whole story as one tall surface: headings centred, paragraphs justified."""
    body = pygame.font.Font(FONT_PATH, 24)
    heading = pygame.font.Font(FONT_PATH, 40)
    line_height = 40
    rows = []  # (surface, centred)
    rows.append((body.render(EPISODE, False, GOLD), True))
    rows.append((heading.render(EPISODE_TITLE, False, GOLD), True))
    rows.append((None, False))
    for paragraph in STORY:
        lines = wrap(paragraph, body, width)
        for i, words in enumerate(lines):
            last = i == len(lines) - 1
            image = body.render(" ".join(words), False, GOLD) if last else justify(words, body, width)
            rows.append((image, False))
        rows.append((None, False))
    page = pygame.Surface((width, line_height * len(rows) + 16), pygame.SRCALPHA)
    y = 0
    for image, centred in rows:
        if image is not None:
            x = (width - image.get_width()) // 2 if centred else 0
            page.blit(image, (x, y))
            y += max(line_height, image.get_height() + 16)
        else:
            y += line_height
    return page.subsurface((0, 0, width, y)).copy()


class OpeningCrawl:
    def __init__(self, seed=7):
        self.elapsed = 0
        self.finished = False
        self.page = build_page()
        self.opening = pygame.font.Font(FONT_PATH, 24).render(OPENING_LINE, False, BLUE)
        title_font = pygame.font.Font(FONT_PATH, 64)
        top = title_font.render("ANATOLIAN", False, GOLD)
        bottom = title_font.render("ADVENTURE", False, GOLD)
        self.title = pygame.Surface((max(top.get_width(), bottom.get_width()),
                                     top.get_height() + bottom.get_height() + 24), pygame.SRCALPHA)
        self.title.blit(top, ((self.title.get_width() - top.get_width()) // 2, 0))
        self.title.blit(bottom, ((self.title.get_width() - bottom.get_width()) // 2, top.get_height() + 24))
        self.hint = pygame.font.Font(FONT_PATH, 11).render("Geçmek için Enter", False, GREY)
        rng = random.Random(seed)
        self.stars = [(rng.randrange(WIDTH), rng.randrange(HEIGHT), rng.choice((1, 1, 1, 2)),
                       rng.randrange(90, 255), rng.random() * math.tau) for _ in range(170)]
        crawl_time = (self.page.get_height() + plane_distance(READ_SCALE)) / CRAWL_SPEED * 1000
        self.crawl_start = OPENING_END + CRAWL_DELAY
        self.duration = round(self.crawl_start + crawl_time)

    # --- control -------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in SKIP_KEYS:
            self.finished = True

    def update(self, dt):
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.finished = True

    def scroll(self):
        """Distance the first page row has travelled into the screen."""
        return max(0.0, (self.elapsed - self.crawl_start) * CRAWL_SPEED / 1000)

    # --- drawing -------------------------------------------------------------
    def draw(self, screen):
        screen.fill(SKY)
        self.draw_sky(screen)
        if self.elapsed < OPENING_END:
            self.draw_opening(screen)
        else:
            self.draw_crawl(screen)
            self.draw_title(screen)
        fade = (self.elapsed - (self.duration - FADE_OUT)) / FADE_OUT
        if fade > 0:
            cover = pygame.Surface(screen.get_size())
            cover.set_alpha(round(255 * min(1, fade)))
            screen.blit(cover, (0, 0))
        if self.elapsed > 1500:
            screen.blit(self.hint, (16, 14))

    def draw_sky(self, screen):
        t = self.elapsed / 1000
        for x, y, size, brightness, phase in self.stars:
            level = brightness * (0.75 + 0.25 * math.sin(t * 1.7 + phase))
            screen.fill((round(level),) * 3, (x, y, size, size))
        # the crescent of the Ay dynasty
        pygame.draw.circle(screen, (246, 236, 196), (1110, 104), 30)
        pygame.draw.circle(screen, SKY, (1124, 96), 27)

    def draw_opening(self, screen):
        t = self.elapsed
        alpha = min(1, t / OPENING_FADE, (OPENING_END - t) / OPENING_FADE)
        image = self.opening.copy()
        image.set_alpha(round(255 * max(0, alpha)))
        screen.blit(image, image.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    def draw_title(self, screen):
        t = (self.elapsed - OPENING_END) / TITLE_TIME
        if t >= 1:
            return
        scale = 1.5 / (1 + 7 * t)
        size = (round(self.title.get_width() * scale), round(self.title.get_height() * scale))
        if size[0] < 2 or size[1] < 2:
            return
        image = pygame.transform.smoothscale(self.title, size)
        image.set_alpha(round(255 * min(1, (1 - t) / 0.35)))
        screen.blit(image, image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))

    def draw_crawl(self, screen):
        scroll = self.scroll()
        if scroll <= 0:
            return
        page_height = self.page.get_height()
        top = HORIZON + math.ceil(FAR_SCALE * NEAREST)
        for y in range(top, HEIGHT):
            scale = (y - HORIZON) / NEAREST
            row = int(scroll - plane_distance(scale))
            if not 0 <= row < page_height:
                continue
            width = round(PAGE_WIDTH * scale)
            line = pygame.transform.smoothscale(self.page.subsurface((0, row, PAGE_WIDTH, 1)), (width, 1))
            line.set_alpha(round(255 * min(1, (scale - FAR_SCALE) / 0.2)))
            screen.blit(line, ((WIDTH - width) // 2, y))
