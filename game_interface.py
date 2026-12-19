import pygame, math, queue, random
import arcade_menu, story_menu,device_input, modifiers

characters = {"GameBoy": ["assets/chars/gg.png"],
              "Kakumei": ["assets/chars/kakumei.png", "BUILT TO WIN"],
              "Max Terminus": ["assets/chars/max terminus.png", "THE WALKING VIRUS", ["MAIL", "MALWARE", "VIPER", "CURSOR", "BORDERLESS", "STIM", "RELAY"], 1],  # MAIL --> SPAM, MALWARE --> MAXWARE XuX
              "Nolan": ["assets/chars/nolan.png", "THE EXPERIMENT", ["RELAY", "BORDERLESS", "ATOM", "KATANA", "WIDE", "MAIL", "REVOLVER"], 4],  # RELAY --> SHADOW = COPIES THE ENEMY'S MOD WHEN RETURNING THE BALL
              "G0blin": ["assets/chars/goblin.png", "THE DANCING ONI", ["KATANA", "PETALS", "STIM", "VIPER", "FIST", "RELAY", "WIDE"], 6],  # PETALS --> BLOSSOM/SHURKIENS, KATANA --> DUAL BLADES = FASTER / MORE SHARDS
              "Aio": ["assets/chars/aio.png", "THE GUARDIAN ANGEL", ["TRIDENT", "MATRIX", "WIDE", "PETALS", "CANNON", "MAIL", "STIM"], 7],  # TRIDENT --> WINGS,
              "Red Rupture": ["assets/chars/red.png", "THE TERRORIZER", ["CANNON", "REVOLVER", "HOLOGRAM", "FIST", "BORDERLESS", "STIM", "ICE"], 3],  # HOLOGRAM --> DECOY, CANNON --> SNIPER = INSTA-RETURN + LASER SIGHT INDICATOR
              "Test Char": ["assets/chars/placeholder.png", ""],
              }

arcade_menu.get_chars(characters)
story_menu.get_chars(characters)

taunts = {"Kakumei": ["Well executed.", "Impressive Kakumei.", "Well played.", "Good one, keep it up.", "Amazing, remain focused Kakumei.", "That's right, finish them off.", "Yes, show them what your are.", "You're worth my efforts, Kakumei.", "You make me proud, Carry on.", "That's my son."],
          "Max Terminus": [
    "Your system crashed - guess I’m the fatal error.",
    "I just rewrote your defeat. Better luck with the patch.",
    "You’ve been debugged and deleted. Game over.",
    "Is that all? Even firewalls put up a better fight.",
    "Oops, looks like someone couldn’t keep up with the code.",
    "I hacked into your weakness. It wasn’t hard to find.",
    "Your loss is trending. Hashtag pathetic.",
    "Consider this a system-wide shutdown for you.",
    "No encryption can save you from me.",
    "You’re obsolete - time to uninstall."
],
          "Nolan": [
    "The dark always wins; you’re just another shade of failure.",
    "You thought you could stand in my shadow? Foolish.",
    "Your struggle amused me... for a moment.",
    "I am the void, and you were just passing through.",
    "Fear the darkness? You should. It’s me.",
    "Silent, swift, inevitable - your loss was written in shadow.",
    "Run from the dark all you want; it will always find you.",
    "You’ve been eclipsed. Better stay in the light.",
    "You never had a chance against the abyss.",
    "The shadows devour all. You were no exception."
],
          "G0blin": [
    "Outclassed and outlasted - guess I’m the superior blade.",
    "Your defeat? Just another notch on my hilt.",
    "The Oni doesn’t bow, but you will.",
    "That was a mere flick of the blade. Ready for more?",
    "A warrior like you? More bark than bite.",
    "Honor demands I defeat you again... if you dare.",
    "The battlefield remembers strength, not weakness.",
    "Your skills are dull; sharpen up or step aside.",
    "A clean cut. No soul can withstand me.",
    "You’ve faced the Oni - don’t bother coming back."
],
          "Aio": [
    "Consider this a divine intervention - on your pride.",
    "Justice served. I’ll protect others from your chaos.",
    "Even angels know when to strike.",
    "I gave you a chance. You wasted it.",
    "Stand down, or face my righteous fury again.",
    "The light doesn’t falter. Neither do I.",
    "This was mercy; remember it well.",
    "Your defeat? A testament to why I guard this realm.",
    "It’s over. Go, before the heavens frown upon you again.",
    "I protect the virtuous and punish the wicked. Guess which one you are?"
],
          "Red Rupture": [
    "You’re lucky to be here - unluckier to face me.",
    "The streets eat the weak, and right now, you’re on the menu.",
    "I give everyone a chance, but I take no prisoners.",
    "You’ve seen my world. Now you’ve felt it.",
    "This is what happens when you step into my ring unprepared.",
    "I build legends down here. You’re just a footnote.",
    "Rare sight, huh? Don’t worry... I’ll finish this quick.",
    "I don’t need the glory. Crushing you is enough.",
    "Even legends like me don’t get tired of winning.",
    "I run this city’s shadows. You’re lucky to leave alive."
],
          "Test Char": ["dialogue_1", "dialogue_2", "dialogue_3", "dialogue_4", "dialogue_5", "dialogue_6", "dialogue_7", "dialogue_8", "dialogue_9", "dialogue_10"],
          }

