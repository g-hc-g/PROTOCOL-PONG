
import sys, pygame, random, math, particle_entities, main_menu, game_interface, settings_interface, device_input, \
    modifiers
from pygame import gfxdraw

import account_menu
import arcade_menu
import story_menu
from sound_manager import *

import pickle, neat, os

import database_client

from datetime import datetime


def get_surface(s):
    global screen
    screen = s


def get_event(e):
    global event
    event = e


def get_engine(e):
    global engine
    engine = e

def generate_score():
    if p1.hits > 110:
        hits = 110
    else:
        hits = p1.hits
    score = p1.score*100 + 10*(110-hits)
    database_client.consider_new_score(account_menu.current_account_id, game_interface.characters[story_menu.current_boss][3], p1_ability_system.true_STORAGE_deck, score, datetime.now().strftime("%d-%m-%Y"))

arcade_menu.get_settings_interface(settings_interface)
arcade_menu.get_mods(modifiers.ability_info_dict)

# A BUNCH OF FONTS FOR class GameUI
the_font = pygame.font.Font("fonts/SmallBoldPixel.ttf", 90)
the_font2 = pygame.font.Font("fonts/ThinPixel.ttf", 50)
the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 48)
the_font4 = pygame.font.Font("fonts/ThinPixel.ttf", 58)


# A BUNCH OF CLASSES
class Ball(pygame.sprite.Sprite):
    def __init__(self, x, y, size):
        pygame.sprite.Sprite.__init__(self)
        self.x = x
        self.y = y
        self.base_size = size
        self.size = self.base_size
        self.base_spd = 6
        self.spd = self.base_spd
        self.range = 8
        self.angle_influence = 1
        self.scoring_damage = 1
        self.direction = random.randint(1, 2)
        if self.direction == 1:
            self.direction = 1
            self.col = p1.col
        else:
            self.direction = -1
            self.col = p2.col
        self.angle = random.randint(-3, 3)
        self.boxprop = 0.85  # HIT BOX PROPORTION TO VISUAL SIZE OF BALL
        self.image = pygame.Surface((self.size * self.boxprop, self.size * self.boxprop))  # SURFACE OF TRUE HITBOX
        self.image.fill("white")
        self.rect = pygame.Rect(0, 0, self.size * self.boxprop, self.size * self.boxprop)
        self.rect.center = (self.x, self.y)
        self.ball_timer = pygame.time.get_ticks()
        self.ball_particles = []
        self.round_active = True

    def show(self, screen):
        if self.round_active:
            if modifiers.ball_visible:
                pygame.draw.circle(screen, self.col, (self.rect.centerx, self.rect.centery),
                                   (self.size / 2))  # BALL SURFACE

    def state(self, current_time):  # UPDATES THE PROPERTIES OF THE BALL
        self.image = pygame.Surface((self.size * self.boxprop, self.size * self.boxprop))
        self.rect.center = (self.x, self.y)
        self.rect.width = self.size * self.boxprop
        self.rect.height = self.size * self.boxprop

    def wipe_effects(self):
        self.size = self.base_size
        self.spd = self.base_spd
        self.angle_influence = 1
        modifiers.ball_default_motion = True
        modifiers.ball_travelling = True
        modifiers.ball_visible = True
        modifiers.ball_setangle_p1 = True
        modifiers.ball_setangle_p2 = True
        modifiers.ball_trail = True

    def move(self, p1, p2):  # Horizontal vertical change
        if modifiers.ball_travelling:
            self.x += self.spd * self.direction
        if self.direction == 1:
            self.col = p1.col
        else:
            self.col = p2.col

    def move_event(self, event, p1, p2, AI_training):
        if self.check_paddle_collision(p1):  # COLLISION WITH PADDLES 1
            ball.x = p1.rect.right + ball.rect.width/2
            self.hit(p1, p1_ability_system, p2_ability_system, modifiers.p1_abilities, device_input.p1_controls, event, AI_training)
            p1.hits += 1

        if self.check_paddle_collision(p2):  # COLLISION WITH PADDLE 2
            ball.x = p2.rect.left - ball.rect.width / 2
            self.hit(p2, p2_ability_system, p1_ability_system, modifiers.p2_abilities, device_input.p2_controls, event, AI_training)
            p2.hits += 1

    def check_paddle_collision(self, paddle):
        if not paddle.stun:
            if paddle.player == 1:
                if self.rect.colliderect(
                        paddle) and self.rect.left < 128 and self.rect.right > 112 and self.direction == -1:
                    return True
                else:
                    return False
            if paddle.player == 2:
                if self.rect.colliderect(
                        paddle) and self.rect.right > 832 and self.rect.left < 846 and self.direction == 1:
                    return True
                else:
                    return False
        else:
            return False




    def hit(self, paddle, ability_system, enemy_ability_system, abilities, controls, event, AI):
        self.direction = paddle.direction  # MOVE RIGHT
        if not AI:
            ability_system.refresh_abilities(abilities, controls, event, enemy_ability_system)
        if not ability_system.relay_state:
            self.setangle()
        self.hit_visual(paddle, "white")
        paddle.hit_visual()
        paddle.count_bounces()
        paddle.count_bounces_without_modifiers(ability_system)
        SFX_Channel.play(random.choice(paddle_hit))

    def hit_visual(self, paddle, col):  # particle scatter animation when ball bounces off a paddle
        for x in range(5):
            self.ball_particles.append(
                particle_entities.Circle_Particle(8, paddle.rect.center, col, 255, 0, True, paddle.direction))

    def run_particles(self):
        if self.ball_particles:
            for particle in self.ball_particles:
                if particle.remove_if_gone():
                    self.ball_particles.remove(particle)
                else:
                    particle.ball_bounce(self)
                    particle.show(screen)




    def randomize_scatter_velocity(self, player):  # make it a different particle effect instead, for fist, for trident
        if player == 1:
            if p1_ability_system.turbo_state or p1_ability_system.trident_state:
                return random.randint(2, 4)
            else:
                return random.randint(1, 2)
        elif player == 2:
            if p2_ability_system.turbo_state or p2_ability_system.trident_state:
                return random.randint(2, 4)
            else:
                return random.randint(1, 2)

    def bounce(self):  # Vertical direction change
        if modifiers.ball_default_motion == True:
            self.y += self.angle
            if self.rect.bottom > 720:
                self.y = 720 - self.size/2
                self.angle = -abs(self.angle)
            elif self.rect.top < 0:
                self.y = 0 + self.size / 2
                self.angle = abs(self.angle)
            pass

    def setangle(self):  # sets new angle after paddle contact
        if modifiers.ball_default_motion == True:
            x = random.randint(0, 1)
            if x == 0:
                self.angle = random.randint(-self.range, -2) * self.angle_influence
            else:
                self.angle = random.randint(2, self.range) * self.angle_influence

    def score(self, current_time, matchmaker, AI_training, p1, p2):  # ball reset + player score update
        # if self.round_active:
            if self.rect.left > 960 or self.rect.right < 0:
                if self.rect.left > 960:
                    p2.score -= self.scoring_damage
                    winner = "p1"
                    p2_bar.jerk(p2_strip)
                elif self.rect.right < 0:
                    p1.score -= self.scoring_damage
                    winner = "p2"
                    p1_bar.jerk(p1_strip)
                if AI_training:
                    self.reset()
                    p1_ability_system.manage_abilities_for_next_round(arcade_menu.p1_deck)
                    p2_ability_system.manage_abilities_for_next_round(arcade_menu.p2_deck)
                    p1_ability_system.reset_for_next_round()
                    p2_ability_system.reset_for_next_round()
                    p2.reset(p2_ability_system)
                self.score_timer = pygame.time.get_ticks()
                self.wipe_effects()
                #ball.x, ball.y = (480, 360)
                if winner == "p1":
                    matchmaker.score(p1)
                else:
                    matchmaker.score(p2)
        # else:
        #     if current_time - self.score_timer >= 3000:
        #         p1_ability_system.manage_abilities_for_next_round()
        #         p2_ability_system.manage_abilities_for_next_round()
        #         p1_ability_system.reset_for_next_round()
        #         p2_ability_system.reset_for_next_round()
        #         self.round_active = True

    def reset(self):
        self.wipe_effects()
        self.x, self.y = (480, 360)
        self.angle = random.randint(-3, 3)
        # white_flash.rectangle(480, 360, 255, 255, 255, 0, 720, 960, None)
        self.ball_timer = pygame.time.get_ticks()
        self.ball_particles = []


