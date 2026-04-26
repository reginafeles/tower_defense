from pygame import *

init()

window = display.set_mode((800, 600))
window.fill((0, 255, 0))
clock = time.Clock()


roads = [
    Rect(0, 260, 220, 80),
    Rect(160, 120, 80, 180),
    Rect(200, 80, 340, 80),
    Rect(460, 120, 80, 340),
    Rect(500, 380, 390, 80)
]

path = [
    (0, 300),
    (180, 300),
    (200, 120),
    (500, 120),
    (500, 420),
    (850, 420)
]


class Enemy(sprite.Sprite):
    def __init__(self):
        sprite.Sprite.__init__(self)
        self.image = image.load('')
        # self.image.fill((200, 60, 6))
        self.rect = self.image.get_rect()
        self.path = path
        self.pos = Vector2(self.path[0])
        self.rect.center = self.pos
        self.target = 1
        self.speed = 2
        self.hp = 50
        self.max_hp = 50
        self.reward = 25

    def draw_hp(self):
        width = 30
        height = 5

        draw.rect(window, (255, 0, 0), (self.rect.x, self.rect.y, width, height))
        hp_width = width * (self.hp/self.max_hp)
        draw.rect(window, (0, 255, 0), (self.rect.x, self.rect.y, hp_width, height))

    def update(self):
        global lives
        if self.target >= len(self.path):
            lives -= 1
            self.kill()
            return

        target = Vector2(self.path[self.target])
        direction = target - self.pos
        if direction.length() < self.speed:
            self.pos = target
            self.target += 1
        else:
            direction = direction.normalize()
            self.pos += direction * self.speed
        self.rect.center = self.pos

class Tower(sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = Surface((40, 40))
        self.image.fill((70, 120, 220))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.range = 150
        self.cooldown = 500
        self.last_shot = 0

    def draw_range(self):
        draw.circle(window, (255, 0, 0), self.rect.center, self.range, 2)

    def find_target(self, enemies):
        for enemy in enemies:
            dist = Vector2(enemy.rect.center).distance_to(self.rect.center)
            if dist <= self.range:
                return enemy
        return None

    def update(self):
        target = self.find_target(enemies)
        now = time.get_ticks()
        if target and now - self.last_shot > self.cooldown:
            bullet = Bullet(self.rect.center, target)
            bullets.add(bullet)
            self.last_shot = now

class Bullet(sprite.Sprite):
    def __init__(self, pos, target):
        super().__init__()
        self.image = Surface((10, 10))
        self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect(center=pos)
        self.pos = Vector2(pos)
        self.target = target
        self.speed = 6
        self.damage = 20

    def update(self):

        global money
        if not self.target and not self.target.alive():
            self.kill()
            return
        target_pos = Vector2(self.target.rect.center)
        direction = target_pos - self.pos
        if direction.length() < self.speed:
            self.target.hp -= self.damage
            if self.target.hp <= 0:
                money += self.target.reward
                self.target.kill()
            self.kill()
        else:
            direction = direction.normalize()
            self.pos += direction * self.speed
            self.rect.center = self.pos

def can_build(x, y):
    tower = Rect(0, 0, 40, 40)
    tower.center = (x, y)

    for road in roads:
        if tower.colliderect(road):
            return False
    return True

enemies = sprite.Group()
towers = sprite.Group()
bullets = sprite.Group()

font1 = font.SysFont('Arial', 30)
spawn_timer = 0
money = 200
cost = 50
lives = 10

waves = 1
enemies_spawn = 5
spawned = 0
last_spawned = 0

game = True
game_state = "game"
while game:
    for e in event.get():
        if e.type == QUIT:
            game = False
        if game_state == "game":
            if e.type == MOUSEBUTTONDOWN and e.button == 1:
                x, y = e.pos
                if can_build(x, y) and money >= cost:
                    tower = Tower(x, y)
                    towers.add(tower)
                    money -= cost

    window.fill((0, 255, 0))

    if game_state == "game":
        now = time.get_ticks()
        if spawned < enemies_spawn and now - last_spawned > 1000:
            enemy = Enemy()
            enemies.add(enemy)
            spawned += 1
            last_spawned = now
        if spawned == enemies_spawn and len(enemies) == 0:
            waves += 1
            spawned = 0
            enemies_spawn += 5

        towers.update()
        bullets.update()
        enemies.update()

        if lives <=0:
            game_state = "gameover"

    for road in roads:
        draw.rect(window, (180, 160, 120), road)

    for point in path:
        draw.circle(window, (0, 0,0), point, 5)

    for tower in towers:
        tower.draw_range()

    for enemy in enemies:
        enemy.draw_hp()

    enemies.draw(window)
    towers.draw(window)
    bullets.draw(window)

    money_txt = font1.render(str(money), True, (0, 0, 0))
    lives_txt = font1.render(str(lives), True, (0, 0, 0))
    waves_txt = font1.render(str(waves), True, (0, 0, 0))
    window.blit(money_txt, (10, 10))
    window.blit(lives_txt, (100, 10))
    window.blit(waves_txt, (150, 10))

    if game_state == "gameover":
        over_txt = font1.render("GAME OVER", True, (0, 0, 0))
        restart_txt = font1.render("RESTART - press R", True, (0, 0, 0))
        window.blit(over_txt, (220, 220))
        window.blit(restart_txt, (270, 300))

    display.update()
    clock.tick(60)