the_font = pygame.font.Font("fonts/1999.ttf", 30)
the_font1 = pygame.font.Font("fonts/1999.ttf", 25)
the_font2 = pygame.font.Font("fonts/numbers.ttf", 30)
the_font3 = pygame.font.Font("fonts/numbers.ttf", 80)
the_font4 = pygame.font.Font("fonts/ThinPixel.ttf", 60)
the_font5 = pygame.font.Font("fonts/ThinPixel.ttf", 40)


def cycle_spritesheet(self, screen, spritesheet, rect, current_frame, frame_count, paddle):  # taken from modifiers.py
    if paddle.player == 1:
        screen.blit(spritesheet, rect,
                    ((rect.width / frame_count) * int(current_frame), 0, rect.width / frame_count, rect.height))
    elif paddle.player == 2:
        screen.blit(spritesheet,
                    (rect.x + rect.width * (frame_count - 1) / frame_count, rect.y), (
                        (rect.width / frame_count) * ((frame_count - 1) - int(current_frame)), 0,
                        rect.width / frame_count, rect.height))


class Health_Bar(pygame.sprite.Sprite):
    def __init__(self, health, col, player):
        self.width = 280
        self.capacity = health
        self.player = player
        self.sin_shift = 90
        self.rect_y = 40
        self.pos_y = 40
        self.shift_toggle = False
        self.col = col
        self.image = pygame.Surface((self.width, 20))
        self.image.fill(col)
        self.shine = pygame.Surface((self.width, 5))
        self.shine.fill("white")
        if player == 1:
            self.rect = self.image.get_rect(topleft=(120, self.rect_y))
        if player == 2:
            self.rect = self.image.get_rect(topright=(840, self.rect_y))
        self.flicker_toggle = False
        self.flicker_time = pygame.time.get_ticks()

    def track_health(self, health, surface, current_time):  # updates health bar width
        self.health = health
        self.rect.width = self.width * (self.health / self.capacity)
        self.image = pygame.Surface((self.rect.width, 20))
        self.shine = pygame.Surface((self.rect.width, 8))
        self.image.fill(self.col)
        self.shine.fill("white")
        self.shine.set_alpha(90)
        if self.player == 1:
            self.rect = self.image.get_rect(topleft=(120, self.rect_y))
        if self.player == 2:
            self.rect = self.image.get_rect(topright=(840, self.rect_y))
        surface.blit(self.image, self.rect)
        surface.blit(self.shine, self.rect)
        flicker_chance = random.randint(1, 100)
        if flicker_chance == 1:
            self.flicker_time = pygame.time.get_ticks()
            self.flicker_toggle = True
        self.flicker(current_time)

    def flicker(self, current_time):
        if self.flicker_toggle == True:
            # make health bar flicker, through changing HSV?
            self.flicker_toggle = False

    def jerk(self, health_strip):  # health bar shifting
        # self.rect_y += 10
        self.sin_shift = 90
        self.shift_toggle = True
        health_strip.show()

    def shift(self):  # health bar repositioning
        if self.shift_toggle == True:
            if self.rect_y > self.pos_y:
                self.sin_shift -= 1.2
                if self.sin_shift < 0:
                    self.sin_shift = 0
                self.rect_y -= math.sin(math.radians(self.sin_shift)) * 0.25
                self.rect.y = self.rect_y
            elif self.rect_y < self.pos_y:
                self.rect_y = self.pos_y
                self.shift_toggle = False


class Health_Pattern_Queue:
    def __init__(self, healthbar, character):
        self.healthbar = healthbar
        self.set_char(character)

    def set_char(self, new_char):
        self.list = []
        self.character = new_char + " "
        if self.healthbar.player == 2:
            self.character = self.character[::-1]  # reverses string to backwards
        for letter in self.character:
            self.list.append(letter.upper())
        self.queue = queue.Queue()
        for letter in self.list:
            self.queue.put(letter)
        self.location = -1

    def update(self):
        letter = self.get_letter()
        self.queue.put(letter)
        self.location += 1
        if self.location > 10:
            self.location = 10
        return letter

    def get_letter(self):
        return self.queue.get()

    def get_location(self):
        return self.location