class Paddle(pygame.sprite.Sprite):
    def __init__(self, x, y, col, size, player, ball_direction, char):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((16, size))
        self.col = col
        self.char = char
        self.image.fill(col)
        self.x = x
        self.y = y
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.player = player
        self.direction = ball_direction
        self.spd = 6
        self.base_size = size
        self.size = self.base_size
        self.max_score = 10
        self.score = self.max_score
        self.current_bounces = 0
        self.current_bounces_without_modifiers = 0
        self.stun = False
        self.frozen = False
        self.paddle_particles = []
        self.hits = 0
        self.data_used = 0
        self.data_collected = 0
        self.decision = None

        # Ability States
        self.borderless_state = False
        self.stim_state = False
        self.wide_state = False

    def set_char(self, new_char):
        self.char = new_char
        if self.player == 1:
            p1_avatar.refresh_char(new_char)
            score_screen.p1_avatar.refresh_char(new_char)
        else:
            p2_avatar.refresh_char(new_char)
            score_screen.p2_avatar.refresh_char(new_char)

    def reset(self, player_ability_system):  # reset position + state
        self.y = 360
        self.stun = False
        self.frozen = False
        self.current_bounces = 0
        self.current_bounces_without_modifiers = 0
        self.paddle_particles = []
        self.size = self.base_size

    def stun_self(self, duration):
        self.stun = True
        self.stun_duration = duration
        self.stun_timer = pygame.time.get_ticks()

    def stun_state(self, current_time):
        if self.stun:
            if current_time - self.stun_timer >= self.stun_duration:
                self.stun = False


    def reset_score(self):
        self.score = self.max_score
        self.hits = 0
        self.data_used = 0
        self.data_collected = 0


    def count_bounces(self):
        self.current_bounces += 1

    def count_bounces_without_modifiers(self, ability_system):
        if ability_system.no_modifiers_active and ability_system.ram_allocated == 0:
            self.current_bounces_without_modifiers += 1
        if self.current_bounces_without_modifiers >= 1:
            self.current_bounces_without_modifiers = 0
            ability_system.restore_corrupted_ram()

    def hit_visual(self):
        for x in range(3):
            self.paddle_particles.append(
                particle_entities.Rectangle_Particle(self.rect.width, self.rect.height, self.rect.center, self.col,
                                                     245, x*75, True))


    def run_particles(self, current_time):
        if self.paddle_particles:
            for particle in self.paddle_particles:
                if particle.remove_if_gone():
                    self.paddle_particles.remove(particle)
                else:
                    particle.paddle_bounce(self, current_time)
                    particle.show(screen)




    def state(self, current_time, abilities):
        self.rect.center = self.x, self.y
        self.image = pygame.Surface((16, self.size))
        self.image.fill(self.col)
        if not self.stun:
            self.image.set_alpha(255)
        else:
            self.image.set_alpha(50)
        self.rect.height = self.size
        self.stun_state(current_time)

    def show(self, screen):
        screen.blit(self.image, self.rect)



        # if self.borderless_state == False:
        #     paddle.border_restriction()
        # if self.borderless_state == True:
        #     abilities.borderless(self)

    def movement(self, abilities, AI_decision, AI_Training):
        if not (self.stun or self.frozen):
            if self.player == 1:
                if AI_Training:
                    AI = True
                else:
                    AI = bool(arcade_menu.player_management_p1_player)
                self.move(device_input.p1_controls, AI, abilities, AI_decision)
            if self.player == 2:
                if AI_Training:
                    AI = True
                else:
                    AI = bool(arcade_menu.player_management_p2_player)
                self.move(device_input.p2_controls, AI, abilities, AI_decision)



    def move(self, controls, AI, abilities, AI_decision):
        # if saved_input_settings[dictonary["input device"]] == "keyboard":
        # if device_input.device_manager.decide_input(event, [controls.keys["UP"]], [controls.buttons["UP"]], [0, -controls.deadzone], controls.controller_id):

        if not AI and device_input.device_manager.decide_holding_input(event, [controls.keys["UP"]], [controls.buttons["UP"]], [1, -controls.deadzone], controls.controller_id):
            self.y -= self.spd
        if not AI and device_input.device_manager.decide_holding_input(event, [controls.keys["DOWN"]], [controls.buttons["DOWN"]], [1, controls.deadzone], controls.controller_id):
            self.y += self.spd

        if AI and AI_decision == 0:
            self.y -= self.spd
        if AI and AI_decision == 1:
            self.y += self.spd

        abilities.base_paddle_bounds(p1_ability_system, self)

    def run_ai(self, neural_network):
        output = neural_network.activate(
            (self.y, ball.y, abs(self.x - ball.x), ball.angle))  # pass neural network inputs here
        self.AI_decision = output.index(max(output))


