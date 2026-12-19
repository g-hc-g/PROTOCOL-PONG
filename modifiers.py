import pygame, math, random, device_input, particle_entities
from sound_manager import *

import arcade_menu

ball_default_motion = True  # if false, ball will follow custom ability movement instead
ball_travelling = True
ball_visible = True
ball_setangle_p1 = True
ball_setangle_p2 = True
ball_trail = True

the_font = pygame.font.Font("fonts/SmallBoldPixel.ttf", 90)
the_font2 = pygame.font.Font("fonts/ThinPixel.ttf", 50)
the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 40)
the_font4 = pygame.font.Font("fonts/ThinPixel.ttf", 58)

ability_info_dict = {"BORDERLESS": [1,"bypass the borders", "BUFF"],
                         "STIM": [1,"increase paddle speed", "BUFF"],
                         "WIDE": [1,"increase paddle width", "BUFF"],
                         "FIST": [2,"increase ball speed", "MOD"],
                         "ATOM": [3,"shrink ball + increase ball speed", "MOD"],
                         "VIPER": [3,"ball moves forward in a wave pattern", "MOD"],
                         "CANNON": [3,"send the ball instantly through a laser", "MOD"],
                         "MAIL": [1,"block enemy vision with popup windows", "HACK"],
                         "TRIDENT": [3,"create a shockwave pushing the enemy paddle away", "MOD"],
                         "RELAY": [1,"place a portal for receiving/sending the ball", "BUFF"],
                         "HOLOGRAM": [2,"control a paddle hologram at the middle", "BUFF"],
                         "ICE": [1,"change enemy paddle movement", "HACK"],
                         # "TELEPORT": 1,
                         "CURSOR": [2,"control ball direction for a short period", "MOD"],
                         # "DECOY": 3,
                         "KATANA": [3,"slice ball into multiple shards", "MOD"],
                         "PETALS": [2,"grow a shield around the ball, disabling the enemy", "HACK"],
                         "REVOLVER": [3,"throw a coin to shoot the ball at, and ricochet", "MOD"],
                         "MALWARE": [2,"disable enemy with a 4-key passcode", "HACK"],
                         "MATRIX": [2,"form a laser matrix, disabling the enemy if hit", "HACK"],
                         #"STAR": 1,
                         }
tier_1_abilities = []
tier_2_abilities = []
tier_3_abilities = []
for a in ability_info_dict:
    if ability_info_dict[a][0] == 1:
        tier_1_abilities.append(a)
    elif ability_info_dict[a][0] == 2:
        tier_2_abilities.append(a)
    else:
        tier_3_abilities.append(a)