class Health_Pattern_Letter:
    def __init__(self, queue, player):
        # make into a mask that only displays on top of the health bar
        self.queue = queue
        self.player = player
        self.refresh()

    def refresh(self):
        self.image = the_font2.render(self.queue.update(), True, "white")
        self.location = self.queue.get_location()
        if self.player == 1:
            self.rect = self.image.get_rect(topleft=((120 + self.location * 28), 29))
        if self.player == 2:
            self.rect = self.image.get_rect(topleft=(((840 - 28) - self.location * 28), 29))

    def show(self, screen, healthbar):
        self.mask = pygame.mask.from_surface(self.image)
        bar_mask = pygame.mask.from_surface(healthbar.image)
        overlap = pygame.mask.Mask.overlap_mask(self.mask, bar_mask, (
            healthbar.rect[0] - self.rect[0], healthbar.rect[1] - self.rect[1]))
        screen.blit(overlap.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(255, 255, 255, 255)), self.rect)

        if self.player == 1:
            self.rect.x -= 1
            if self.rect.x < 120 - 28:
                self.rect.x = 400
                self.image = the_font2.render(self.queue.update(), True, "white")
        if self.player == 2:
            self.rect.x += 1
            if self.rect.x > 840:
                self.rect.x = 560 - 28
                self.image = the_font2.render(self.queue.update(), True, "white")


class Health_Strip(pygame.sprite.Sprite):  # visual section of the health bar that is deducted
    def __init__(self, health_bar):
        self.health_bar = health_bar
        self.rect_y = health_bar.rect_y
        self.sin_shift = health_bar.sin_shift
        self.max_width = health_bar.width / health_bar.capacity
        self.width = self.max_width
        self.sin_shrink = 90
        self.image = pygame.Surface((self.width, 20))
        self.rect = self.image.get_rect(center=(health_bar.rect.center))

        self.deduct_toggle = False

    def track_pos(self, score, col):  # sets position at edge of health bar
        self.image = pygame.Surface((self.width, 20))
        self.image.fill(col)
        self.image.set_alpha(100)
        if self.health_bar.player == 1:
            self.rect.left = (self.health_bar.rect.left + (self.health_bar.width * score / self.health_bar.capacity))
        if self.health_bar.player == 2:
            self.rect.right = (self.health_bar.rect.right - (self.health_bar.width * score / self.health_bar.capacity))
        self.rect.y = self.health_bar.rect.y

    def show(self):
        self.sin_shrink = 90
        self.width = self.max_width
        self.deduct_toggle = True

    def deduct(self, surface):  # witdth decrease
        if self.deduct_toggle == True:
            if self.width > 0:
                self.sin_shrink -= 1
                if self.sin_shrink < 0:
                    self.sin_shrink = 0
                self.width -= math.sin(math.radians(self.sin_shrink)) * 0.5
                self.rect.width = abs(self.width)
            else:
                self.width = 0
                self.deduct_toggle = False
            surface.blit(self.image, self.rect)


