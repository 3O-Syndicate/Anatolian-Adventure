"""The opening crawl and the Turkish capitals in the pixel font, run headless.

Run from anywhere:  python -m unittest discover tests
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

SCREEN = None


def setUpModule():
    global SCREEN
    os.chdir(ROOT)  # the font is loaded by relative path
    pygame.init()
    SCREEN = pygame.display.set_mode((1280, 720))


def tearDownModule():
    pygame.quit()


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0, unicode="")


class OpeningCrawlTest(unittest.TestCase):
    def setUp(self):
        from intro import OpeningCrawl
        self.crawl = OpeningCrawl()

    def test_skip_keys_end_it(self):
        from intro import OpeningCrawl
        for code in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
            crawl = OpeningCrawl()
            crawl.handle_event(key(code))
            self.assertTrue(crawl.finished, pygame.key.name(code))

    def test_other_keys_do_not(self):
        for code in (pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_m):
            self.crawl.handle_event(key(code))
        self.assertFalse(self.crawl.finished)

    def test_ends_by_itself(self):
        self.crawl.update(self.crawl.duration - 1)
        self.assertFalse(self.crawl.finished)
        self.crawl.update(1)
        self.assertTrue(self.crawl.finished)

    def test_length_is_reasonable(self):
        self.assertTrue(40_000 < self.crawl.duration < 90_000, self.crawl.duration)

    def test_draws_every_phase(self):
        """Opening line, title, crawl and the fade-out all draw something on the sky."""
        from intro import SKY
        for t in (0, 2500, 6000, 20_000, self.crawl.duration - 500, self.crawl.duration):
            self.crawl.elapsed = t
            self.crawl.draw(SCREEN)
        self.crawl.elapsed = 20_000
        self.crawl.draw(SCREEN)
        lower_half = SCREEN.subsurface((0, 400, 1280, 320))
        golden = sum(1 for x in range(0, 1280, 4) for y in range(0, 320, 4)
                     if lower_half.get_at((x, y))[:3] != SKY and lower_half.get_at((x, y))[0] > 200
                     and lower_half.get_at((x, y))[2] < 150)
        self.assertGreater(golden, 50, "the story text should be on screen 20 s in")

    def test_every_paragraph_is_on_the_page(self):
        from intro import STORY, PAGE_WIDTH, wrap
        body = pygame.font.Font("font/PublicPixel.ttf", 24)
        lines = sum(len(wrap(paragraph, body, PAGE_WIDTH)) for paragraph in STORY)
        self.assertGreaterEqual(self.crawl.page.get_height(), lines * 40)
        for paragraph in STORY:
            for words in wrap(paragraph, body, PAGE_WIDTH):
                self.assertLessEqual(body.size(" ".join(words))[0], PAGE_WIDTH)


class TurkishCapitalsTest(unittest.TestCase):
    """Public Pixel drew Ç Ğ İ Ö Ş Ü like lowercase; art/turkish_capitals.py redrew them."""

    def pixels(self, text):
        font = pygame.font.Font("font/PublicPixel.ttf", 8)
        image = font.render(text, False, (255, 255, 255), (0, 0, 0))
        return [(x, y) for x in range(image.get_width()) for y in range(image.get_height())
                if image.get_at((x, y))[0] > 128]

    def test_capitals_differ_from_lowercase(self):
        for upper, lower in zip("ÇĞİÖŞÜ", "çğiöşü"):
            self.assertNotEqual(self.pixels(upper), self.pixels(lower), upper)

    def test_capitals_are_as_tall_as_plain_capitals(self):
        """The letter body spans at least 6 of the 7 rows of a plain capital."""
        for upper, plain in zip("ÇĞİÖŞÜ", "CGIOSU"):
            rows = {y for _, y in self.pixels(upper)}
            plain_rows = {y for _, y in self.pixels(plain)}
            self.assertGreaterEqual(len(rows & plain_rows), 6, upper)


if __name__ == "__main__":
    unittest.main()