class Abilities:
    def __init__(self, player, channel):
        self.reset_initial_bounces()
        self.get_assets()
        self.viper_sin_shift = 90
        self.viper_sin_spd = random.randint(9, 12)
        self.cannon_timer = 0
        self.trident_timer = 0
        self.revolver_timer = 0  # change to integer timer that adds 1 every frame
        self.decoy_trail = particle_entities.Trail_System()
        self.do_decoy_trail = False
        self.channel = channel

        self.assets = {"fist": pygame.image.load("assets/game_ui/ability_art/fist.png").convert_alpha(),
                       "fist_impact": pygame.image.load("assets/game_ui/ability_art/fist_impact.png").convert_alpha(),
                       "trident": pygame.image.load("assets/game_ui/ability_art/trident.png").convert_alpha(),
                       "katana_shard": pygame.image.load("assets/game_ui/ability_art/katana_shard.png").convert_alpha(),
                       }

    def reset_initial_bounces(self):

        self.borderless_initial_bounces = None
        self.stim_initial_bounces = None
        self.wide_initial_bounces = None
        self.turbo_initial_bounces = None
        self.atom_initial_bounces = None
        self.viper_initial_bounces = None
        self.cannon_initial_bounces = None
        self.mail_initial_bounces = None
        self.trident_initial_bounces = None
        self.relay_initial_bounces = None
        self.hologram_initial_bounces = None
        self.ice_initial_bounces = None
        self.teleport_initial_bounces = None
        self.cursor_initial_bounces = None
        self.decoy_initial_bounces = None
        self.katana_initial_bounces = None
        self.kitsune_initial_bounces = None
        self.revolver_initial_bounces = None
        self.malware_initial_bounces = None
        self.matrix_initial_bounces = None
        self.star_initial_bounces = None

        self.stim_particles = []

        self.teleport_card_order = 0

        self.initial_bounces_dict = {"BORDERLESS!": self.borderless_initial_bounces,
                                     "STIM!": self.stim_initial_bounces,
                                     "WIDE!": self.wide_initial_bounces,
                                     "FIST!": self.turbo_initial_bounces,
                                     "ATOM!": self.atom_initial_bounces,
                                     "VIPER!": self.viper_initial_bounces,
                                     "CANNON!": self.cannon_initial_bounces,
                                     "MAIL!": self.mail_initial_bounces,
                                     "TRIDENT!": self.trident_initial_bounces,
                                     "RELAY!": self.relay_initial_bounces,
                                     "HOLOGRAM!": self.hologram_initial_bounces,
                                     "ICE!": self.ice_initial_bounces,
                                     "TELEPORT!": self.teleport_initial_bounces,
                                     "CURSOR!": self.cursor_initial_bounces,
                                     "DECOY!": self.decoy_initial_bounces,
                                     "KATANA!": self.katana_initial_bounces,
                                     "PETALS!": self.kitsune_initial_bounces,
                                     "REVOLVER!": self.revolver_initial_bounces,
                                     "MALWARE!": self.malware_initial_bounces,
                                     "MATRIX!": self.matrix_initial_bounces,
                                     "STAR!": self.star_initial_bounces,
                                     }

        self.turbo_visual_toggle = False

    def get_assets(self):  # remove and put in self.initial_bounces_dict
        self.popup1 = pygame.Surface((250, 150))
        self.popup2 = pygame.Surface((300, 100))
        self.popup3 = pygame.Surface((300, 100))
        self.popup1_rect = self.popup1.get_rect(center=(360, 480))

    def run_particles(self, current_time, screen, paddle):

        if self.stim_particles:
            for particle in self.stim_particles:
                if particle.remove_if_gone():
                    self.stim_particles.remove(particle)
                else:
                    particle.stim_trail(paddle, current_time)
                    particle.show(screen)

    def timer(self, current_bounces, initial_bounces, max_bounces):
        if initial_bounces is None:
            return False
        elif current_bounces - initial_bounces >= max_bounces:
            return False
        else:
            return True

    def free_ram_on_last_init(self, current_bounces, initial_bounces, max_bounces, ability_name, ability_system):
        if current_bounces - initial_bounces == max_bounces - 1:
            ability_system.free_ram(ability_info_dict[ability_name][0])
            ability_system.current_modifiers.remove(ability_name)
            if arcade_menu.mode_screen_current == 1:
                for i in range(len(ability_system.STORAGE_deck)):
                    if ability_system.STORAGE_deck[i] == f"{ability_name}!":
                        ability_system.STORAGE_deck[i] = ability_name

    def track_initial_bounces(self, paddle, ball):
        pass

    def ability_used(self, ability, paddle):
        if ability not in self.initial_bounces_dict:
            return False
        else:
            if self.initial_bounces_dict[ability] == paddle.current_bounces:
                return False
            else:
                return True

    def remove_used_from_deck(self, deck, paddle, ball, ball_direction):
        for a in deck:
            if deck[a] in self.initial_bounces_dict:
                if ball.direction == ball_direction:  # or self.initial_bounces_dict[deck[a]] != paddle.current_bounces:
                    deck[a] = None

    def cycle_spritesheet(self, screen, spritesheet, rect, current_frame, frame_count, paddle):
        if paddle.player == 1:
            screen.blit(self.assets[spritesheet], rect,
                        ((rect.width / frame_count) * int(current_frame), 0, rect.width / frame_count, rect.height))
        elif paddle.player == 2:
            screen.blit(pygame.transform.flip(self.assets[spritesheet], True, False),
                        (rect.x + rect.width * (frame_count - 1) / frame_count, rect.y), (
                            (rect.width / frame_count) * ((frame_count - 1) - int(current_frame)), 0,
                            rect.width / frame_count, rect.height))

    # Paddle Abilities
    def base_paddle_spd(self, ability_system, paddle):
        if not (ability_system.stim_state and ability_system.cannon_state and ability_system.ice_state):
            paddle.spd = 6

    def base_paddle_size(self, ability_system, paddle):
        if not ability_system.wide_state:
            paddle.size = paddle.base_size

    def base_paddle_bounds(self, ability_system, paddle):
        if not ability_system.borderless_state:
            if paddle.y < 0 + paddle.size / 2:
                paddle.y = 0 + paddle.size / 2
            if paddle.y > 720 - paddle.size / 2:
                paddle.y = 720 - paddle.size / 2

    def borderless(self, ability_system, paddle):
        ability_system.borderless_state = self.timer(paddle.current_bounces, self.borderless_initial_bounces, 4)
        if ability_system.borderless_state:
            if paddle.rect.bottom < 0:
                paddle.y = 720 + paddle.size / 2
            if paddle.rect.top > 720:
                paddle.y = 0 - paddle.size / 2

    def borderless_init(self, paddle, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.borderless_initial_bounces, 4, "BORDERLESS",
                                   ability_system)

    def stim(self, ability_system, paddle, current_time):
        ability_system.stim_state = self.timer(paddle.current_bounces, self.stim_initial_bounces, 2)
        if ability_system.stim_state:
            paddle.spd = 9
            self.stim_trail_timer += 1
            if current_time - self.stim_trail_timer >= 20:
                self.stim_trail_timer = pygame.time.get_ticks()
                self.stim_particles.append(
                    particle_entities.Rectangle_Particle(paddle.rect.width, paddle.rect.height, paddle.rect.center,
                                                         paddle.col, 150, 0, True))

    def stim_true_init(self):
        self.stim_trail_timer = pygame.time.get_ticks()

    def stim_init(self, paddle, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.stim_initial_bounces, 2, "STIM", ability_system)

    def wide(self, ability_system, paddle):
        ability_system.wide_state = self.timer(paddle.current_bounces, self.wide_initial_bounces, 4)
        if ability_system.wide_state:
            paddle.size = 90

    def wide_init(self, paddle, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.wide_initial_bounces, 4, "WIDE", ability_system)

    # Ball Abilities
    def turbo(self, ability_system, paddle, ball):
        ability_system.turbo_state = self.timer(paddle.current_bounces, self.turbo_initial_bounces, 3)
        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.turbo_initial_bounces, 4):

            if ball.direction == paddle.direction and paddle.current_bounces > self.turbo_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if self.turbo_flicker < 16:
                    self.turbo_flicker += 0.6

                if int(self.turbo_flicker) < 12:

                    if self.turbo_flicker > 3:
                        self.fist_frame = 1

                if self.fist_impact_frame < 3:
                    self.fist_impact_frame += 0.1

    def turbo_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.turbo_initial_bounces, 3, "FIST", ability_system)
        ball.spd *= 1.7
        ball.angle_influence *= 1.7
        self.turbo_flicker = 0

        self.fist_frame = 0
        self.fist_impact_frame = 0
        self.channel.play(fist_sfx)

    def turbo_visual(self, paddle, ball, surface):

        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.turbo_initial_bounces, 4):

            if paddle.player == 1:
                self.fist_rect = self.assets["fist"].get_rect(midleft=(paddle.rect.right, paddle.rect.centery))
                self.fist_impact_rect = self.assets["fist_impact"].get_rect(
                    midleft=(paddle.rect.right, paddle.rect.centery))
            if paddle.player == 2:
                self.fist_rect = self.assets["fist"].get_rect(midright=(paddle.rect.left, paddle.rect.centery))
                self.fist_impact_rect = self.assets["fist_impact"].get_rect(
                    midright=(paddle.rect.left, paddle.rect.centery))

            if ball.direction == paddle.direction and paddle.current_bounces > self.turbo_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if int(self.turbo_flicker) % 2 != 0:
                    self.cycle_spritesheet(surface, "fist", self.fist_rect, self.fist_frame, 2, paddle)

                if int(self.turbo_flicker) < 12:
                    self.cycle_spritesheet(surface, "fist", self.fist_rect, self.fist_frame, 2, paddle)

                self.cycle_spritesheet(surface, "fist_impact", self.fist_impact_rect, self.fist_impact_frame, 4, paddle)

    def atom(self, ability_system, paddle, ball):
        ability_system.atom_state = self.timer(paddle.current_bounces, self.atom_initial_bounces, 2)
        if ability_system.atom_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.atom_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                pass

    def atom_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.atom_initial_bounces, 2, "ATOM", ability_system)
        ball.size *= 0.5
        ball.spd *= 1.5
        ball.angle_influence *= 1.5
        self.channel.play(atom_sfx)

    def viper(self, ability_system, paddle, ball):
        ability_system.viper_state = self.timer(paddle.current_bounces, self.viper_initial_bounces, 3)
        if ability_system.viper_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.viper_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                self.viper_sin_shift += self.viper_sin_spd
                ball.y += math.sin(math.radians(self.viper_sin_shift)) * 15
                if self.viper_sin_shift > 360:
                    self.viper_sin_shift = 0
                if self.viper_sin_shift < 0:
                    self.viper_sin_shift = 360
                if ball.rect.top < 0:
                    ball.y = 0 + ball.size / 2
                if ball.rect.bottom > 720:
                    ball.y = 720 - ball.size / 2

    def viper_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.viper_initial_bounces, 2, "VIPER", ability_system)
        if self.timer(paddle.current_bounces, self.viper_initial_bounces, 2):
            self.viper_sin_shift = 90
            self.viper_sin_spd = random.randint(9, 12)
            x = random.randint(1, 2)
            if x == 1:
                self.viper_sin_spd * -1
            ball.spd = 9
            global ball_default_motion
            ball_default_motion = False
            self.channel.play(viper_sfx)

    def cannon(self, ability_system, enemy_ability_system, paddle, ball, current_time, enemy, enemy_abilities, screen):
        ability_system.cannon_state = self.timer(paddle.current_bounces, self.cannon_initial_bounces, 3)
        if ability_system.cannon_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.cannon_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if self.cannon_timer >= 42:
                    self.cannon_timer = 0
                    global ball_travelling
                    global ball_visible
                    global ball_trail
                    ball_travelling = True
                    ball_visible = True
                    ball_trail = True
                    self.channel.play(cannon_shoot_sfx)
                    if enemy.rect.top < paddle.rect.centery + ball.size / 2 and enemy.rect.bottom > paddle.rect.centery - ball.size / 2:
                        if enemy_ability_system.hologram_state:
                            ball.x, ball.y = (enemy_abilities.hologram_rect.centerx, paddle.rect.centery)
                        else:
                            ball.x, ball.y = (enemy.rect.centerx, paddle.rect.centery)
                    elif enemy_ability_system.relay_state:
                        if enemy_abilities.relay_rect.top < paddle.rect.centery + ball.size / 2 and enemy_abilities.relay_rect.bottom > paddle.rect.centery - ball.size / 2:
                            ball.x, ball.y = (enemy_abilities.relay_rect.centerx, paddle.rect.centery)
                    else:
                        if paddle.player == 1:
                            ball.x = 1060
                        else:
                            ball.x = -100
                else:
                    self.cannon_timer += 1
                    paddle.spd = 2

    def cannon_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.cannon_initial_bounces, 2, "CANNON", ability_system)
        if self.timer(paddle.current_bounces, self.cannon_initial_bounces, 2):
            global ball_default_motion
            global ball_travelling
            global ball_visible
            global ball_trail
            self.cannon_timer = 0
            ball_default_motion = False
            ball_travelling = False
            ball_visible = False
            ball_trail = False
            self.channel.play(cannon_charge_sfx)

    def cannon_visual(self, ability_system, paddle, ball, screen):
        ability_system.cannon_state = self.timer(paddle.current_bounces, self.cannon_initial_bounces, 3)
        if ability_system.cannon_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.cannon_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if self.cannon_timer >= 42:
                    pass
                else:
                    ray = pygame.surface.Surface((960, ball.size))
                    ray_size = (self.cannon_timer / 42) * ball.size
                    growing_ray = pygame.surface.Surface((960, ray_size))
                    ray.fill((255, 30, 30))
                    growing_ray.fill((255, 30, 30))
                    ray.set_alpha(70)
                    if paddle.player == 1:
                        ray_rect = ray.get_rect(midleft=(paddle.rect.right, paddle.rect.centery))
                        growing_ray_rect = growing_ray.get_rect(midleft=(paddle.rect.right, paddle.rect.centery))
                    else:
                        ray_rect = ray.get_rect(midright=(paddle.rect.left, paddle.rect.centery))
                        growing_ray_rect = growing_ray.get_rect(midright=(paddle.rect.left, paddle.rect.centery))
                    screen.blit(ray, ray_rect)
                    screen.blit(growing_ray, growing_ray_rect)
                    self.beam_rect = ray_rect
                    self.beam_opacity = 255
            elif paddle.current_bounces > self.cannon_initial_bounces:
                beam = pygame.surface.Surface((960, ball.size))
                beam.fill("white")
                beam.set_alpha(self.beam_opacity)
                screen.blit(beam, self.beam_rect)
                self.beam_opacity -= 10

    # Other Abilities
    def mail(self, ability_system, paddle, ball, screen):
        ability_system.mail_state = self.timer(paddle.current_bounces, self.mail_initial_bounces, 3)
        if ability_system.mail_state:

            if paddle.current_bounces > self.mail_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if ball.direction == paddle.direction:
                    self.popup1 = pygame.Surface((self.popup1_size))
                    self.popup1.fill("white")
                    self.popup1.set_alpha(self.popup1_alpha)
                    if self.popup1_size[1] < 250:
                        self.popup1_size[0] += 5
                        self.popup1_size[1] += 5
                    if self.popup1_alpha < 255:
                        self.popup1_alpha += 20
                        if self.popup1_alpha < 40:
                            self.channel.play(mail_1_sfx)
                    self.popup1_rect = self.popup1.get_rect(center=(self.popup1_center))
                    screen.blit(self.popup1, self.popup1_rect)

                    if paddle.direction == 1 and ball.rect.x > 480 or paddle.direction == -1 and ball.rect.x < 480:
                        self.popup2 = pygame.Surface((self.popup2_size))
                        self.popup2.fill("white")
                        self.popup2.set_alpha(self.popup2_alpha)
                        if self.popup2_size[1] < 250:
                            self.popup2_size[0] += 5
                            self.popup2_size[1] += 5
                        if self.popup2_alpha < 255:
                            self.popup2_alpha += 20
                            if self.popup2_alpha < 40:
                                self.channel.play(random.choice(mail_2_sfx))
                        self.popup2_rect = self.popup2.get_rect(center=(self.popup2_center))
                        screen.blit(self.popup2, self.popup2_rect)

    def mail_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.mail_initial_bounces, 2, "MAIL", ability_system)
        if self.timer(paddle.current_bounces, self.mail_initial_bounces, 3):
            self.popup1_size = [200, 200]
            self.popup2_size = [150, 200]
            self.popup3_size = [100, 200]
            self.popup1 = pygame.Surface((self.popup1_size))
            self.popup2 = pygame.Surface((self.popup2_size))
            self.popup3 = pygame.Surface((self.popup3_size))
            self.popup1_alpha = 0
            self.popup2_alpha = 0
            self.popup3_alpha = 0
            if paddle.player == 1:
                self.popup1_rect = self.popup1.get_rect(center=(random.randint(580, 860), random.randint(100, 620)))
                self.popup2_rect = self.popup1.get_rect(center=(random.randint(580, 860), random.randint(100, 620)))
                self.popup3_rect = self.popup1.get_rect(center=(random.randint(580, 860), random.randint(100, 620)))
            if paddle.player == 2:
                self.popup1_rect = self.popup1.get_rect(center=(random.randint(100, 380), random.randint(100, 620)))
                self.popup2_rect = self.popup1.get_rect(center=(random.randint(100, 380), random.randint(100, 620)))
                self.popup3_rect = self.popup1.get_rect(center=(random.randint(100, 380), random.randint(100, 620)))
            self.popup1_center = self.popup1_rect.center
            self.popup2_center = self.popup2_rect.center
            self.popup3_center = self.popup3_rect.center

    def mail_visual(self):
        pass

    def trident(self, ability_system, paddle, ball, current_time, enemy, screen):
        ability_system.trident_state = self.timer(paddle.current_bounces, self.trident_initial_bounces, 3)
        if ability_system.trident_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.trident_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                self.trident_timer += 1
                if self.trident_timer >= 24:
                    if self.trident_scatter:
                        # ball.hit_visual(paddle)
                        paddle.hit_visual()
                        self.channel.play(trident_shoot_sfx)
                        self.trident_scatter = False
                    global ball_travelling
                    global ball_visible
                    global ball_trail
                    ball_travelling = True
                    ball_visible = True
                    ball_trail = True
                    enemy.y += self.trident_influence
                    if self.trident_influence > 0:
                        self.trident_influence -= 2
                        if self.trident_influence < 0:
                            self.trident_influence = 0
                    if self.trident_influence < 0:
                        self.trident_influence += 2
                        if self.trident_influence > 0:
                            self.trident_influence = 0

                if self.trident_timer < 24:
                    ball.y = paddle.rect.centery
                    difference = int((enemy.rect.centery - paddle.rect.centery) * 0.02)
                    if difference > 0:
                        self.trident_influence = 13 - difference * 2
                        if self.trident_influence < 0:
                            self.trident_influence = 0
                    elif difference < 0:
                        self.trident_influence = -13 - difference * 2
                        if self.trident_influence > 0:
                            self.trident_influence = 0
                    else:
                        if enemy.rect.centery > paddle.rect.centery:
                            self.trident_influence = 13
                        elif enemy.rect.centery < paddle.rect.centery:
                            self.trident_influence = -13
                        else:
                            self.trident_influence = 0
                    self.trident_influence *= 3
                    # Shockwave animation
            elif paddle.current_bounces > self.trident_initial_bounces:
                pass

    def trident_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.trident_initial_bounces, 2, "TRIDENT", ability_system)
        if self.timer(paddle.current_bounces, self.trident_initial_bounces, 2):
            self.trident_scatter = True
            ball.spd *= 1.8
            global ball_default_motion
            global ball_travelling
            global ball_visible
            global ball_trail
            self.trident_timer = 0
            ball_default_motion = False
            ball_travelling = False
            ball_visible = False
            ball_trail = False
            self.channel.play(trident_summon_sfx)

    def trident_visual(self, ability_system, paddle, enemy, ball, current_time, surface):

        if ability_system.trident_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.trident_initial_bounces:

                if paddle.player == 1:
                    self.trident_rect = self.assets["trident"].get_rect(
                        midleft=(paddle.rect.right, paddle.rect.centery))
                if paddle.player == 2:
                    self.trident_rect = self.assets["trident"].get_rect(
                        midright=(paddle.rect.left, paddle.rect.centery))

                current_frame = int((self.trident_timer) / 2.4)
                if self.trident_timer < 24:
                    self.cycle_spritesheet(surface, "trident", self.trident_rect, current_frame, 10, paddle)

                    if current_frame == 0 or current_frame == 7:
                        offset = 35 * 4
                    elif current_frame == 1 or current_frame == 6:
                        offset = 37 * 4
                    elif 2 <= current_frame <= 5:
                        offset = 38 * 4
                    elif current_frame == 8:
                        offset = 22 * 4
                    elif current_frame == 9:
                        offset = 7 * 4
                    else:
                        offset = 1000

                    if paddle.player == 2:
                        offset = -abs(offset)
                    pygame.draw.circle(surface, enemy.col, (paddle.rect.centerx + offset, paddle.rect.centery),
                                       (ball.size / 2))

    def relay(self, ability_system, enemy_ability_system, paddle, ball, screen, controls, event):
        ability_system.relay_state = self.timer(paddle.current_bounces, self.relay_initial_bounces, 5)
        if ability_system.relay_state:
            screen.blit(self.relay_surface, self.relay_rect)
            if ball.rect.colliderect(self.relay_rect) and ball.direction != paddle.direction:
                ball.hit(paddle, ability_system, enemy_ability_system, self, controls, event, False)
                ball.y = paddle.rect.centery
                self.channel.play(relay_sfx)

    def relay_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.relay_initial_bounces, 5, "RELAY", ability_system)
        if ball.rect.top <= paddle.rect.bottom and ball.rect.bottom >= paddle.rect.top and ball.rect.colliderect(
                paddle.rect):
            ball.y = self.relay_rect.centery
            self.channel.play(relay_sfx)
        elif ball.rect.top <= self.relay_rect.bottom and ball.rect.bottom >= self.relay_rect.top:
            pass


    def relay_true_init(self, paddle, ball):
        self.relay_surface = pygame.surface.Surface((16, 60))
        self.relay_surface.fill(paddle.col)
        self.relay_surface.set_alpha(100)
        self.relay_rect = self.relay_surface.get_rect(center=paddle.rect.center)

    def relay_visual(self):
        pass

    def hologram(self, ability_system, enemy_ability_system, paddle, ball, screen, controls, event):
        ability_system.hologram_state = self.timer(paddle.current_bounces, self.hologram_initial_bounces, 3)
        if ability_system.hologram_state:
            self.hologram_surface = pygame.surface.Surface((16, paddle.size))
            self.hologram_surface.fill(paddle.col)
            self.hologram_surface.set_alpha(100)

            # MOVEMENT AND ACCELERATION SUVAT FORMULA#
            self.hologram_distance = paddle.rect.y - self.hologram_rect.y
            if self.hologram_distance > 0:
                if (0 - self.hologram_velocity ** 2) / (2 * (-0.3)) >= self.hologram_distance:  # if hologram in range of deceleration:
                    if self.hologram_velocity < 0:  #
                        self.hologram_acceleration = 0
                    else:
                        self.hologram_acceleration = -0.3
                else:
                    self.hologram_acceleration = 0.3
            elif self.hologram_distance < 0:
                if (0 - self.hologram_velocity ** 2) / (2 * 0.3) <= self.hologram_distance:
                    if self.hologram_velocity > 0:
                        self.hologram_acceleration = 0
                    else:
                        self.hologram_acceleration = 0.3
                else:
                    self.hologram_acceleration = -0.3
            else:
                self.hologram_acceleration = 0


            self.hologram_velocity += self.hologram_acceleration
            if self.hologram_velocity > 5:
                self.hologram_velocity = 5
            if self.hologram_velocity < -5:
                self.hologram_velocity = -5

            self.hologram_rect.y += self.hologram_velocity
            screen.blit(self.hologram_surface, self.hologram_rect)

            if ball.rect.colliderect(self.hologram_rect) and ball.direction != paddle.direction:
                ball.hit(paddle, ability_system, enemy_ability_system, self, controls, event, False)
                self.channel.play(hologram_hit_sfx)

    def hologram_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.hologram_initial_bounces, 3, "HOLOGRAM", ability_system)

    def hologram_true_init(self, paddle):
        self.hologram_surface = pygame.surface.Surface((16, paddle.size))
        if paddle.player == 1:
            self.hologram_rect = self.hologram_surface.get_rect(midleft=(480, paddle.rect.centery))
        else:
            self.hologram_rect = self.hologram_surface.get_rect(midright=(480, paddle.rect.centery))

        self.hologram_acceleration = 0
        self.hologram_velocity = 0

    def hologram_visual(self, ability_system, screen, paddle):
        if ability_system.hologram_state:
            pygame.draw.lines(screen, paddle.col, True, [self.hologram_rect.midtop, paddle.rect.center, self.hologram_rect.midbottom])


    def ice(self, ability_system, paddle, ball, controls, event, screen):
        ability_system.ice_state = self.timer(paddle.current_bounces, self.ice_initial_bounces, 3)
        if ability_system.ice_state and not paddle.stun:
            paddle.spd = 0
            if device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]], [controls.buttons["UP"]],
                                                                [1, -controls.deadzone], controls.controller_id):
                self.ice_slide -= 0.3
            if device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]],
                                                                [controls.buttons["DOWN"]],
                                                                [1, controls.deadzone], controls.controller_id):
                self.ice_slide += 0.3
            if self.ice_slide > 8:
                self.ice_slide = 8
            if self.ice_slide < -8:
                self.ice_slide = -8
            if paddle.rect.top <= 0:
                self.ice_slide = abs(self.ice_slide)
            if paddle.rect.bottom >= 720:
                self.ice_slide = -abs(self.ice_slide)
            paddle.y += self.ice_slide

    def ice_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.ice_initial_bounces, 3, "ICE", ability_system)

    def ice_true_init(self):
        self.ice_slide = 0

    def teleport(self, ability_system, paddle, ball, controls, event, screen):
        ability_system.teleport_state = self.timer(paddle.current_bounces, self.teleport_initial_bounces, 3)
        if ability_system.teleport_state:
            teleport_surface = pygame.surface.Surface((16, paddle.size))
            teleport_surface.fill(paddle.col)
            teleport_surface.set_alpha(100)
            self.teleport_sin += 6
            if self.teleport_sin > 360:
                self.teleport_sin = 0
            teleport_shift = math.sin(math.radians(self.teleport_sin)) * 330
            teleport_rect = teleport_surface.get_rect(center=(paddle.rect.centerx, 360 + teleport_shift))
            screen.blit(teleport_surface, teleport_rect)

            paddle.spd = 0
            if not device_input.device_manager.decide_holding_input(event, [controls.keys["SELECT"]],
                                                                    [controls.buttons["SELECT"]], None,
                                                                    controls.controller_id) and not device_input.device_manager.decide_holding_input(
                event, [controls.keys["ACTION"]], [controls.buttons["ACTION"]], None, controls.controller_id):
                self.teleport_down = False
            if device_input.device_manager.decide_holding_input(event, [controls.keys["SELECT"]],
                                                                [controls.buttons["SELECT"]], None,
                                                                controls.controller_id) and not self.teleport_down and ability_system.order == self.teleport_card_order \
                    or device_input.device_manager.decide_holding_input(event, [controls.keys["ACTION"]],
                                                                        [controls.buttons["ACTION"]], None,
                                                                        controls.controller_id) and not self.teleport_down:
                # if ability_system.order == self.teleport_card_order:
                self.teleport_down = True
                paddle.y = teleport_rect.centery

    def teleport_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.teleport_initial_bounces, 2, "TELEPORT", ability_system)
        if paddle.current_bounces - self.teleport_initial_bounces == 2:  # when ability finishes:
            ability_system.max_cards = 3
            self.teleport_card_order = 0

    def teleport_true_init(self):
        self.teleport_sin = 0
        self.teleport_down = False

    def cursor(self, ability_system, paddle, ball, controls, event, screen):
        ability_system.cursor_state = self.timer(paddle.current_bounces, self.cursor_initial_bounces, 3)
        if ability_system.cursor_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.cursor_initial_bounces:
                global ball_default_motion
                ball_default_motion = False
                if paddle.direction == 1 and ball.rect.x < 480 or paddle.direction == -1 and ball.rect.x > 480:
                    if self.cursor_influence > 0:
                        self.cursor_influence -= 0.4
                    if self.cursor_influence < 0:
                        self.cursor_influence += 0.4
                    if self.cursor_influence > 4:
                        self.cursor_influence = 4
                    if self.cursor_influence < -4:
                        self.cursor_influence = -4
                    if device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]],
                                                                        [controls.buttons["UP"]],
                                                                        [1, -controls.deadzone],
                                                                        controls.controller_id):
                        self.cursor_influence -= 0.7
                    if device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]],
                                                                        [controls.buttons["DOWN"]],
                                                                        [1, controls.deadzone],
                                                                        controls.controller_id):
                        self.cursor_influence += 0.7

                if ball.rect.top < 0:
                    ball.y = 0 + ball.size / 2
                if ball.rect.bottom > 720:
                    ball.y = 720 - ball.size / 2
                ball.y += self.cursor_influence

    def cursor_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.cursor_initial_bounces, 2, "CURSOR", ability_system)
        self.cursor_influence = 0

    def cursor_true_init(self):
        self.cursor_influence = 0

    def decoy(self, ability_system, paddle, ball, screen):
        ability_system.decoy_state = self.timer(paddle.current_bounces, self.decoy_initial_bounces, 3)
        if ability_system.decoy_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.decoy_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                self.decoy_rect.x += ball.spd * ball.direction
                global ball_default_motion
                if ball_default_motion == True:
                    self.decoy_rect.y += self.decoy_angle
                    if self.decoy_rect.bottom > 720:
                        self.decoy_angle = -abs(self.decoy_angle)
                    elif self.decoy_rect.top < 0:
                        self.decoy_angle = abs(self.decoy_angle)
                self.decoy_trail.show_trail(screen)
                if paddle.player == 1 and self.decoy_rect.centerx < 640 or paddle.player == 2 and self.decoy_rect.centerx > 320:
                    self.do_decoy_trail = True
                    pygame.draw.circle(screen, paddle.col, (self.decoy_rect.centerx, self.decoy_rect.centery),
                                       (ball.size / 2))  # BALL SURFACE
                else:
                    self.do_decoy_trail = False

    def decoy_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.decoy_initial_bounces, 2, "DECOY", ability_system)
        self.decoy_rect.center = ball.rect.center
        global ball_default_motion
        if ball_default_motion == True:
            self.decoy_angle = ball.angle
            while self.decoy_angle == ball.angle:
                x = random.randint(0, 1)
                if x == 0:
                    self.decoy_angle = random.randint(-ball.range, -2) * ball.angle_influence
                else:
                    self.decoy_angle = random.randint(2, ball.range) * ball.angle_influence

    def decoy_true_init(self, ball):
        self.decoy_rect = pygame.Rect(480, 360, ball.size * ball.boxprop, ball.size * ball.boxprop)

    def decoy_visual(self):
        pass

    def katana(self, ability_system, paddle, ball, current_time, enemy, screen, enemy_ability_system, enemy_abilities):
        ability_system.katana_state = self.timer(paddle.current_bounces, self.katana_initial_bounces, 4)
        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.katana_initial_bounces, 4):
            self.katana_visual()  # paddle, enemy, ball, current_time, screen
        if ability_system.katana_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.katana_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if self.katana_shards:
                    for x in self.katana_shards:
                        try:
                            hologram_collision = x.rect.colliderect(enemy_abilities.hologram_rect)
                        except AttributeError:
                            hologram_collision = False
                        if not x.rect.colliderect(enemy.rect) and not hologram_collision:
                            x.score(ball)
                            x.travel()
                            if x == self.katana_shards[-1]:

                                
                                x.highlight = True
                            x.show(screen)
                        else:
                            self.katana_shards.remove(x)
                            ball.hit_visual(enemy, "white")
                else:
                    ball.x, ball.y = enemy.rect.center
                    # ball.hit(enemy, enemy_ability_system, self)

    def katana_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.katana_initial_bounces, 3, "KATANA", ability_system)
        if self.timer(paddle.current_bounces, self.katana_initial_bounces, 3):
            global ball_default_motion
            global ball_travelling
            global ball_visible
            global ball_trail
            ball_default_motion = False
            ball_travelling = False
            ball_visible = False
            ball_trail = False
            self.katana_shards = []
            katana_y_speed = random.uniform(-0.75, 0.75)
            orientation = random.randint(1, 2)
            if orientation == 1:
                orientation = 1
            else:
                orientation = -1
            for x in range(6):
                self.katana_shards.append(Katana_Shard(x, katana_y_speed, orientation, paddle, ball, self))
                # create a shard
            self.channel.play(katana_sfx)

    def katana_true_init(self):
        pass

    def katana_visual(self):  # paddle, enemy, ball, current_time, surface
        pass

    def kitsune(self, ability_system, paddle, ball, current_time, enemy, screen, enemy_ability_system):
        ability_system.kitsune_state = self.timer(paddle.current_bounces, self.kitsune_initial_bounces, 4)
        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.kitsune_initial_bounces, 4):
            self.kitsune_visual()  # paddle, enemy, ball, current_time, screen
        if ability_system.kitsune_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.kitsune_initial_bounces:  # paddle needs to hit ball at least once to trigger ability effects
                if self.kitsune_wisps:
                    for x in self.kitsune_wisps:
                        x.travel(ball)
                        x.show(screen)
                        if x.rect.colliderect(enemy.rect) and not enemy.stun:
                            enemy.stun_self(500)

    def kitsune_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.kitsune_initial_bounces, 4, "PETALS", ability_system)
        self.kitsune_wisps = []
        base_angle = random.randint(0, 59)
        clockwise = random.randint(1, 2)
        for x in range(6):
            self.kitsune_wisps.append(Kitsune_Wisp(x, base_angle, clockwise, paddle, ball))
        self.channel.play(petals_sfx)

    def kitsune_true_init(self):
        pass

    def kitsune_visual(self):  # paddle, enemy, ball, current_time, surface
        pass

    def revolver(self, ability_system, paddle, ball, controls, event, screen, current_time):
        ability_system.revolver_state = self.timer(paddle.current_bounces, self.revolver_initial_bounces, 3)
        if ability_system.revolver_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.revolver_initial_bounces:
                self.revolver_timer += 1
                if self.revolver_timer >= 30:
                    global ball_travelling, ball_visible, ball_default_motion, ball_trail
                    ball_travelling = True
                    ball_visible = True
                    ball_default_motion = True
                    ball_trail = True

    def revolver_init(self, paddle, ball, controls, event, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.revolver_initial_bounces, 2, "REVOLVER", ability_system)
        if self.timer(paddle.current_bounces, self.revolver_initial_bounces, 2):
            if device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]], [controls.buttons["UP"]],
                                                                [1, -controls.deadzone],
                                                                controls.controller_id) and not device_input.device_manager.decide_holding_input(
                event, [controls.keys["DOWN"]], [controls.buttons["DOWN"]], [1, controls.deadzone],
                controls.controller_id):
                self.revolver_destination = [480 - 40 * paddle.direction, ball.rect.centery - 200]
            elif device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]],
                                                                  [controls.buttons["DOWN"]], [1, controls.deadzone],
                                                                  controls.controller_id) and not device_input.device_manager.decide_holding_input(
                event, [controls.keys["UP"]], [controls.buttons["UP"]], [1, -controls.deadzone],
                controls.controller_id):
                self.revolver_destination = [480 - 40 * paddle.direction, ball.rect.centery + 200]
            else:
                self.revolver_destination = [480 - 40 * paddle.direction, ball.rect.centery]
            if self.revolver_destination[1] >= 710:
                self.revolver_destination[1] = 710
            if self.revolver_destination[1] <= 10:
                self.revolver_destination[1] = 10
            global ball_travelling, ball_visible, ball_default_motion, ball_trail
            ball_travelling = False
            ball_visible = False
            ball_default_motion = False
            ball_trail = False
            self.revolver_timer = 0
            self.revolver_initial_pos = ball.rect.centerx, ball.rect.centery
            self.revolver_rect.center = self.revolver_initial_pos
            ball.x, ball.y = self.revolver_destination

            self.revolver_difference = [(self.revolver_destination[0] - self.revolver_initial_pos[0]),
                                        (self.revolver_destination[1] - self.revolver_initial_pos[1])]

            self.revolver_sin = 0
            self.revolver_beam_width = int(ball.size)

    def revolver_true_init(self):
        self.revolver_surf = pygame.Surface((30, 30))
        self.revolver_surf.fill("white")
        self.revolver_rect = self.revolver_surf.get_rect()

    def revolver_visual(self, ability_system, ball, paddle, screen):
        if ability_system.revolver_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.revolver_initial_bounces:
                if self.revolver_timer < 30:
                    # use self.revolver_initial_pos + self.revolver_difference to calc coin travel
                    if self.revolver_sin < 90:
                        self.revolver_sin += 2.5
                    self.revolver_rect.center = (self.revolver_initial_pos[0] + self.revolver_difference[0] * math.sin(
                        math.radians(self.revolver_sin)),
                                                 self.revolver_initial_pos[1] + self.revolver_difference[1] * math.sin(
                                                     math.radians(self.revolver_sin)))
                    screen.blit(self.revolver_surf, self.revolver_rect)
                    self.revolver_paddle_pos = paddle.rect.center
                    self.revolver_scatter = True
                elif self.revolver_timer >= 30:
                    if self.revolver_scatter:
                        ball.hit_visual(paddle, paddle.col)
                        self.revolver_scatter = False
                    if self.revolver_beam_width > 0:
                        self.revolver_beam_width -= 2
                    pygame.draw.line(screen, paddle.col, self.revolver_paddle_pos, self.revolver_destination,
                                     self.revolver_beam_width)

    def malware(self, ability_system, paddle, enemy, ball, controls, event, screen, current_time):
        ability_system.malware_state = self.timer(paddle.current_bounces, self.malware_initial_bounces, 3)
        if ability_system.malware_state:
            if paddle.current_bounces > self.malware_initial_bounces:
                if self.malware_inflicted:

                    if device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]],
                                                                        [controls.buttons["UP"]], None,
                                                                        controls.controller_id) and not self.malware_up_pressed:
                        if self.malware_code[self.malware_current_digit] == "UP":
                            if self.malware_current_digit < 3:
                                self.malware_current_digit += 1
                            else:
                                self.malware_inflicted = False
                                paddle.frozen = False
                            self.malware_up_pressed = True
                        else:
                            self.malware_current_digit = 0
                            self.malware_up_pressed = True
                    if device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]],
                                                                        [controls.buttons["DOWN"]], None,
                                                                        controls.controller_id) and not self.malware_down_pressed:
                        if self.malware_code[self.malware_current_digit] == "DOWN":
                            if self.malware_current_digit < 3:
                                self.malware_current_digit += 1
                            else:
                                self.malware_inflicted = False
                                paddle.frozen = False
                            self.malware_down_pressed = True
                        else:
                            self.malware_current_digit = 0
                            self.malware_down_pressed = True
                    if device_input.device_manager.decide_holding_input(event, [controls.keys["LEFT"]],
                                                                        [controls.buttons["LEFT"]], None,
                                                                        controls.controller_id) and not self.malware_left_pressed:
                        if self.malware_code[self.malware_current_digit] == "LEFT":
                            if self.malware_current_digit < 3:
                                self.malware_current_digit += 1
                            else:
                                self.malware_inflicted = False
                                paddle.frozen = False
                            self.malware_left_pressed = True
                        else:
                            self.malware_current_digit = 0
                            self.malware_left_pressed = True
                    if device_input.device_manager.decide_holding_input(event, [controls.keys["RIGHT"]],
                                                                        [controls.buttons["RIGHT"]], None,
                                                                        controls.controller_id) and not self.malware_right_pressed:
                        if self.malware_code[self.malware_current_digit] == "RIGHT":
                            if self.malware_current_digit < 3:
                                self.malware_current_digit += 1
                            else:
                                self.malware_inflicted = False
                                paddle.frozen = False
                            self.malware_right_pressed = True
                        else:
                            self.malware_current_digit = 0
                            self.malware_right_pressed = True

                    if not device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]],
                                                                            [controls.buttons["UP"]], None,
                                                                            controls.controller_id) and self.malware_up_pressed:
                        self.malware_up_pressed = False
                    if not device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]],
                                                                            [controls.buttons["DOWN"]], None,
                                                                            controls.controller_id) and self.malware_down_pressed:
                        self.malware_down_pressed = False
                    if not device_input.device_manager.decide_holding_input(event, [controls.keys["LEFT"]],
                                                                            [controls.buttons["LEFT"]], None,
                                                                            controls.controller_id) and self.malware_left_pressed:
                        self.malware_left_pressed = False
                    if not device_input.device_manager.decide_holding_input(event, [controls.keys["RIGHT"]],
                                                                            [controls.buttons["RIGHT"]], None,
                                                                            controls.controller_id) and self.malware_right_pressed:
                        self.malware_right_pressed = False

    def malware_init(self, paddle, enemy, ball, controls, event, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.malware_initial_bounces, 2, "MALWARE", ability_system)
        if self.timer(paddle.current_bounces, self.malware_initial_bounces, 2):
            self.malware_up_pressed = True
            self.malware_down_pressed = True
            self.malware_left_pressed = True
            self.malware_right_pressed = True
            self.malware_digits = ["UP", "DOWN", "LEFT", "RIGHT"]
            self.malware_code = []
            for i in range(4):
                self.malware_code.append(self.malware_digits[random.randint(0, 3)])
            self.malware_current_digit = 0
            self.malware_inflicted = True
            paddle.frozen = True

    def malware_true_init(self):
        pass

    def malware_visual(self, ability_system, ball, paddle, enemy,
                       screen):  # NOTE: create a growing window border around the passcode digits
        if ability_system.malware_state:
            try:
                if self.malware_inflicted and paddle.current_bounces > self.malware_initial_bounces:
                    malware_digit_1 = the_font4.render(self.malware_code[0][0], False, self.malware_validate_digit(0))
                    malware_digit_2 = the_font4.render(self.malware_code[1][0], False, self.malware_validate_digit(1))
                    malware_digit_3 = the_font4.render(self.malware_code[2][0], False, self.malware_validate_digit(2))
                    malware_digit_4 = the_font4.render(self.malware_code[3][0], False, self.malware_validate_digit(3))

                    malware_overlay_surf = pygame.Surface((480, 720))
                    malware_overlay_surf.fill("black")
                    malware_overlay_surf.set_alpha(200)
                    if paddle.player == 1:
                        malware_overlay_rect = malware_overlay_surf.get_rect(topleft=(0, 0))
                        malware_digit_1_rect = malware_digit_1.get_rect(center=(195, 360))
                        malware_digit_2_rect = malware_digit_2.get_rect(center=(225, 360))
                        malware_digit_3_rect = malware_digit_3.get_rect(center=(255, 360))
                        malware_digit_4_rect = malware_digit_4.get_rect(center=(285, 360))
                        malware_cursor_rect = pygame.Rect(176 + self.malware_current_digit * 30, 348, 35, 35)
                    else:
                        malware_overlay_rect = malware_overlay_surf.get_rect(topright=(960, 0))
                        malware_digit_1_rect = malware_digit_1.get_rect(center=(675, 360))
                        malware_digit_2_rect = malware_digit_2.get_rect(center=(705, 360))
                        malware_digit_3_rect = malware_digit_3.get_rect(center=(735, 360))
                        malware_digit_4_rect = malware_digit_4.get_rect(center=(765, 360))
                        malware_cursor_rect = pygame.Rect(656 + self.malware_current_digit * 30, 348, 35, 35)
                    screen.blit(malware_overlay_surf, malware_overlay_rect)
                    screen.blit(malware_digit_1, malware_digit_1_rect)
                    screen.blit(malware_digit_2, malware_digit_2_rect)
                    screen.blit(malware_digit_3, malware_digit_3_rect)
                    screen.blit(malware_digit_4, malware_digit_4_rect)

                    pygame.draw.rect(screen, "white", malware_cursor_rect, 2)
            except:
                pass
            if ball.direction == enemy.direction and self.timer(paddle.current_bounces, self.malware_initial_bounces,
                                                                2):
                pygame.draw.rect(screen, (255, 30, 30), (ball.rect.centerx - 25, ball.rect.centery - 25, 50, 50), 2)
                malware_ball_label = the_font3.render(self.malware_glitch_text(), False, (255, 30, 30))
                malware_ball_label_rect = malware_ball_label.get_rect(
                    center=(ball.rect.centerx, ball.rect.centery - 50))
                screen.blit(malware_ball_label, malware_ball_label_rect)

    def malware_validate_digit(self, index):
        if index < self.malware_current_digit:
            return ("green")
        else:
            return ("white")

    def malware_glitch_text(self):
        result = ""
        text = ["B", "A", "L", "L"]
        symbols = ["$", "!", "@", "*", "?", "%"]
        text[random.randint(0, 3)] = symbols[random.randint(0, len(symbols) - 1)]
        for l in text:
            result += l
        result += ".exe"
        return result

    def matrix(self, ability_system, paddle, ball, current_time, enemy, screen, enemy_ability_system):
        ability_system.matrix_state = self.timer(paddle.current_bounces, self.matrix_initial_bounces, 4)
        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.matrix_initial_bounces, 4):
            self.matrix_visual()  # paddle, enemy, ball, current_time, screen\
        if ability_system.matrix_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.matrix_initial_bounces:
                for b in self.matrix_beams:
                    b[0].set_alpha(self.matrix_opacity)
                self.matrix_countdown += 1
                if self.matrix_countdown >= 70:
                    if self.matrix_flash:
                        self.matrix_flash = False
                        self.matrix_opacity = 255
                    if self.matrix_opacity > 0:
                        self.matrix_opacity -= 5
                    for b in self.matrix_beams:
                        b[0].fill("white")
                if 72 > self.matrix_countdown >= 70:
                    for b in self.matrix_beams:
                        if b[1].colliderect(enemy.rect) and not enemy.stun:
                            enemy.stun_self(500)
                for b in self.matrix_beams:
                    screen.blit(b[0], b[1])

    def matrix_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.matrix_initial_bounces, 3, "MATRIX", ability_system)
        self.matrix_countdown = 0
        self.matrix_opacity = 100
        self.matrix_flash = True
        # self.matrix_beam1 = pygame.Surface((2000, 10))
        # self.matrix_beam1.fill(paddle.col)
        # self.matrix_beam1_rect = self.matrix_beam1.get_rect(center=ball.rect.center)

        self.matrix_beams = []
        for i in range(15):
            x = []
            beam = pygame.Surface((2000, 10))
            beam.fill(paddle.col)
            x.append(beam)
            rect = beam.get_rect(center = (480, ball.rect.centery - 770 + i*110))
            x.append(rect)
            self.matrix_beams.append(x)


    def matrix_true_init(self):
        self.matrix_countdown = 0

    def matrix_visual(self):  # paddle, enemy, ball, current_time, surface
        pass


    def star(self, ability_system, paddle, ball, current_time, enemy, screen, enemy_ability_system):
        ability_system.star_state = self.timer(paddle.current_bounces, self.star_initial_bounces, 4)
        if ball.direction == paddle.direction and self.timer(paddle.current_bounces, self.star_initial_bounces, 4):
            self.star_visual()  # paddle, enemy, ball, current_time, screen\
        if ability_system.star_state:
            if ball.direction == paddle.direction and paddle.current_bounces > self.star_initial_bounces:
                angle_limit = 360/self.star_beam_count
                if self.star_clockwise == 0:
                    if self.star_angle <= 0:
                        self.star_angle = angle_limit
                    else:
                        self.star_angle -= 2
                else:
                    if self.star_angle >= angle_limit:
                        self.star_angle = 0
                    else:
                        self.star_angle += 2
                if (ball.rect.centerx >= 480 and paddle.player == 1) or (ball.rect.centerx <= 480 and paddle.player == 2):
                    if self.star_flash:
                        self.star_flash = False
                        self.star_opacity = 255
                    if self.star_opacity > 0:
                        self.star_opacity -= 5
                    for b in self.star_beams:
                        b[0].fill("white")
                for b in range(len(self.star_beams)):
                    beam = pygame.transform.rotate(self.star_beams[b][0], self.star_angle - (b+1)*angle_limit)
                    self.star_beams[b][1] = beam.get_rect(center=(ball.rect.center))
                    screen.blit(beam, self.star_beams[b][1])
                if (491 >= ball.rect.centerx >= 480 and paddle.player == 1) or (469 <= ball.rect.centerx <= 480 and paddle.player == 2):
                    for b in self.star_beams:
                        if b[1].colliderect(enemy.rect) and not enemy.stun:
                            enemy.stun_self(1000)

    def star_init(self, paddle, ball, ability_system):
        self.free_ram_on_last_init(paddle.current_bounces, self.star_initial_bounces, 3, "STAR", ability_system)
        self.star_opacity = 100
        self.star_flash = True
        self.star_beam_count = 2
        self.star_angle = random.randint(0, (360/self.star_beam_count) - 1)
        self.star_clockwise = random.randint(0,1)
        # self.matrix_beam1 = pygame.Surface((2000, 10))
        # self.matrix_beam1.fill(paddle.col)
        # self.matrix_beam1_rect = self.matrix_beam1.get_rect(center=ball.rect.center)

        self.star_beams = []
        for i in range(self.star_beam_count):
            x = []
            orig_beam = pygame.Surface((2000, 10))
            orig_beam.set_colorkey("BLACK")
            orig_beam.fill(paddle.col)
            x.append(orig_beam)
            beam = orig_beam.copy()
            beam.set_colorkey("BLACK")
            rect = beam.get_rect(center = (ball.rect.center))
            x.append(rect)
            self.star_beams.append(x)


    def star_true_init(self):
        pass

    def star_visual(self):  # paddle, enemy, ball, current_time, surface
        pass


