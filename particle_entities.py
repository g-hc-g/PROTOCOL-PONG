import pygame, random, math

pygame.init()


class Trail_System:
    def __init__(self):
        self.entities = []

    def trail(self, surface):
        if self.entities:
            self.kill()
            for entity in self.entities:
                #  SHRINK
                entity[1] -= 0.8
    def show_trail(self, surface):
        if self.entities:
            for entity in self.entities:
            #  DRAW
                pygame.draw.circle(surface, entity[2], entity[0], int(entity[1]))

    def circle(self, x, y, rad, direction, random_velocity, random_y, max_y):
        self.x = x
        self.y = y
        self.rad = rad
        self.direction = direction
        self.random_velocity = random_velocity
        self.random_y = random_y
        self.max_y = max_y
        self.col = (255,255,255)
        circle_particle = [[self.x, self.y], self.rad, self.col, self.direction]
        self.entities.append(circle_particle)


    def kill(self):
        entity_purg = [entity for entity in self.entities if entity[1] > 0]  # particles greater than radius 0 only
        # exist in entity_purg
        self.entities = entity_purg  # entities list is now transported to purg list

TRAIL_EVENT = pygame.USEREVENT
pygame.time.set_timer(TRAIL_EVENT, 10)

class Rectangle_Particle:
    def __init__(self, width, height, initial_pos, col, opacity, delay, hold_pos_in_delay):
        self.width = width
        self.height = height
        self.col = col
        self.opacity = opacity
        self.surface = pygame.surface.Surface((self.width, self.height))
        self.rect = self.surface.get_rect(center = initial_pos)
        self.centerx_pos = self.rect.centerx
        self.centery_pos = self.rect.centery
        self.delay = delay
        self.do_effect = False
        self.delay_timer = pygame.time.get_ticks()
        self.hold_pos_in_delay = hold_pos_in_delay

        self.sin_shift = 0

    def state(self, current_time, initial_pos):  # runs constantly in every particle effect
        self.rect.centerx = self.centerx_pos
        self.rect.centery = self.centery_pos
        if self.width < 0:
            self.width = 0
        self.rect.width = self.width
        if self.height < 0:
            self.height = 0
        self.rect.height = self.height
        self.surface = pygame.surface.Surface((self.width, self.height))
        self.surface.fill(self.col)
        self.surface.set_alpha(self.opacity)
        if current_time is not None:
            if current_time - self.delay_timer >= self.delay and not self.do_effect:
                self.do_effect = True
        else:
            self.do_effect = True

        if not self.do_effect and self.hold_pos_in_delay:
            self.rect = self.surface.get_rect(center=initial_pos)
            self.centerx_pos = self.rect.centerx
            self.centery_pos = self.rect.centery


    def show(self, screen):
        if self.do_effect:
            screen.blit(self.surface, self.rect)

    def remove_if_gone(self): # runs constantly in every particle effect, and a checker for when to remove a particle from a list
        if self.opacity <= 0 or self.width <= 0 or self.height <= 0 or self.rect.top > 720 or self.rect.bottom < 0 or self.rect.left > 960 or self.rect.right < 0:
            return True
        else:
            return False

    def paddle_bounce(self, paddle, current_time):
        if not self.remove_if_gone() and self.do_effect:
            if self.sin_shift < 90:
                self.sin_shift += 4
            if self.sin_shift > 90:
                self.sin_shift = 90

            if paddle.player == 1:
                self.centerx_pos = paddle.rect.centerx + math.sin(math.radians(self.sin_shift)) * 150
                pass
            else:
                self.centerx_pos = paddle.rect.centerx - math.sin(math.radians(self.sin_shift)) * 150
                pass
            self.opacity -= 10
            self.centery_pos = paddle.rect.centery

            self.width -= 1

        self.state(current_time, paddle.rect.center)

    def stim_trail(self, paddle, current_time):
        if not self.remove_if_gone() and self.do_effect:
            self.opacity -= 10
            self.width -= 1
            self.height -= 1
        self.state(current_time, paddle.rect.center)

class Circle_Particle:
    def __init__(self, radius, initial_pos, col, opacity, delay, hold_pos_in_delay, direction):
        self.radius = radius
        self.col = col
        self.opacity = opacity
        self.rect = pygame.Rect(0, 0, self.radius, self.radius)
        self.rect.center = initial_pos
        self.initial_centerx_pos, self.initial_centery_pos = self.rect.center
        self.centerx_pos, self.centery_pos = self.rect.center
        self.delay = delay
        self.do_effect = False
        self.delay_timer = pygame.time.get_ticks()
        self.hold_pos_in_delay = hold_pos_in_delay
        self.direction = direction
        self.angle = random.randint(10, 170)
        self.distance = random.randint(160, 200)

        self.sin_shift = 0

    def state(self, current_time, initial_pos):  # runs constantly in every particle effect
        self.rect.centerx = self.centerx_pos
        self.rect.centery = self.centery_pos
        if self.radius < 0:
            self.radius = 0
        self.rect.width = self.radius
        self.rect.height = self.radius
        if current_time is not None:
            if current_time - self.delay_timer >= self.delay and not self.do_effect:
                self.do_effect = True
        else:
            self.do_effect = True
        if not self.do_effect and self.hold_pos_in_delay:
            self.rect.center = initial_pos
            self.centerx_pos = self.rect.centerx
            self.centery_pos = self.rect.centery

    def show(self, screen):

        if self.do_effect:

            pygame.draw.circle(screen, self.col, self.rect.center, self.rect.width)

    def remove_if_gone(self): # runs constantly in every particle effect, and a checker for when to remove a particle from a list
        if self.opacity <= 0 or self.radius <= 0 or self.rect.top > 720 or self.rect.bottom < 0 or self.rect.left > 960 or self.rect.right < 0:
            return True
        else:
            return False

    def ball_bounce(self, ball):
        if not self.remove_if_gone() and self.do_effect:
            if self.sin_shift < 90:
                self.sin_shift += 4
            if self.sin_shift > 90:
                self.sin_shift = 90

            self.centerx_pos = self.initial_centerx_pos + math.sin(math.radians(self.angle)) * math.sin(math.radians(self.sin_shift)) * self.distance * self.direction
            self.centery_pos = self.initial_centery_pos + math.cos(math.radians(self.angle)) * math.sin(math.radians(self.sin_shift)) * self.distance
            self.radius -= 0.4
        self.state(None, ball.rect.center)