class Ability_System:  # ability navigation
    def __init__(self, paddle, enemy, player_abilities):
        self.r_press = True
        self.l_press = True
        self.a_press = True
        self.press = True
        self.decision = False
        self.order = 1
        self.paddle = paddle
        self.enemy = enemy
        self.player_abilities = player_abilities

        self.deck = {1: "HOLOGRAM",   # modifiers.tier_1_abilities[random.randint(0, len(modifiers.tier_1_abilities) - 1)]
                     2: "PETALS",   # modifiers.tier_2_abilities[random.randint(0, len(modifiers.tier_2_abilities) - 1)]
                     3: "CURSOR",   # modifiers.tier_3_abilities[random.randint(0, len(modifiers.tier_3_abilities) - 1)]
                     }
        self.STORAGE_deck = []
        self.true_STORAGE_deck = []
        self.reset_for_next_round()
        self.ram_capacity = 4
        self.ram_allocated = 0
        self.ram_corrupted = 4
        self.no_modifiers_active = True

        self.tier_1_bag = list(modifiers.tier_1_abilities)
        self.tier_2_bag = list(modifiers.tier_2_abilities)
        self.tier_3_bag = list(modifiers.tier_3_abilities)

        self.current_modifiers = []

    def set_abilities(self, player_disk_drive):  # fills player deck with string elements representing different abilities
        self.wipe_abilities()
        if arcade_menu.mode_screen_current == 0:  # if CACHE game mode:
            self.deck[1] = modifiers.tier_1_abilities[random.randint(0, len(modifiers.tier_1_abilities) - 1)]
            self.deck[2] = modifiers.tier_2_abilities[random.randint(0, len(modifiers.tier_2_abilities) - 1)]
            self.deck[3] = modifiers.tier_3_abilities[random.randint(0, len(modifiers.tier_3_abilities) - 1)]
        else:  # if STORAGE game mode:   (necessary to clear any "!" in abilities)
            self.STORAGE_deck = []
            for card in player_disk_drive:
                self.STORAGE_deck.append(card.ability)
            try:
                self.STORAGE_deck.remove("empty")
            except ValueError:  # happens when taking boss_deck
                pass
            self.true_STORAGE_deck = list(self.STORAGE_deck)

    def set_cards_STORAGE(self):  # fills player deck with objects representing different abilities to be drawn on screen
        global p1_STORAGE_cards, p2_STORAGE_cards
        p1_STORAGE_cards = []
        p2_STORAGE_cards = []
        for card in range(len(arcade_menu.p1_deck)-1):
            p1_STORAGE_cards.append(game_interface.Ability_Card_STORAGE(p1, card))
        if arcade_menu.story_toggle:
            p2_deck_length = len(arcade_menu.boss_deck)  # no -1 because boss_deck never contains the "empty" card
        else:
            p2_deck_length = len(arcade_menu.p2_deck)-1
        for card in range(p2_deck_length):
            p2_STORAGE_cards.append(game_interface.Ability_Card_STORAGE(p2, card))

    def set_ability(self):  # adds a random ability to deck
        set = True
        if not self.tier_1_bag:
            self.tier_1_bag = list(modifiers.tier_1_abilities)
            self.remove_current_modifiers_from(self.tier_1_bag)
        if not self.tier_2_bag:
            self.tier_2_bag = list(modifiers.tier_2_abilities)
            self.remove_current_modifiers_from(self.tier_2_bag)
        if not self.tier_3_bag:
            self.tier_3_bag = list(modifiers.tier_3_abilities)
            self.remove_current_modifiers_from(self.tier_3_bag)
        for a in self.deck:
            if (self.deck[a] is None or "!" in self.deck[a]) and set:
                if a == 1:
                    new_mod = random.choice(self.tier_1_bag)
                    self.deck[a] = new_mod
                elif a == 2:
                    new_mod = random.choice(self.tier_2_bag)
                    self.deck[a] = new_mod
                elif a == 3:
                    new_mod = random.choice(self.tier_3_bag)
                    self.deck[a] = new_mod
                set = False

    def remove_current_modifiers_from(self, bag):  # eliminates an ability when randomly picked from the bag
        for a in self.current_modifiers:
            bag.remove(a)

    def wipe_abilities(self):
        for a in self.deck:
            self.deck[a] = None
        if arcade_menu.mode_screen_current == 0:  # if CACHE game mode:
            self.tier_1_bag = list(modifiers.tier_1_abilities)
            self.tier_2_bag = list(modifiers.tier_2_abilities)
            self.tier_3_bag = list(modifiers.tier_3_abilities)
        self.current_modifiers = []

    def manage_abilities_for_next_round(self, player_disk_drive):
        self.set_abilities(player_disk_drive)

    def run_abilities(self, enemy_ability_system, abilities, enemy_abilities, current_time, controls, enemy_controls, event):
        abilities.base_paddle_spd(self, self.paddle)
        abilities.base_paddle_size(self, self.paddle)
        # abilities.base_paddle_bounds(self, self.paddle)

        abilities.borderless(self, self.paddle)
        abilities.stim(self, self.paddle, current_time)
        abilities.wide(self, self.paddle)
        abilities.turbo(self, self.paddle, ball)
        abilities.atom(self, self.paddle, ball)
        abilities.viper(self, self.paddle, ball)
        abilities.cannon(self, enemy_ability_system, self.paddle, ball, current_time, self.enemy, enemy_abilities, screen)
        abilities.mail(self, self.paddle, ball, screen)
        abilities.trident(self, self.paddle, ball, current_time, self.enemy, screen)
        abilities.relay(self, enemy_ability_system, self.paddle, ball, screen, controls, event)
        abilities.hologram(self, enemy_ability_system, self.paddle, ball, screen, controls, event)
        abilities.ice(self, self.paddle, ball, controls, event, screen)
        abilities.teleport(self, self.paddle, ball, controls, event, screen)
        abilities.cursor(self, self.paddle, ball, controls, event, screen)
        abilities.decoy(self, self.paddle, ball, screen)
        abilities.katana(self, self.paddle, ball, current_time, self.enemy, screen, enemy_ability_system, enemy_abilities)
        abilities.kitsune(self, self.paddle, ball, current_time, self.enemy, screen, enemy_ability_system)
        abilities.revolver(self, self.paddle, ball, controls, event, screen, current_time)
        abilities.malware(self, self.paddle, self.enemy, ball, controls, event, screen, current_time)
        abilities.matrix(self, self.paddle, ball, current_time, self.enemy, screen, enemy_ability_system)
        abilities.star(self, self.paddle, ball, current_time, self.enemy, screen, enemy_ability_system)


    def run_ability_visuals(self, abilities, paddle, enemy, current_time):
        abilities.turbo_visual(paddle, ball, screen)
        abilities.trident_visual(self, paddle, enemy, ball, current_time, screen)
        abilities.cannon_visual(self, paddle, ball, screen)
        abilities.mail_visual()  # in progress
        abilities.relay_visual()  # in progress
        abilities.hologram_visual(self, screen, paddle)  # in progress
        abilities.decoy_visual()  # in progress
        abilities.katana_visual()  # in progress
        abilities.kitsune_visual()  # in progress
        abilities.revolver_visual(self, ball, paddle, screen)
        abilities.malware_visual(self, ball, paddle, enemy, screen)
        abilities.matrix_visual()
        abilities.star_visual()


    def refresh_abilities(self, abilities, controls, event, enemy_ability_system):  # re-activates your live abilities when hitting the ball
        ball.wipe_effects()
        self.no_modifiers_active = True
        if self.borderless_state:
            abilities.borderless_init(self.paddle, self)
            self.no_modifiers_active = False
        if self.stim_state:
            abilities.stim_init(self.paddle, self)
            self.no_modifiers_active = False
        if self.wide_state:
            abilities.wide_init(self.paddle, self)
            self.no_modifiers_active = False
        if self.turbo_state:
            abilities.turbo_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.atom_state:
            abilities.atom_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.viper_state:
            abilities.viper_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.cannon_state:
            abilities.cannon_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.mail_state:
            abilities.mail_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.trident_state:
            abilities.trident_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.relay_state:
            abilities.relay_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.hologram_state:
            abilities.hologram_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.ice_state:
            abilities.ice_init(self.paddle, ball, enemy_ability_system)
            enemy_ability_system.no_modifiers_active = False
        if self.teleport_state:
            abilities.teleport_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.cursor_state:
            abilities.cursor_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.decoy_state:
            abilities.decoy_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.katana_state:
            abilities.katana_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.kitsune_state:
            abilities.kitsune_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.revolver_state:
            abilities.revolver_init(self.paddle, ball, controls, event, self)
            self.no_modifiers_active = False
        if self.malware_state:
            abilities.malware_init(self.paddle, self.enemy, ball, controls, event, enemy_ability_system)
            enemy_ability_system.no_modifiers_active = False
        if self.matrix_state:
            abilities.matrix_init(self.paddle, ball, self)
            self.no_modifiers_active = False
        if self.star_state:
            abilities.star_init(self.paddle, ball, self)
            self.no_star_active = False

    def reset_for_next_round(self):  # used to be self.reset_abilities()
        self.ram_allocated = 0
        self.ram_corrupted = 4
        # Abilities
        self.borderless_state = False
        self.stim_state = False
        self.wide_state = False
        self.turbo_state = False
        self.atom_state = False
        self.viper_state = False
        self.cannon_state = False
        self.mail_state = False
        self.trident_state = False
        self.relay_state = False
        self.hologram_state = False
        self.ice_state = False
        self.teleport_state = False
        self.cursor_state = False
        self.decoy_state = False
        self.katana_state = False
        self.kitsune_state = False
        self.revolver_state = False
        self.malware_state = False
        self.matrix_state = False
        self.star_state = False


        self.max_cards = 3
        self.action_ability = ""
        # Ball + Paddles
        # ball.reset()
        self.paddle.reset(self)
        self.player_abilities.reset_initial_bounces()

    def activate_ability(self, player, abilities, ability_system, card_number, sender):  # ability setup when an ability is picked by the player
        if arcade_menu.mode_screen_current == 0:
            deck = ability_system.deck
        else:
            deck = ability_system.STORAGE_deck

        ability = deck[ability_system.order]
        carry = None
        if ability == "BORDERLESS" and ability_system.check_and_update_ram(modifiers.ability_info_dict["BORDERLESS"][0], player):
            carry = "BORDERLESS"
            self.borderless_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("BORDERLESS")
            abilities.borderless_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["BORDERLESS!"] = player.current_bounces
        if ability == "STIM" and ability_system.check_and_update_ram(modifiers.ability_info_dict["STIM"][0], player):
            carry = "STIM"
            self.stim_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("STIM")
            abilities.stim_true_init()
            abilities.stim_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["STIM!"] = player.current_bounces

        if ability == "WIDE" and ability_system.check_and_update_ram(modifiers.ability_info_dict["WIDE"][0], player):
            carry = "WIDE"
            self.wide_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("WIDE")
            abilities.wide_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["WIDE!"] = player.current_bounces

            # player.rect.y += 10   maybe set the paddle to always recenter
        if ability == "FIST" and ability_system.check_and_update_ram(modifiers.ability_info_dict["FIST"][0], player):
            carry = "FIST"
            self.turbo_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("FIST")
            abilities.turbo_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["FIST!"] = player.current_bounces

        if ability == "ATOM" and ability_system.check_and_update_ram(modifiers.ability_info_dict["ATOM"][0], player):
            carry = "ATOM"
            self.atom_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("ATOM")
            abilities.atom_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["ATOM!"] = player.current_bounces

        if ability == "VIPER" and ability_system.check_and_update_ram(modifiers.ability_info_dict["VIPER"][0], player):
            carry = "VIPER"
            self.viper_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("VIPER")
            abilities.viper_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["VIPER!"] = player.current_bounces

        if ability == "CANNON" and ability_system.check_and_update_ram(modifiers.ability_info_dict["CANNON"][0], player):
            carry = "CANNON"
            self.cannon_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("CANNON")
            abilities.cannon_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["CANNON!"] = player.current_bounces
            abilities.trident_initial_bounces = None
            abilities.initial_bounces_dict["TRIDENT!"] = None
        if ability == "MAIL" and ability_system.check_and_update_ram(modifiers.ability_info_dict["MAIL"][0], player):
            carry = "MAIL"
            self.mail_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("MAIL")
            abilities.mail_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["MAIL!"] = player.current_bounces

        if ability == "TRIDENT" and ability_system.check_and_update_ram(modifiers.ability_info_dict["TRIDENT"][0], player):
            carry = "TRIDENT"
            self.trident_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("TRIDENT")
            abilities.trident_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["TRIDENT!"] = player.current_bounces
            abilities.cannon_initial_bounces = None
            abilities.initial_bounces_dict["CANNON!"] = None

        if ability == "RELAY" and ability_system.check_and_update_ram(modifiers.ability_info_dict["RELAY"][0], player):
            carry = "RELAY"
            ability_splash.splash_queue.put("RELAY")
            abilities.relay_true_init(self.paddle, ball)
            abilities.relay_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["RELAY!"] = player.current_bounces

        if ability == "HOLOGRAM" and ability_system.check_and_update_ram(modifiers.ability_info_dict["HOLOGRAM"][0], player):
            carry = "HOLOGRAM"
            ability_splash.splash_queue.put("HOLOGRAM")
            abilities.hologram_true_init(player)
            abilities.hologram_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["HOLOGRAM!"] = player.current_bounces
        if ability == "ICE" and ability_system.check_and_update_ram(modifiers.ability_info_dict["ICE"][0], sender):
            carry = "ICE"
            ability_splash.splash_queue.put("ICE")
            abilities.ice_true_init()
            abilities.ice_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["ICE!"] = player.current_bounces
        if ability == "TELEPORT" and ability_system.check_and_update_ram(modifiers.ability_info_dict["TELEPORT"][0], player):
            carry = "TELEPORT"
            ability_splash.splash_queue.put("TELEPORT")
            abilities.teleport_true_init()
            abilities.teleport_card_order = card_number
            abilities.teleport_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["TELEPORT!"] = player.current_bounces
        if ability == "CURSOR" and ability_system.check_and_update_ram(modifiers.ability_info_dict["CURSOR"][0], player):
            carry = "CURSOR"
            ability_splash.splash_queue.put("CURSOR")
            abilities.cursor_true_init()
            abilities.cursor_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["CURSOR!"] = player.current_bounces
        if ability == "DECOY" and ability_system.check_and_update_ram(modifiers.ability_info_dict["DECOY"][0], player):
            carry = "DECOY"
            self.decoy_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("DECOY")
            abilities.decoy_true_init(ball)
            abilities.decoy_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["DECOY!"] = player.current_bounces
        if ability == "KATANA" and ability_system.check_and_update_ram(modifiers.ability_info_dict["KATANA"][0], player):
            carry = "KATANA"
            self.kitsune_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("KATANA")
            abilities.katana_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["KATANA!"] = player.current_bounces
        if ability == "PETALS" and ability_system.check_and_update_ram(modifiers.ability_info_dict["PETALS"][0], player):
            carry = "PETALS"
            self.kitsune_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("PETALS")
            abilities.kitsune_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["PETALS!"] = player.current_bounces
        if ability == "REVOLVER" and ability_system.check_and_update_ram(modifiers.ability_info_dict["REVOLVER"][0], player):
            carry = "REVOLVER"
            ability_splash.splash_queue.put("REVOLVER")
            abilities.revolver_true_init()
            abilities.revolver_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["REVOLVER!"] = player.current_bounces
        if ability == "MALWARE" and ability_system.check_and_update_ram(modifiers.ability_info_dict["MALWARE"][0], sender):
            carry = "MALWARE"
            ability_splash.splash_queue.put("MALWARE")
            abilities.malware_true_init()
            abilities.malware_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["MALWARE!"] = player.current_bounces
        if ability == "MATRIX" and ability_system.check_and_update_ram(modifiers.ability_info_dict["MATRIX"][0], player):
            carry = "MATRIX"
            self.matrix_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("MATRIX")
            abilities.matrix_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["MATRIX!"] = player.current_bounces
        if ability == "STAR" and ability_system.check_and_update_ram(modifiers.ability_info_dict["STAR"][0], player):
            carry = "STAR"
            self.star_state = True  # these might be unnecessary.
            ability_splash.splash_queue.put("STAR")
            abilities.star_initial_bounces = player.current_bounces  # replaces setting boolean for state
            abilities.initial_bounces_dict["STAR!"] = player.current_bounces

        if carry is not None:
            if arcade_menu.mode_screen_current == 0:  # if CACHE game mode::
                if carry in modifiers.tier_1_abilities:
                    ability_system.tier_1_bag.remove(carry)
                elif carry in modifiers.tier_2_abilities:
                    ability_system.tier_2_bag.remove(carry)
                elif carry in modifiers.tier_3_abilities:
                    ability_system.tier_3_bag.remove(carry)


            ability_system.current_modifiers.append(carry)

            carry += "!"
            deck[ability_system.order] = carry

            if arcade_menu.mode_screen_current == 0:  # if CACHE game mode:
                ability_system.set_ability()
                if ability_system.paddle.player == 1:
                    p1_CACHE_cards[ability_system.order - 1].glow()
                else:
                    p2_CACHE_cards[ability_system.order - 1].glow()




    def check_and_update_ram(self, allocation_size, player):  # checks if player has enough points/RAM for the ability's cost, deducting points if so
        if (self.ram_allocated+self.ram_corrupted + allocation_size) <= self.ram_capacity:
            self.ram_allocated += allocation_size
            player.data_used += allocation_size
            return True
        else:
            return False

    def free_ram(self, allocation_size):  # removes the memory size occupied by a finished ability from the player's RAM bar, so the player can use more abilities simultaneously
        self.ram_allocated -= allocation_size
        self.ram_corrupted += allocation_size
        if self.ram_allocated < 0:
            self.ram_allocated = 0
        if self.ram_corrupted > self.ram_capacity:
            self.ram_corrupted = self.ram_capacity

    def restore_corrupted_ram(self):  # increases RAM available to player by 1GB each paddle hit when currently not using abilites
        self.ram_corrupted -= 1
        self.paddle.data_collected += 1
        if self.ram_corrupted <= 0:
            self.ram_corrupted = 0

    def navigation(self, event, paddle, abilities, enemy_ability_system, enemy, enemy_abilities, controls, forward, backward):  # ability hotbar's navigation functionality
        if not self.paddle.frozen:
            if device_input.device_manager.decide_input(event, [controls.keys[forward]], [controls.buttons[forward]], None, controls.controller_id):
                    self.order += 1
            if device_input.device_manager.decide_input(event, [controls.keys[backward]], [controls.buttons[backward]], None, controls.controller_id):
                # if not self.decision:
                    self.order -= 1
            if device_input.device_manager.decide_input(event, [controls.keys["SELECT"]], [controls.buttons["SELECT"]], None, controls.controller_id):
                if arcade_menu.mode_screen_current == 0:
                    deck = self.deck
                else:
                    deck = self.STORAGE_deck
                if deck[self.order] in ["ICE", "TELEPORT", "MALWARE"]:
                    enemy_ability_system.activate_ability(enemy, enemy_abilities, self, 4, paddle)  # last parameter argument is only necessary of TELEPORT
                else:
                    self.activate_ability(paddle, abilities, self, self.order, paddle)

    def check_bounds(self):  # bounds user from navigating/moving outside the ability hotbar/list
        if arcade_menu.mode_screen_current == 0:
            if self.order > self.max_cards:
                self.order = 1
            if self.order < 1:
                self.order = self.max_cards
        else:
            if self.order > len(self.STORAGE_deck)-1:
                self.order = 0
            if self.order < 0:
                self.order = len(self.STORAGE_deck)-1