class Katana_Shard:
    def __init__(self, order, y_speed, orientation, paddle, ball, abilities):
        self.order = order
        magnitude = 0.24
        self.x_speed = (6+self.order*0.2) * paddle.direction
        self.y_speed = (y_speed * 4 - order * magnitude) * orientation
        self.paddle = paddle
        self.highlight = False

        self.surface = abilities.assets["katana_shard"]
        # self.surface.fill(paddle.col)
        self.rect = self.surface.get_rect(center=(ball.rect.x, ball.rect.y))

        self.x_pos = self.rect.x
        self.y_pos = self.rect.y

    def show(self, screen):
        if self.highlight:
            self.surface.fill("white")
        else:
            self.surface.fill(self.paddle.col)
        angle = math.degrees(math.atan2(self.x_speed, self.y_speed))
        self.image = pygame.transform.rotate(self.surface, angle)
        screen.blit(self.image, self.rect)

    def travel(self):
        if self.rect.top < 0:
            self.y_speed = abs(self.y_speed)
        if self.rect.bottom > 720:
            self.y_speed = -abs(self.y_speed)
        self.x_pos += self.x_speed
        self.y_pos += self.y_speed
        self.rect.x = self.x_pos
        self.rect.y = self.y_pos

    def score(self, ball):
        if self.rect.left > 960 or self.rect.right < 0:
            global ball_travelling
            ball_travelling = True
            if self.rect.left > 960:
                ball.x = 1060
            elif self.rect.right < 0:
                ball.x = -100

    def __del__(self):
        pass