class Avatar(pygame.sprite.Sprite):  # Player Avatar sprite
    def __init__(self, player, character, col, scale, x, y):
        self.player = player
        self.col = pygame.Color(col)
        self.scale = scale
        self.x = x
        self.y = y
        self.refresh_char(character)

    def refresh_char(self, character):
        self.text = the_font.render(f"{character}", True, self.col)
        self.profile = pygame.image.load(characters[character][0]).convert_alpha()
        self.profile = pygame.transform.scale_by(self.profile, self.scale)
        self.profile_rect = self.profile.get_rect()
        # self.player = player
        self.col[3] = 60
        self.duration = pygame.time.get_ticks()

        if self.player == 1:
            self.rect = self.profile.get_rect(topleft=(self.x, self.y))
            self.text_rect = self.text.get_rect(topleft=(120, 20))
            self.frame = 0
        elif self.player == 2:
            self.profile = pygame.transform.flip(self.profile, True, False)
            self.rect = self.profile.get_rect(topright=(self.x, self.y))
            self.text_rect = self.text.get_rect(topright=(840, 20))
            self.frame = 3
        self.profile.set_colorkey(((255, 0, 0)))
        self.character = character
        self.splash_timer = 0

    def display(self, surface, current_time, paddle):  # Spritesheet cycle
        cycle_spritesheet(self, surface, self.profile, self.rect, self.frame, 4, paddle)
        surface.blit(self.text, self.text_rect)
        self.hue = pygame.mask.from_surface(self.profile)
        cycle_spritesheet(self, surface,
                          self.hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(self.col))), self.rect,
                          self.frame, 4, paddle)

        if current_time - self.duration >= 150:
            self.frame += 1
            if self.frame > 3:
                self.frame = 0

            self.duration = current_time

    def scoring_display(self, surface, current_time, paddle):  # Spritesheet cycle
        cycle_spritesheet(self, surface, self.profile, self.rect, self.frame, 4, paddle)
        self.hue = pygame.mask.from_surface(self.profile)
        cycle_spritesheet(self, surface,
                          self.hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(self.col))), self.rect,
                          self.frame, 4, paddle)

        if current_time - self.duration >= 150:
            self.frame += 1
            if self.frame > 3:
                self.frame = 0
            self.duration = current_time

    def splash(self, surface, current_time):
        self.rect = self.profile.get_rect(center=(615, 360))
        # self.hue.fill((self.col))
        # self.hue.set_alpha(60)
        self.hue = pygame.mask.from_surface(self.profile)
        if self.splash_timer < 5:
            self.splash_timer += 0.3
        if int(self.splash_timer) % 2 != 0:
            surface.blit(self.profile, (self.rect),
                         ((self.profile_rect.width / 4) * self.frame, 0, self.profile_rect.width / 4, 90))
            surface.blit(self.hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(self.col))), self.rect,
                         ((self.profile_rect.width / 4) * self.frame, 0, self.profile_rect.width / 4, 90))
        if current_time - self.duration >= 150:
            self.frame += 1
            if self.frame > 3:
                self.frame = 0

            self.duration = current_time


class Ability_Card:  # visual ability card chip
    def __init__(self, player, order):
        # self.rect.width = max_width * math.sin(math.radians(self.sin_shift))
        # pygame.sprite.Sprite.__init__(self)
        self.player = player
        self.true_order = order
        self.cos_spin = 0
        self.sin_shift = 90
        self.width = 55
        if player.player == 1:
            self.x_pos = 15 + order * 65
        if player.player == 2:
            self.x_pos = 945 - order * 65
        self.label_x_pos = self.x_pos
        self.label_y_sin = 0
        self.label_flicker = 0
        self.label_alpha = 0
        self.image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
        self.rect = self.image.get_rect(center=(self.x_pos, 720))

    def highlight(self, order, surface):  # card spins and rises when selected
        if order == self.true_order:
            self.sin_shift -= 5
            if self.sin_shift < 0:
                self.sin_shift = 0
            self.cos_spin += 25
            if self.cos_spin > 360:
                self.cos_spin = 360
        else:
            self.sin_shift += 8
            if self.sin_shift > 90:
                self.sin_shift = 90
            self.cos_spin -= 15
            if self.cos_spin < 0:
                self.cos_spin = 0
        self.rect.width = abs(self.width * math.cos(math.radians(self.cos_spin)))
        self.rect.centery = 720 - 60 * math.cos(math.radians(self.sin_shift))

    def show(self, surface, player_ability_system, paddle, enemy, player_abilities):  # updates surface
        if arcade_menu.mode_screen_current == 0:
            ability = player_ability_system.deck[self.true_order]
        else:
            ability = player_ability_system.STORAGE_deck[self.true_order]

        self.card = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
        try:
            self.art = pygame.image.load(f"assets/game_ui/card_art/{ability}.png").convert_alpha()
        except FileNotFoundError:
            self.art = pygame.Surface((21, 21))
        self.cover = pygame.transform.scale(self.art, (self.rect.width, self.rect.height))
        self.hue = pygame.mask.from_surface(self.card)
        if 90 < self.cos_spin < 270:
            self.image = pygame.image.load("assets/game_ui/ability_chip_back.png").convert_alpha()
            self.image = pygame.transform.flip(self.image, True, False)
        else:
            self.image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
            self.image = pygame.transform.flip(self.image, False, False)
            surface.blit(self.cover, self.rect)
        self.rect.centerx = self.x_pos
        self.image.set_colorkey(((0, 255, 0)))


        surface.blit(self.card, self.rect)  # instead of player_ability_system.deck, change it to player_ability_system.STORAGE_deck

        if "!" in ability:
            self.image.set_alpha(255)
            surface.blit(self.hue.to_surface(unsetcolor=(pygame.Color("white")), setcolor=(0, 0, 0, 0)),
                         self.rect)
        elif modifiers.ability_info_dict[ability][0] > (player_ability_system.ram_capacity-player_ability_system.ram_corrupted-player_ability_system.ram_allocated):
            self.image.set_alpha(100)
            surface.blit(self.hue.to_surface(unsetcolor=(pygame.Color("grey10")), setcolor=(0, 0, 0, 0)),
                         self.rect)
        else:
            self.image.set_alpha(255)
            surface.blit(self.hue.to_surface(unsetcolor=(pygame.Color(self.player.col)), setcolor=(0, 0, 0, 0)),
                         self.rect)

    def show_label(self, player_ability_system, surface):
        if arcade_menu.mode_screen_current == 0:
            ability = player_ability_system.deck[self.true_order]
        else:
            ability = player_ability_system.STORAGE_deck[self.true_order]
        label_text = ability
        if label_text is None:
            label_text == ""
        elif "!" in label_text:
            label_text = label_text.strip("!")
        data_label_text = modifiers.ability_info_dict[label_text][0]
        self.label = the_font1.render(label_text, True, "white")
        self.data_label = the_font1.render(f"{data_label_text}GB", True, "white")
        self.label_y_pos = 735 - math.sin(math.radians(self.label_y_sin)) * 25
        self.label_rect = self.label.get_rect(center=(self.label_x_pos, self.label_y_pos))
        self.data_label_rect = self.data_label.get_rect(center=(self.label_x_pos, self.label_y_pos-90))

        if player_ability_system.order == self.true_order:
            if self.label_alpha < 255:
                self.label_alpha += 10
            if self.label_y_sin < 90:
                self.label_y_sin += 7
            if self.label_flicker < 8:
                self.label_flicker += 0.4
            self.label.set_alpha(self.label_alpha)
            if int(self.label_flicker) % 2 == 0:
                surface.blit(self.label, self.label_rect)
                surface.blit(self.data_label, self.data_label_rect)
        else:
            self.label_alpha = 0
            self.label_y_sin = 0
            self.label_flicker = 0
            self.label.set_alpha(self.label_alpha)

    def glow(self):
        pass