class PauseUI:
    def __init__(self):
        self.order = 0  # MENU STARTS AT BUTTON 1 WHEN OPENED
        self.menu_graph = {"main": ["play", "settings", "exit"],
                           "play": ["main"],
                           "settings": ["main", "sound", "input", "display", "gameplay"],
                           "sound": ["settings"],
                           "input": ["settings", "entry_button"],
                           "entry_button": ["input"],
                           "display": ["settings"],
                           "gameplay": ["settings"],
                           "exit": ["main"]
                           }
        self.current_menu = "main"
        self.down_press = True
        self.up_press = True
        self.press = True
        self.pause_screen_opacity = 0

    def navigate_to(self, menu):  # searches if menu is an adjacent node to the current menu, and sets it to the new current menu if so
        if menu in self.menu_graph.get(self.current_menu, []):
            self.current_menu = menu

    def navigation(self, event, menu):  # scrolling and selection functionality
        if self.current_menu == "main":
            if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
                self.order += 1
                self.down_press = False
            if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
                self.order -= 1
                self.up_press = False
            # if self.current_menu == "main":
            if self.order >= len(self.menu_graph.get(self.current_menu, [])):
                self.order = 0
            if self.order <= -1:
                self.order = len(self.menu_graph.get(self.current_menu, [])) - 1
        if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None, None):
            if self.current_menu == "main":
                if self.order == 0:
                    self.navigate_to("play")
                if self.order == 1:
                    self.navigate_to("settings")
                if self.order == 2:
                    self.navigate_to("exit")
                    menu.menu_state = 1
            elif self.current_menu == "settings":
                settings_navigation.enter(self)
            elif self.current_menu == "sound" or self.current_menu == "input" or self.current_menu == "display" or self.current_menu == "gameplay":
                sound_list.config_functionality(settings_interface.saved_sound_settings,
                                                settings_interface.current_sound_settings,
                                                settings_interface.default_sound_settings, self, "[sound]")
                input_list.config_functionality(settings_interface.saved_input_settings,
                                                settings_interface.current_input_settings,
                                                settings_interface.default_input_settings, self, "[input]")
                display_list.config_functionality(settings_interface.saved_display_settings,
                                                  settings_interface.current_display_settings,
                                                  settings_interface.default_display_settings, self, "[display]")
                gameplay_list.config_functionality(settings_interface.saved_gameplay_settings,
                                                   settings_interface.current_gameplay_settings,
                                                   settings_interface.default_gameplay_settings, self, "[gameplay]")

    def update_menu(self, matchmaker, main_menu):  # updates menu state based on selection
        if self.current_menu == "play":
            matchmaker.pause_active = False
            pauseUI.clear()
            self.navigate_to("main")
            arcade_menu.current_mode = "main"
        if self.current_menu == "exit":
            engine.state = 0
            main_menu.current_mode = "main"
            self.navigate_to("main")
        # if self.current_menu == "rematch":
        #     arcade_menu.end_screen(event, engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker,
        #                arcade_menu.mode_screen_current)
            # ball.reset()
            # p1_ability_system.wipe_abilities()
            # p2_ability_system.wipe_abilities()
            # p1_ability_system.reset_for_next_round()
            # p2_ability_system.reset_for_next_round()
            # p1_ability_system.set_ability("RANDOM")
            # p1_ability_system.set_ability("RANDOM")
            # p1_ability_system.set_ability("RANDOM")
            # p2_ability_system.set_ability("RANDOM")
            # p2_ability_system.set_ability("RANDOM")
            # p2_ability_system.set_ability("RANDOM")
            # p1_ability_system.order = 1
            # p2_ability_system.order = 1
            # p1.reset_score()
            # p2.reset_score()
            # matchmaker.pause_active = False
            # pauseUI.clear()
            # self.navigate_to("main")
        if self.current_menu == "settings":
            # managed in self.navigation()
            pass

    def pausescreen(self, screen):  # screen darkens
        pause_screen_surf = pygame.Surface((960, 720))
        pause_screen_surf.fill("black")
        pause_screen_surf.set_alpha(self.pause_screen_opacity)
        self.pause_screen_opacity += 20
        if self.pause_screen_opacity > 200:
            self.pause_screen_opacity = 200
        screen.blit(pause_screen_surf, (0, 0))

    def clear(self):  # removes shade
        self.pause_screen_opacity = 0
        self.order = 0
        button1.reset()
        button2.reset()
        button3.reset()

    def buttons(self):  # reveals pause screen buttons
        buttons.draw(screen)
        button1.show()
        button2.show()
        button3.show()
        button1.highlight()
        button2.highlight()
        button3.highlight()

    def escape(self, event, matchmaker):  # Press ESC to pause and unpause
        if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE], [pygame.CONTROLLER_BUTTON_BACK],
                                                    None, None) and not matchmaker.pause_active:
            matchmaker.pause_active = True
        elif device_input.device_manager.decide_input(event, [pygame.K_ESCAPE], [pygame.CONTROLLER_BUTTON_B],
                                                      None, None) and matchmaker.pause_active:
            if self.current_menu == "main":
                matchmaker.pause_active = False
            if self.current_menu == "settings":
                pauseUI.navigate_to("main")
            if self.current_menu == "sound":
                if settings_interface.current_sound_settings == settings_interface.saved_sound_settings:
                    sound_list.reset()
                    pauseUI.navigate_to("settings")
                else:
                    sound_list.saving_indicator()
            if self.current_menu == "input":
                if settings_interface.current_input_settings == settings_interface.saved_input_settings:
                    input_list.reset()
                    pauseUI.navigate_to("settings")
                else:
                    input_list.saving_indicator()
            if self.current_menu == "display":
                if settings_interface.current_display_settings == settings_interface.saved_display_settings:
                    display_list.reset()
                    pauseUI.navigate_to("settings")
                else:
                    display_list.saving_indicator()
            if self.current_menu == "gameplay":
                if settings_interface.current_gameplay_settings == settings_interface.saved_gameplay_settings:
                    gameplay_list.reset()
                    pauseUI.navigate_to("settings")
                else:
                    gameplay_list.saving_indicator()