class Kitsune_Wisp:
    def __init__(self, order, base_angle, clockwise, paddle, ball):
        self.order = order
        self.angle = base_angle + 60 * order
        self.distance = 0
        self.max_distance = 120
        self.sin_shift = 0
        self.x_offset = math.sin(math.radians(self.angle)) * self.distance
        self.y_offset = math.cos(math.radians(self.angle)) * self.distance
        if clockwise == 1:
            self.clockwise = 1
        else:
            self.clockwise = -1

        self.surface = pygame.surface.Surface((10, 10))
        self.surface.fill(paddle.col)
        self.rect = self.surface.get_rect(center=(ball.rect.x + self.x_offset, ball.rect.y + self.y_offset))

    def travel(self, ball):
        self.angle += self.clockwise * 1
        if self.angle > 360:
            self.angle = 1
        if self.angle < 0:
            self.angle = 359
        if self.sin_shift < 90:
            self.sin_shift += 2
        self.distance = self.max_distance * math.sin(math.radians(self.sin_shift))
        self.x_offset = math.sin(math.radians(self.angle)) * self.distance
        self.y_offset = math.cos(math.radians(self.angle)) * self.distance

        self.rect.x = ball.rect.x + self.x_offset
        self.rect.y = ball.rect.y - self.y_offset

    def show(self, screen):
        screen.blit(self.surface, self.rect)


p1_abilities = Abilities(1, P1_SFX_Channel)
p2_abilities = Abilities(2, P2_SFX_Channel)