class Ability_Card_STORAGE(Ability_Card):
    def __init__(self, player, order):
        super().__init__(player, order)
        self.player = player
        self.true_order = order
        self.cos_spin = 0
        self.sin_shift = 90
        self.width = 55
        if player.player == 1:
            self.x_pos = 15 + order * 65
            self.center_pos = 15+65*2
        if player.player == 2:
            self.x_pos = 945 - order * 65
            self.center_pos = 945-65*2
        self.label_x_pos = self.x_pos
        self.label_y_sin = 0
        self.label_flicker = 0
        self.label_alpha = 0
        self.image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
        self.rect = self.image.get_rect(center=(self.x_pos, 720))

    def show(self, surface, player_ability_system, paddle, enemy, player_abilities):  # updates surface
        if arcade_menu.mode_screen_current == 0:
            ability = player_ability_system.deck[self.true_order]
        else:
            ability = player_ability_system.STORAGE_deck[self.true_order]

        self.card = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
        try:
            self.art = pygame.image.load(f"assets/game_ui/card_art/{ability}.png").convert_alpha()
        except FileNotFoundError:
            self.art = pygame.Surface((21, 21))
        self.cover = pygame.transform.scale(self.art, (self.rect.width, self.rect.height))
        self.hue = pygame.mask.from_surface(self.card)


        if self.true_order == len(player_ability_system.STORAGE_deck)-1 and player_ability_system.order <= 1:
            order = -1
        elif self.true_order == 0 and player_ability_system.order >= len(player_ability_system.STORAGE_deck)-2:
            order = len(player_ability_system.STORAGE_deck)
        else:
            order = self.true_order


        if 90 < self.cos_spin < 270:
            self.image = pygame.image.load("assets/game_ui/ability_chip_back.png").convert_alpha()
            self.image = pygame.transform.flip(self.image, True, False)
        else:
            self.image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
            self.image = pygame.transform.flip(self.image, False, False)

        if self.player.player == 1:
            self.x_pos = 15 + 65*2 + (order - player_ability_system.order) * 65
            self.label_x_pos = 15 + 65*2 + (order - player_ability_system.order) * 65
        if self.player.player == 2:
            self.x_pos = 945 - 65*2 - (order - player_ability_system.order) * 65
            self.label_x_pos = 945 - 65*2 - (order - player_ability_system.order) * 65

        self.rect.centerx = self.x_pos
        self.image.set_colorkey(((0, 255, 0)))



        if "!" in ability:
            self.image.set_alpha(255)

            hue_surface = (self.hue.to_surface(unsetcolor=(pygame.Color("white")), setcolor=(0, 0, 0, 0)))

        elif modifiers.ability_info_dict[ability][0] > (player_ability_system.ram_capacity-player_ability_system.ram_corrupted-player_ability_system.ram_allocated):
            self.image.set_alpha(100)
            hue_surface = (self.hue.to_surface(unsetcolor=(pygame.Color("grey10")), setcolor=(0, 0, 0, 0)))

        else:
            self.image.set_alpha(255)
            hue_surface = (self.hue.to_surface(unsetcolor=(pygame.Color(self.player.col)), setcolor=(0, 0, 0, 0)))

        try:
            if self.center_pos-70 <= self.x_pos <= self.center_pos+70:
                if 90 >= self.cos_spin or self.cos_spin >= 270:
                    surface.blit(self.cover, self.rect)
                    surface.blit(self.cover, self.rect)

                surface.blit(self.card, self.rect)
                surface.blit(hue_surface, self.rect)
            # surface.blit(self.card, self.rect)  # instead of player_ability_system.deck, change it to player_ability_system.STORAGE_deck
            # surface.blit(hue_surface, self.rect)
        except IndexError:
            pass