class GameUI:
    def __init__(self):
        self.countdown_timer = 3
        self.countdown_box_x = 0
        self.countdown_box_grow = 90

    def net(self):  # the center ping pong net line
        net = pygame.Surface((2, 620))
        net.fill("grey10")
        screen.blit(net, (478, 50))

    def show_score(self, p1, p2):  # player's health bar percentage
        score1_surf = the_font3.render(f'{int(p1.score * 10)}%', True, p1.col)
        score2_surf = the_font3.render(f'{int(p2.score * 10)}%', True, p2.col)
        score1_rect = score1_surf.get_rect(center=(440, 30))
        score2_rect = score2_surf.get_rect(center=(520, 30))
        screen.blit(score1_surf, score1_rect)
        screen.blit(score2_surf, score2_rect)

    def show_hits(self, screen, p1, p2):  # displays p2 hits for ai training
                                            # THIS METHOD WILL NEVER RUN IN THE ACTUAL PROGRAM
        hits2_surf = the_font4.render(f'{int(p2.hits)}', True, "cyan")
        hits2_rect = hits2_surf.get_rect(center=(480, 30))
        screen.blit(hits2_surf, hits2_rect)

    def countdown(self, current_time):  # game round countdown before ball releases
        countdown_surf = the_font2.render(f'{self.countdown_timer}', True, "black")
        countdown_box = pygame.Surface((self.countdown_box_x, 30))
        countdown_box.fill("white")
        countdown_surf_rect = countdown_surf.get_rect(center=(480, 397))
        countdown_box_rect = countdown_box.get_rect(center=(480, 400))
        if current_time - ball.ball_timer < 2700:
            screen.blit(countdown_box, countdown_box_rect)
        if current_time - ball.ball_timer < 2400:
            screen.blit(countdown_surf, countdown_surf_rect)
            if self.countdown_box_x < 50:
                self.countdown_box_grow += 4
                if self.countdown_box_grow > 180:
                    self.countdown_box_grow = 180
                self.countdown_box_x += math.sin(math.radians(self.countdown_box_grow)) * 3
            else:
                self.countdown_box_x = 50
        else:
            if self.countdown_box_x > 0:
                self.countdown_box_grow -= 4
                if self.countdown_box_grow < 90:
                    self.countdown_box_grow = 90
                self.countdown_box_x = abs(self.countdown_box_x - math.sin(math.radians(self.countdown_box_grow)) * 4)
            else:
                self.countdown_box_x = 0
        if current_time - ball.ball_timer > 1800:
            self.countdown_timer = 1
        elif current_time - ball.ball_timer > 1200:
            self.countdown_timer = 2
        else:
            self.countdown_timer = 3


