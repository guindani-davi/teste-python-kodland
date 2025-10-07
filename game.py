from math import floor

import pgzrun
from pygame import Rect

WIDTH = 800
HEIGHT = 480

GRAVITY = 0.6
FLOOR_Y = 400
game_state = "menu"
sound_on = True


class AnimatedActor:
    def __init__(self, frames, pos, frame_time=0.15):
        self.frames = [Actor(f) for f in frames]
        self.index = 0
        self.timer = 0
        self.frame_time = frame_time
        self.pos = pos
        for f in self.frames:
            f.pos = pos

    @property
    def actor(self):
        return self.frames[floor(int(self.index))]

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.frame_time:
            self.index = (self.index + 1) % len(self.frames)
            self.timer = 0
        for f in self.frames:
            f.pos = self.pos

    def draw(self):
        self.actor.draw()


class Hero(AnimatedActor):
    def __init__(self, idle_frames, run_frames, jump_frames, pos):
        self.idle_actors = [Actor(f) for f in idle_frames]
        self.run_actors = [Actor(f) for f in run_frames]
        self.jump_actors = [Actor(f) for f in jump_frames]
        self.state = "idle"
        self.direction = 1
        self.vertical_speed = 0
        self.on_ground = False

        super().__init__(idle_frames, pos)
        self.frames = self.idle_actors
        for f in self.frames:
            f.pos = pos

    def move(self):
        keys_pressed = False
        if keyboard.left:
            self.pos = (self.pos[0] - 3, self.pos[1])
            self.direction = -1
            keys_pressed = True
        if keyboard.right:
            self.pos = (self.pos[0] + 3, self.pos[1])
            self.direction = 1
            keys_pressed = True

        if keyboard.up and self.on_ground:
            self.vertical_speed = -15
            self.on_ground = False
            if sound_on:
                sounds.jump.play()

        self.vertical_speed += GRAVITY
        self.pos = (self.pos[0], self.pos[1] + self.vertical_speed)
        if self.pos[1] >= FLOOR_Y:
            self.pos = (self.pos[0], FLOOR_Y)
            self.vertical_speed = 0
            self.on_ground = True

        if not self.on_ground:
            if self.state != "jump":
                self.frames = self.jump_actors
                self.index = 0
            self.state = "jump"
        elif keys_pressed:
            if self.state != "run":
                self.frames = self.run_actors
                self.index = 0
            self.state = "run"
        else:
            if self.state != "idle":
                self.frames = self.idle_actors
                self.index = 0
            self.state = "idle"

        for f in self.frames:
            f.pos = self.pos

    def update(self, dt):
        super().update(dt)

    def draw(self):
        self.actor.draw()

    def rect(self):
        return Rect(
            self.actor.left, self.actor.top, self.actor.width, self.actor.height
        )


class Enemy(AnimatedActor):
    def __init__(self, frames, pos, min_x, max_x):
        super().__init__(frames, pos)
        self.min_x = min_x
        self.max_x = max_x
        self.speed = 2
        self.direction = 1

    def patrol(self):
        x, y = self.pos
        x += self.speed * self.direction
        if x < self.min_x or x > self.max_x:
            self.direction *= -1
        self.pos = (x, y)
        for f in self.frames:
            f.flip_x = self.direction == -1

    def rect(self):
        return Rect(
            self.actor.left, self.actor.top, self.actor.width, self.actor.height
        )


button_start = Actor("button_start", (WIDTH // 2, 200))
button_sound = Actor("button_sound", (WIDTH // 2, 280))
button_exit = Actor("button_exit", (WIDTH // 2, 360))

hero = Hero(
    [
        "hero_idle_1",
        "hero_idle_2",
    ],
    ["hero_run_1", "hero_run_2"],
    ["hero_jump_1", "hero_jump_2"],
    (200, FLOOR_Y),
)
enemies = [
    Enemy(["enemy_walk1", "enemy_walk2"], (500, FLOOR_Y), 450, 700),
]

background = Actor("background", (WIDTH // 2, HEIGHT // 2))

if sound_on:
    music.play("theme")
    music.set_volume(0.4)


def update(dt):
    global game_state
    if game_state == "menu":
        return

    hero.move()
    hero.update(dt)
    for enemy in enemies:
        enemy.patrol()
        enemy.update(dt)
        if hero.rect().colliderect(enemy.rect()):
            if sound_on:
                sounds.hit.play()
            game_state = "menu"


def reset_game():
    global hero, enemies, game_state
    hero = Hero(
        ["hero_idle_1", "hero_idle_2"],
        ["hero_run_1", "hero_run_2"],
        ["hero_jump_1", "hero_jump_2"],
        (200, FLOOR_Y),
    )
    enemies = [
        Enemy(["enemy_walk1", "enemy_walk2"], (500, FLOOR_Y), 450, 700),
    ]
    game_state = "playing"


def draw():
    screen.clear()
    background.draw()
    if game_state == "menu":
        screen.draw.text(
            "PLATFORM GAME", center=(WIDTH // 2, 100), fontsize=60, color="white"
        )
        button_start.draw()
        button_sound.draw()
        button_exit.draw()
    else:
        hero.draw()
        for enemy in enemies:
            enemy.draw()


def on_mouse_down(pos):
    global game_state, sound_on
    if button_start.collidepoint(pos):
        reset_game()
    elif button_sound.collidepoint(pos):
        sound_on = not sound_on
        music.set_volume(0.2 if sound_on else 0)
    elif button_exit.collidepoint(pos):
        quit()


pgzrun.go()
