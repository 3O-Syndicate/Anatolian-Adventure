"""The goblin chief at the end of the last level, and the short scene that introduces him.

The fight is one pattern to learn by heart: he crouches and leaps onto the player,
who runs under him and ends up behind his back while he sits dizzy. Two hits (a stomp, or a bullet in
the back), then he leaps again. HEALTH / HITS_PER_ROUND rounds finish him.
"""
import pygame
import assets
import globals as G
from effects import Ring, burst
from enemy import GoblinEnemy
from settings import WIDTH, HEIGHT, TILESIZE


def ease(t):
    """0..1 -> 0..1, starting and stopping gently."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class GoblinBoss(GoblinEnemy):
    """States: wait (above the screen) -> stand -> crouch -> leap -> dazed -> stand ...

    His fall hurts, and so does touching him while he gets ready to leap; dizzy, he is harmless.
    """
    is_boss = True
    NAME = "Goblin Ağası"
    HEALTH = 6
    HITS_PER_ROUND = 2
    SCORE = 2000
    DAMAGE = 40
    SIZE = (128, 176)
    ARENA = 10 * TILESIZE     # he fights while the player is this near his spawn
    PAST = TILESIZE           # lands on the spot the player stood on, a little behind it
    JUMP = 22                 # high enough for a big hero to run under
    AIR_TICKS = 2 * JUMP + 1
    CROUCH_TICKS = 40
    DAZED_TICKS = 150
    WAIT_HEIGHT = 25 * TILESIZE

    def __init__(self, pos, direction=-1):
        self.state = "stand"  # set first: the base __init__ picks the first frame
        self.squash = 0.0
        super().__init__(pos, direction)
        self.home = self.rect.centerx
        self.timer = 0
        self.hits = 0
        self.shown_health = 0.0  # what the health bar shows; it follows health smoothly
        self.awake = False
        self.state = "wait"
        self.rect.y -= self.WAIT_HEIGHT
        self.position.update(self.rect.topleft)

    def current_animation(self):
        return "boss/stand" if self.state == "wait" else f"boss/{self.state}"

    def set_state(self, state, ticks=0):
        self.state = state
        self.timer = ticks
        self.anim_ticks = 0
        frames = (G.enemy_frames or {}).get(self.current_animation())
        if frames:  # the dizzy frames are lower, so he is easy to jump on
            self.rect = frames[0][0].get_rect(midbottom=self.rect.midbottom)
            self.position.update(self.rect.topleft)

    def animate(self):
        super().animate()
        self.squash *= 0.88
        if self.squash > 0.01:  # flattened by the landing, feet in place
            w, h = self.image.get_size()
            flat = pygame.transform.scale(self.image, (w, round(h * (1 - self.squash))))
            self.image = pygame.Surface((w, h), pygame.SRCALPHA)
            self.image.blit(flat, (0, h - flat.get_height()))

    def player_near(self):
        return abs(G.player.base_player_rect.centerx - self.home) <= self.ARENA

    def update(self):
        if G.player is None or G.player.is_caged:
            return
        self.previous_rect = self.rect.copy()
        self.timer -= 1
        if self.awake:
            self.shown_health += (self.health - self.shown_health) * 0.08
        if self.state == "wait":
            if self.player_near() and G.game_level.boss_intro is None:
                G.game_level.boss_intro = BossIntro(self)
        elif self.state == "leap":
            self.fly()
        elif self.state == "stand":
            self.face(G.player.base_player_rect.centerx)
            away = abs(self.rect.centerx - self.home) > TILESIZE
            if (self.player_near() or away) and G.game_level.boss_intro is None:
                self.set_state("crouch", self.CROUCH_TICKS)
        elif self.timer <= 0:
            if self.state == "crouch":
                if self.player_near():
                    self.leap_over(G.player.base_player_rect.centerx)
                else:
                    self.leap_to(self.home)  # never chases a player out of the arena
            else:
                self.set_state("stand")
        self.animate()

    def leap_over(self, x):
        self.face(x)
        self.leap_to(x + self.direction * self.PAST)

    def leap_to(self, x):
        self.face(x)
        self.set_state("leap")
        self.speed = abs(x - self.rect.centerx) / self.AIR_TICKS
        self.velocity_y = -self.JUMP

    def drop_in(self):
        """The entrance: straight down from above the screen."""
        self.set_state("leap")
        self.speed = 0
        self.velocity_y = 12

    def fly(self):
        self.position += (self.direction * self.speed, self.velocity_y)
        self.velocity_y = min(self.velocity_y + 1, TILESIZE - 1)  # never skips a tile
        self.rect.topleft = round(self.position.x), round(self.position.y)
        if self.velocity_y > 0 and G.game_level.solid_at_pixel(self.rect.centerx, self.rect.bottom):
            self.rect.bottom = self.rect.bottom // TILESIZE * TILESIZE
            self.land()
        elif self.rect.top > G.game_level.floor.get_height():
            self.kill()

    def land(self):
        self.velocity_y = 0
        self.hits = 0
        self.squash = 0.35
        self.set_state("dazed" if self.awake else "stand", self.DAZED_TICKS)
        if not self.awake:
            self.awake = True
            for enemy in list(G.enemy_group):  # the fight is one against one
                if enemy is not self:
                    enemy.kill()
        G.game_level.shake_timer = 16
        G.game_level.shake_amount = 7
        Ring(self.rect.midbottom, colour=(230, 210, 170), reach=110)
        burst(self.rect.midbottom, 14, 6, hearts=0, colours=((214, 190, 150), (170, 140, 100)))
        if G.cage_break_sound:
            G.cage_break_sound.play()

    def on_player_contact(self, player):
        if self.state == "crouch":  # the first half lets a player who just hit him get away
            return self.timer <= self.CROUCH_TICKS // 2
        return self.state == "leap" and self.velocity_y > 0

    def on_stomp(self, player):
        if self.state == "dazed":
            self.take_hit()

    def on_bullet_hit(self, bullet):
        if self.state != "dazed":
            return
        if bullet.x_vel * self.direction > 0:
            self.take_hit()
        elif G.create_floating_text:
            G.create_floating_text("Arkadan vur!", (self.rect.centerx, self.rect.top - 8), (255, 235, 140))

    def take_hit(self):
        self.health -= 1
        self.hits += 1
        self.hit_flash = self.HIT_FLASH
        self.squash = 0.15
        if self.health <= 0:
            G.game_level.shake_timer = 24
            G.game_level.shake_amount = 8
            Ring(self.rect.center, life=40, colour=(255, 230, 140), reach=180)
            burst(self.rect.center, 40, 9, hearts=0)
            self.die()
            assets.fade_to_level_bgm()
            return
        if G.hurt_sound:
            G.hurt_sound.play()
        if self.hits >= self.HITS_PER_ROUND:
            self.set_state("crouch", self.CROUCH_TICKS)


class BossIntro:
    """Black bars close in, the camera glides over, he drops from the sky, his name
    appears and his health bar fills up; then the camera glides back.

    main() runs this instead of the world, so the hero and the countdown wait.
    """
    PAN = 50
    TITLE = 95
    END = 260
    BAR = 90

    def __init__(self, boss):
        self.boss = boss
        self.ticks = 0
        assets.play_bgm(assets.BOSS_BGM)
        self.start = G.game_level.offset.copy()
        # the hero's height, the boss's column: he is standing in the same arena
        self.view = pygame.Vector2(boss.home - WIDTH // 2, G.game_level.camera_target().y)
        self.title = pygame.font.Font("font/PublicPixel.ttf", 44).render(boss.NAME, True, (255, 214, 90))
        self.shadow = pygame.font.Font("font/PublicPixel.ttf", 44).render(boss.NAME, True, (24, 26, 36))

    def update(self):
        self.ticks += 1
        level, player = G.game_level, G.player
        player.update_waiting()
        if self.ticks <= self.PAN:
            level.offset = self.start.lerp(self.view, ease(self.ticks / self.PAN))
        elif self.ticks >= self.END - self.PAN:
            level.offset = self.view.lerp(level.camera_target(),
                                          ease((self.ticks - self.END + self.PAN) / self.PAN))
        if self.ticks == self.PAN:
            self.boss.drop_in()
        self.boss.update()
        level.update_shake()
        if self.ticks >= self.END:
            level.boss_intro = None

    def draw(self, screen):
        closing = ease(min(self.ticks, self.END - self.ticks) / 35)
        bar = round(self.BAR * closing)
        screen.fill((0, 0, 0), (0, 0, WIDTH, bar))
        screen.fill((0, 0, 0), (0, HEIGHT - bar, WIDTH, bar))
        shown = ease(min(self.ticks - self.TITLE, self.END - self.PAN + 20 - self.ticks) / 25)
        if shown > 0:
            x = WIDTH // 2 - round((1 - shown) * 60)  # slides in while it fades
            for image, shift in ((self.shadow, 4), (self.title, 0)):
                image.set_alpha(round(255 * shown))
                screen.blit(image, image.get_rect(center=(x + shift, 150 + shift)))
        G.ui.display_boss()