class Button(pygame.sprite.Sprite):
    def __init__(self, label, order, width, height, group):  # constructs button
        pygame.sprite.Sprite.__init__(self)
        self.sin_shift = 90
        self.cos_shift = 90
        self.sin_shift2 = 90
        self.cos_shift2 = 90

        self.y = 100 + order*70
        self.label = label
        self.order = order
        self.group = group
        self.height = height
        self.width = width
        self.image = pygame.Surface((width, height))
        self.image.set_alpha(150)
        self.text = the_font4.render(f'{self.label}', True, "white")
        self.cover = pygame.Surface((0, height))
        self.rect = self.image.get_rect()
        self.text_rect = self.text.get_rect(center=(100, self.y - 4))
        self.cover_rect = self.cover.get_rect()

    def show(self):  # display button
        if self.group == pauseUI.current_menu:
            self.image = pygame.Surface((self.width, self.height))
            self.image.fill("black")
            self.image.set_alpha(150)
            self.rect.midleft = (0, self.y)
            self.cover_rect.midleft = (0, self.y)
            self.cover = pygame.Surface((self.cover_rect.width, self.height))
            self.cover.fill("white")
            screen.blit(self.cover, self.cover_rect)
            cover_mask = pygame.mask.from_surface(self.cover)
            screen.blit(self.text, self.text_rect)
            text_mask = pygame.mask.from_surface(self.text)
            text_overlap = pygame.mask.Mask.overlap_mask(text_mask, cover_mask, (
                self.cover_rect[0] - self.text_rect[0], self.cover_rect[1] - self.text_rect[1]))
            screen.blit(text_overlap.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(0, 0, 0, 255)), self.text_rect)
        else:
            self.image.set_alpha(0)

    def reset(self):
        # self.sin_shift = 90
        # self.cos_shift = 90
        # self.sin_shift2 = 90
        # self.cos_shift2 = 90
        # self.width = 200
        pass

    def highlight(self):  # button highlighted when selected
        if self.order == pauseUI.order and self.group == pauseUI.current_menu:
            self.width += 20 * math.sin(math.radians(self.sin_shift))
            if self.sin_shift > 0:
                self.sin_shift -= 5
            else:
                self.sin_shift = 0
            self.cos_shift = 90
            if self.width > 440:
                self.width = 440

            self.text_rect.x += 16 * math.sin(math.radians(self.sin_shift))
            if self.text_rect.centerx > 300:
                self.text_rect.centerx = 300

            self.cover_rect.width += 22.5 * math.sin(math.radians(self.sin_shift2))
            if self.sin_shift2 > 0:
                self.sin_shift2 -= 3
            else:
                self.sin_shift2 = 0
            self.cos_shift2 = 90
            if self.cover_rect.width > 440:
                self.cover_rect.width = 440

        else:
            self.width -= 40 * math.sin(math.radians(self.cos_shift))
            if self.cos_shift > 0:
                self.cos_shift -= 3
            else:
                self.sin_shift = 0
            self.sin_shift = 90
            if self.width < 200:
                self.width = 200

            self.text_rect.x -= 24 * math.sin(math.radians(self.cos_shift))
            if self.text_rect.centerx < 100:
                self.text_rect.centerx = 100

            self.cover_rect.width -= 70 * math.sin(math.radians(self.cos_shift2))
            if self.cos_shift2 > 0:
                self.cos_shift2 -= 3
            else:
                self.sin_shift2 = 0
            self.sin_shift2 = 90
            if self.cover_rect.width < 0:
                self.cover_rect.width = 0