class Ram_Display:
    def __init__(self, paddle):
        self.free_bar = pygame.Surface((0,10))  # capacity - corrupted
        self.allocated_bar = pygame.Surface((0, 10))  # used
        self.paddle = paddle

        self.bar_border = pygame.Surface((20, 150))
        if self.paddle.player == 1:
            self.bar_border_rect = self.bar_border.get_rect(center = (25, 620))
        else:
            self.bar_border_rect = self.bar_border.get_rect(center=(935, 620))
    def update(self, capacity, allocated, corrupted, surface):
        self.capacity = capacity
        self.allocated = allocated
        self.corrupted = corrupted

        self.free_bar = pygame.Surface((10, (self.capacity-self.corrupted)*35))  # capacity - corrupted
        self.allocated_bar = pygame.Surface((10, self.allocated*35))  # used
        self.free_bar.fill(self.paddle.col)
        self.allocated_bar.fill("white")

        if self.capacity-self.corrupted-self.allocated == 0:
            self.data_display_col = "grey20"
        elif self.capacity-self.corrupted-self.allocated == 4:
            self.data_display_col = "white"
        else:
            self.data_display_col = self.paddle.col
        self.data_display = the_font1.render(f"{self.capacity-self.corrupted-self.allocated}GB", False, self.data_display_col)

        if self.paddle.player == 1:
            self.free_bar_rect = self.free_bar.get_rect(midbottom = (25, 690))
            self.allocated_bar_rect = self.allocated_bar.get_rect(midbottom=(25, 690))
            self.data_display_rect = self.data_display.get_rect(midbottom = (25, 530))
        else:
            self.free_bar_rect = self.free_bar.get_rect(midbottom=(935, 690))
            self.allocated_bar_rect = self.allocated_bar.get_rect(midbottom=(935, 690))
            self.data_display_rect = self.data_display.get_rect(midbottom=(935, 530))

        surface.blit(self.free_bar, self.free_bar_rect)
        surface.blit(self.allocated_bar, self.allocated_bar_rect)
        surface.blit(self.data_display, self.data_display_rect)
        pygame.draw.rect(surface, "grey20", self.bar_border_rect, 1)
class Ability_Splash:
    def __init__(self):
        self.splash_queue = queue.Queue()
        self.splash_state = False

        self.label_opacity = 255
        self.ability_name = ""
        self.col = "white"
        self.label = the_font3.render("", True, (0, 0, 0))
        self.label_rect = self.label.get_rect(center=(480, 360))

    def manage_queue(self):
        if self.splash_state == False:
            if not self.splash_queue.empty():
                self.ability_name = self.splash_queue.get()
                self.col = "white"  # get colour of player who initiates ability
                self.label_opacity = 255
                self.splash_state = True

    def splash(self, screen):
        if self.splash_state == True:
            self.label = the_font3.render(self.ability_name, True, self.col)
            self.label_outline = the_font3.render(self.ability_name, True, self.col)
            self.label_rect = self.label.get_rect(center=(480, 360))
            self.label.set_alpha(self.label_opacity)
            if self.label_opacity > 0:
                screen.blit(self.label, self.label_rect)
                self.label_opacity -= 10
            else:
                self.splash_state = False