# A BUNCH OF OBJECTS
gameUI = GameUI()
pauseUI = PauseUI()

sound_list = settings_interface.List_Navigation(settings_interface.sound_options_list, pauseUI, "sound")
input_list = settings_interface.List_Navigation(settings_interface.input_options_list, pauseUI, "input")
display_list = settings_interface.List_Navigation(settings_interface.display_options_list, pauseUI, "display")
gameplay_list = settings_interface.List_Navigation(settings_interface.gameplay_options_list, pauseUI, "gameplay")
settings_navigation = settings_interface.Settings_Navigation(sound_list, input_list, display_list, gameplay_list)

# p1_controls = device_input.P1_Controls(settings_interface.saved_input_settings, settings_interface.input_dictionary)
# p2_controls = device_input.P2_Controls(settings_interface.saved_input_settings, settings_interface.input_dictionary)
device_input.create_player_controls(settings_interface)

p1 = Paddle(120, 360, (255, 51, 180), 60, 1, 1, "Max Terminus")
p2 = Paddle(840, 360, (0, 255, 100), 60, 2, -1, "Nolan")
ball = Ball(480, 360, 20)
p1_ability_system = Ability_System(p1, p2, modifiers.p1_abilities)
p2_ability_system = Ability_System(p2, p1, modifiers.p2_abilities)
p1_CACHE_cards = []
p2_CACHE_cards = []
for c in range(3):
    p1_CACHE_cards.append(game_interface.Ability_Card(p1, c + 1))
    p2_CACHE_cards.append(game_interface.Ability_Card(p2, c + 1))