class Score_Screen:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2
        self.p1_avatar = Avatar(1, p1.char, p1.col, 1.4, 280, 260)
        self.p2_avatar = Avatar(2, p2.char, p2.col, 1.4, 680, 260)
        self.comparator = ""
        self.background_sin_height = 180
        self.background = pygame.Surface((0, 0))
        self.background2 = pygame.Surface((0, 0))
        self.background3 = pygame.Surface((960, 720))
        self.background3.set_alpha(200)
        self.background_rect = self.background.get_rect(topleft=(0, 0))
        self.background2_rect = self.background2.get_rect(topleft=(0, 0))
        self.background3_rect = self.background.get_rect(topleft=(0, 0))
        self.comparator_surf = the_font3.render("", False, "white")
        self.comparator_rect = self.comparator_surf.get_rect(center=(495, 330))
        self.speaker_surf = the_font.render("", False, "white")
        self.speaker_rect = self.speaker_surf.get_rect(center=(480, 450))
        self.dialogue_surf = the_font.render("", False, "white")
        self.dialogue_rect = self.dialogue_surf.get_rect(center=(480, 480))
        self.winner = p1
        self.dialogue = ""
        self.text = ""
        self.typing_speed = pygame.time.get_ticks()

    def show_init(self, winner):
        self.background_sin_height = 0
        self.winner = winner
        if self.winner.player == 1:
            self.comparator = ">"
        else:
            self.comparator = "<"
        if self.winner.char == "Kakumei":
            self.speaker = "Doctor"
            self.speaker_col = "grey80"
        else:
            self.speaker = self.winner.char
            self.speaker_col = self.winner.col

        self.comparator_surf = the_font3.render(self.comparator, False, "white")
        self.comparator_rect = self.comparator_surf.get_rect(center=(495, 330))
        self.speaker_surf = the_font.render(f"- {self.speaker} -", False, self.speaker_col)
        self.speaker_rect = self.speaker_surf.get_rect(center=(480, 450))

        self.dialogue = ""
        self.text = taunts[self.winner.char][random.randint(0,len(taunts[self.winner.char]))-1]
        self.typing_cursor = 0
        self.typing_speed = pygame.time.get_ticks()

        self.comparator_blink_timer = 0

    def show(self, screen, current_time):
        if self.background_sin_height < 90:
            self.background_sin_height += 3

        if current_time - self.typing_speed > 12:
            if self.typing_cursor < len(self.text):
                self.typing_cursor += 1
            self.typing_speed = pygame.time.get_ticks()
            self.comparator_blink_timer += 1

        self.background = pygame.Surface((960, 400 * (math.sin(math.radians(self.background_sin_height))) ** 0.6))
        self.background2 = pygame.Surface((960, 405 * (math.sin(math.radians(self.background_sin_height))) ** 0.6))
        self.background.fill("black")
        self.background2.fill("white")
        self.background_rect = self.background.get_rect(center=(480, 360))
        self.background2_rect = self.background2.get_rect(center=(480, 360))
        # screen.blit(self.background3, self.background3_rect)
        # screen.blit(self.background2, self.background2_rect)
        # screen.blit(self.background, self.background_rect)
        # self.p1_avatar.scoring_display(screen, current_time, self.p1)
        # self.p2_avatar.scoring_display(screen, current_time, self.p2)
        # screen.blit(self.comparator_surf, self.comparator_rect)

    def run_blit(self, screen, current_time, round_active):
        if not round_active:
            screen.blit(self.background3, self.background3_rect)
        screen.blit(self.background2, self.background2_rect)
        screen.blit(self.background, self.background_rect)
        if not round_active:
            self.p1_avatar.scoring_display(screen, current_time, self.p1)
            self.p2_avatar.scoring_display(screen, current_time, self.p2)
            if (self.comparator_blink_timer % 2 == 0 and self.comparator_blink_timer > 12) or self.comparator_blink_timer > 20:
                screen.blit(self.comparator_surf, self.comparator_rect)

            self.dialogue = self.text[0:self.typing_cursor]
            self.dialogue_surf = the_font.render(self.dialogue, False, "white")
            self.text_surf = the_font.render(self.text, False, "white")
            self.text_rect = self.text_surf.get_rect(center=(480, 480))
            self.dialogue_rect = self.dialogue_surf.get_rect(center=(480, 480))
            self.dialogue_rect.x = self.text_rect.x
            screen.blit(self.speaker_surf, self.speaker_rect)
            screen.blit(self.dialogue_surf, self.dialogue_rect)

    def hide(self, screen, current_time):  # dupe of self.show(), except sin_height decreases
        if self.background_sin_height < 180:
            self.background_sin_height += 3
        self.background = pygame.Surface((960, 400 * (math.sin(math.radians(self.background_sin_height + 90)) + 1)))
        self.background2 = pygame.Surface((960, 405 * (math.sin(math.radians(self.background_sin_height + 90)) + 1)))
        self.background.fill("black")
        self.background2.fill("white")
        self.background_rect = self.background.get_rect(center=(480, 360))
        self.background2_rect = self.background2.get_rect(center=(480, 360))
        # screen.blit(self.background2, self.background2_rect)
        # screen.blit(self.background, self.background_rect)

class End_Screen:
    def __init__(self):
        self.reset()
    def reset(self):
        self.opacity = 200
        self.sin_value = 0
        self.end_signal = False
        self.end_counter = 0
    def show(self, p1, p2, screen):
        if p1.score > p2.score:
            winner = [p1, "P1"]
        else:
            winner = [p2, "P2"]
        if self.opacity < 255:
            self.opacity += 1
        text = the_font4.render(f"{(winner[0].char).upper()} WINS", False, "white")
        text_rect = text.get_rect(center = (480, 360-math.sin(math.radians(self.sin_value))*250))
        background = pygame.Surface((960, 720))
        background.set_alpha(self.opacity)
        screen.blit(background, (0,0))
        screen.blit(text, text_rect)

    def navigation_cue(self, screen):
        pass
    def results(self):
        if self.sin_value < 90:
            self.sin_value += 2

    def show_stats(self, screen, p1, p2):
        hits = the_font1.render("HITS", False, "white")
        data_collected = the_font1.render("DOWNLOADED", False, "white")
        data_used = the_font1.render("UPLOADED", False, "white")
        data_usage = the_font1.render("DATA USAGE", False, "white")
        hits_rect = hits.get_rect(center = (480, 260))
        data_collected_rect = data_collected.get_rect(center = (480, 300))
        data_used_rect = data_used.get_rect(center=(480, 340))
        data_usage_rect = data_used.get_rect(center=(480, 380))
        screen.blit(hits, hits_rect)
        screen.blit(data_collected, data_collected_rect)
        screen.blit(data_used, data_used_rect)
        screen.blit(data_usage, data_usage_rect)

        p1_hits = the_font1.render(f"{p1.hits}", False, p1.col)
        p2_hits = the_font1.render(f"{p2.hits}", False, p2.col)
        p1_hits_rect = p1_hits.get_rect(center = (280, 260))
        p2_hits_rect = p2_hits.get_rect(center=(680, 260))

        p1_data = the_font1.render(f"{p1.data_collected}GB", False, p1.col)
        p2_data = the_font1.render(f"{p2.data_collected}GB", False, p2.col)
        p1_data_rect = p1_data.get_rect(center=(280, 300))
        p2_data_rect = p2_data.get_rect(center=(680, 300))

        p1_data_used = the_font1.render(f"{p1.data_used}GB", False, p1.col)
        p2_data_used = the_font1.render(f"{p2.data_used}GB", False, p2.col)
        p1_data_used_rect = p1_data_used.get_rect(center=(280, 340))
        p2_data_used_rect = p2_data_used.get_rect(center=(680, 340))

        try:
            p1_data_usage_value = round((p1.data_used/p1.data_collected)*100)
        except ZeroDivisionError:
            p1_data_usage_value = 0

        try:
            p2_data_usage_value = round((p2.data_used/p2.data_collected)*100)
        except ZeroDivisionError:
            p2_data_usage_value = 0

        p1_data_usage = the_font1.render(f"{p1_data_usage_value}%", False, p1.col)
        p2_data_usage = the_font1.render(f"{p2_data_usage_value}%", False, p2.col)
        p1_data_usage_rect = p1_data_usage.get_rect(center=(280, 380))
        p2_data_usage_rect = p2_data_usage.get_rect(center=(680, 380))

        screen.blit(p1_hits, p1_hits_rect)
        screen.blit(p2_hits, p2_hits_rect)
        screen.blit(p1_data, p1_data_rect)
        screen.blit(p2_data, p2_data_rect)
        screen.blit(p1_data_used, p1_data_used_rect)
        screen.blit(p2_data_used, p2_data_used_rect)
        screen.blit(p1_data_usage, p1_data_usage_rect)
        screen.blit(p2_data_usage, p2_data_usage_rect)

        exit_prompt = the_font5.render("PRESS ENTER TO EXIT", True, "white")
        exit_prompt_rect = exit_prompt.get_rect(center=(480, 620))
        screen.blit(exit_prompt, exit_prompt_rect)

    def navigation(self, event, menu, engine, pauseUI):
        if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None, None):
            self.end_signal = True