p1_STORAGE_cards = []
p2_STORAGE_cards = []

p1_ram_display = game_interface.Ram_Display(p1) # p1_ability_system.ram_capacity, p1_ability_system.ram_allocated, p1_ability_system.ram_corrupted
p2_ram_display = game_interface.Ram_Display(p2) # p2_ability_system.ram_capacity, p2_ability_system.ram_allocated, p2_ability_system.ram_corrupted

p1_bar = game_interface.Health_Bar(p1.score, p1.col, 1)
p2_bar = game_interface.Health_Bar(p2.score, p2.col, 2)

p1_strip = game_interface.Health_Strip(p1_bar)
p2_strip = game_interface.Health_Strip(p2_bar)
p1_avatar = game_interface.Avatar(1, p1.char, p1.col, 1, 15, 20)
p2_avatar = game_interface.Avatar(2, p2.char, p2.col, 1, 945, 20)

ability_splash = game_interface.Ability_Splash()
score_screen = game_interface.Score_Screen(p1, p2)
end_screen = game_interface.End_Screen()

p1_bar_queue = game_interface.Health_Pattern_Queue(p1_bar, p1_avatar.character)
p2_bar_queue = game_interface.Health_Pattern_Queue(p2_bar, p2_avatar.character)

p1_bar_letters = []
p2_bar_letters = []
for x in range(11):
    p1_bar_letters.append(game_interface.Health_Pattern_Letter(p1_bar_queue, 1))
    p2_bar_letters.append(game_interface.Health_Pattern_Letter(p2_bar_queue, 2))


button1 = Button("RESUME", 0, 200, 50, "main")
button2 = Button("SETTINGS", 1, 200, 50, "main")
button3 = Button("QUIT", 2, 200, 50, "main")
ball_trail = particle_entities.Trail_System()

logo_pong = main_menu.Menu_logo("PROTOCOL", "deeppink", 340, 110, main_menu.the_font, 20)
logo_two = main_menu.Menu_logo("PONG", "white", 200, 170, main_menu.the_font2, 40)
start_button = main_menu.Start_button()
menu_mode_wheel = main_menu.Mode_Wheel()
menu_balcony = main_menu.Background(4, 0, 0, "assets/menu_art/balcony.png", "down", 0)
menu_city = main_menu.Background(18, -100, 0, "assets/menu_art/city.png", "down", 0)
menu_city_back = main_menu.Background(1, 0, 0, "assets/menu_art/city_back.png", "down", 0)
splash = main_menu.Splash()
splash_avatar = game_interface.Avatar(1, "GameBoy", (255, 51, 180), 1, 0, 0)

# A BUNCH OF GROUPS
paddles = pygame.sprite.Group()
paddles.add(p1, p2)
balls = pygame.sprite.Group()  # probably not necessary
balls.add(ball)  # probably not necessary
buttons = pygame.sprite.Group()
buttons.add(button1, button2, button3)
menu_stuff = pygame.sprite.Group()


# AI player init

local_dir = os.path.dirname(__file__)
config_path = os.path.join(local_dir, "config.txt")

config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                             neat.DefaultSpeciesSet, neat.DefaultStagnation,
                             config_path)

with open("best.pickle", "rb") as f:
    best_neural_network = pickle.load(f)
neural_network = neat.nn.FeedForwardNetwork.create(best_neural_network, config)
