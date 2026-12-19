import math

import pygame, device_input

settings_interface = None
story_toggle = False
boss = None
boss_deck = []


def get_settings_interface(s):
    global settings_interface
    settings_interface = s


def story_mode_boss_fight_setup(stage):
    global current_mode, mode_screen_current, boss, story_toggle, player_management_p1_player, player_management_p2_player, player_management_current_column
    story_toggle = True
    current_mode = "player_management"
    mode_screen_current = 1  # set game mode to STORAGE
    player_management_p1_player = 0
    player_management_p2_player = 1
    player_management_current_column = 0
    boss = stage  # string of the character you are going against


graph = {"main": ["randomizer", "deck", "player_management"],
         "mod_select": ["char_select", "end", "player_management"],
         "randomizer": ["main", "player_management"],
         "deck": ["main", "player_management"],
         "player_management": ["randomizer", "deck", "char_select", "main", "mod_select"],
         "char_select": ["player_management", "paddle_select", "end", "mod_select"],
         "paddle_select": ["end", "char_select", "mod_select"],
         }

pygame.init()
transition_live = False
the_font2 = pygame.font.Font("fonts/ThinPixel.ttf", 48)
the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 55)
the_font4 = pygame.font.Font("fonts/numbers.ttf", 48)
the_font5 = pygame.font.Font("fonts/numbers.ttf", 55)
the_font6 = pygame.font.Font("fonts/ThinPixel.ttf", 35)
the_font7 = pygame.font.Font("fonts/numbers.ttf", 30)
current_mode = "main"
mode_screen_current = 0


class deck_wheel_card:
    def __init__(self, ability):
        self.ability = ability
        self.wheel_offset = 0
        self.rotation = 0.1

    def render(self, wheel_pos, surface, ability, col, x_pivot):
        if wheel_pos > self.wheel_offset:
            self.wheel_offset += self.rotation
        if wheel_pos < self.wheel_offset:
            self.wheel_offset -= self.rotation

        x_offset = math.sin(math.radians(0 + self.wheel_offset * 30))

        if -1 < x_offset < 1 and -3 < self.wheel_offset < 3:
            self.show(x_offset, surface, ability, col, x_pivot)

    def show(self, x_offset, surface, ability, col, x_pivot):
        chip_image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
        chip_image = pygame.transform.scale_by(chip_image, 2)
        rect = chip_image.get_rect(center=(x_pivot, 200))

        rect.width -= rect.width * abs(x_offset)
        rect.centerx = x_pivot + 180 * x_offset
        chip = pygame.transform.scale(chip_image, (rect.width, rect.height))
        try:
            cover_image = pygame.image.load(
                f"assets/game_ui/card_art/{ability}.png").convert_alpha()
        except FileNotFoundError:
            cover_image = pygame.Surface((21, 21))
        cover_image = pygame.transform.scale(cover_image, (rect.width, rect.height))
        cover_rect = cover_image.get_rect(center=(x_pivot, 200))
        cover_rect.width -= cover_rect.width * abs(x_offset)
        cover_rect.centerx = x_pivot + 190 * x_offset
        cover = pygame.transform.scale(cover_image, (cover_rect.width, cover_rect.height))
        chip.set_colorkey((0, 255, 0))
        hue = pygame.mask.from_surface(chip)

        surface.blit(chip, rect)

        chip.set_colorkey((0, 0, 0))
        cover.set_colorkey((0, 0, 0))

        shade_strength = abs(x_offset * 200)
        shade = pygame.mask.from_surface(chip)
        cover_shade = pygame.mask.from_surface(cover)
        surface.blit(shade.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(0, 0, 0, shade_strength)),
                     rect)
        chip_image.set_alpha(255)
        surface.blit(hue.to_surface(unsetcolor=(pygame.Color(col)), setcolor=(0, 0, 0, 0)),
                     rect)

        surface.blit(cover, cover_rect)


# MOD SELECT SCREEN VARIABLES ---------------------------------------------------------------------------------------
ability_info_dict = None
mod_select_rows = 0
mod_select_columns = 6
mod_select_remainder = 0
mod_layout = []
p1_mod_select = [0, 0]
p2_mod_select = [5, 0]
mod_select_delay = 0
mod_select_ready_timer = 0

p1_mod_select_current_option = "BORDERLESS"
p2_mod_select_current_option = "BORDERLESS"

p1_deck_selected = False
p2_deck_selected = False
p1_mod_select_section = 2
p2_mod_select_section = 2
deck_creation = False

p1_deck = [deck_wheel_card("empty")]
p2_deck = [deck_wheel_card("empty")]
p1_deck_data = 0
p2_deck_data = 0
p1_deck_wheel_cursor = 0
p2_deck_wheel_cursor = 0


def get_mods(m):
    global ability_info_dict
    ability_info_dict = m
    mods = list(dict(m).keys())
    global mod_select_rows, mod_select_columns, mod_select_remainder
    mod_select_rows = len(mods) // mod_select_columns
    mod_select_remainder = len(mods) % mod_select_columns
    global mod_layout
    for x in range(mod_select_rows):
        mod_layout.append([])
    for x in range(len(mods)):
        mod_layout[(x) // mod_select_columns].append(
            mods[x])  # appends each character to a row until it is full, then moving to the next one, so on


# CHAR SELECT SCREEN VARIABLES ---------------------------------------------------------------------------------------
chars = None
char_select_rows = 0
char_select_columns = 3
char_select_remainder = 0
char_layout = []
p1_char_select = [0, 0]
p2_char_select = [1, 0]
p1_char_selected = False
p2_char_selected = False
char_select_delay = 0
char_select_ready_timer = 0
char_shade_opacity = 0
char_selection = False

end_timer = 0


def get_chars(c):
    global chars
    chars = dict(c)
    chars.pop("GameBoy")
    global char_select_rows, char_select_columns, char_select_remainder
    char_select_rows = len(chars) // char_select_columns + 1
    char_select_remainder = len(chars) % char_select_columns
    names = []
    for name in chars.keys():
        names.append(name)
    global char_layout
    for x in range(char_select_rows):
        char_layout.append([])

    for x in range(len(chars)):
        char_layout[(x) // char_select_columns].append(
            names[x])  # appends each character to a row until it is full, then moving to the next one, so on


class Small_Button:
    def __init__(self, x_pos, y_pos, label, value, value2, index):
        self.name = label
        self.index = index
        self.width = 600
        self.height = 20
        self.box = pygame.Surface((self.width, self.height))
        self.true_y_pos = y_pos
        self.border_x_pos = x_pos
        self.border_y_pos = y_pos
        self.border_x = self.box.get_width()
        self.border_y = self.box.get_height()
        self.label = the_font2.render(label, True, (255, 255, 255))
        self.rect = self.box.get_rect(center=(x_pos, y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.midleft))
        try:
            try:
                self.set_value(value, value2)
            except:
                self.set_value(value)
        except:
            pass
        self.set_visual()

    def highlight(self):
        self.box.fill("grey10")
        self.box.set_alpha(255)
        self.border_x += 5
        self.border_rect.width += 5
        if self.border_x > self.width + 30:
            self.border_x = self.width + 30
            self.border_rect.width = self.width + 30
        self.border_y += 5
        self.border_rect.height += 5
        if self.border_y > self.height + 30:
            self.border_y = self.height + 30
            self.border_rect.height = self.height + 30

    def unhighlight(self):
        self.box.set_alpha(0)
        self.border_x -= 10
        self.border_rect.width -= 10
        if self.border_x < self.width:
            self.border_x = self.width
            self.border_rect.width = self.width
        self.border_y -= 10
        self.border_rect.height -= 10
        if self.border_y < self.height:
            self.border_y = self.height
            self.border_rect.height = self.height
        else:
            pass

    def state(self, grid_location):
        pass

    def show(self, screen, column, options):
        screen.blit(self.box, self.rect)
        screen.blit(self.label, self.label_rect)
        self.border_rect = pygame.Rect(self.rect.left, self.rect.top, self.border_x, self.border_y)
        self.border_rect.center = self.rect.center
        # pygame.draw.rect(screen, "white",(self.border_rect), 3)
        if (len(options) - 1) >= column >= 0:
            if options[column][0] == self.name:
                if options[column][0] == "config":
                    if self.name2 == column:
                        self.highlight()
                        pygame.draw.rect(screen, "white", (self.border_rect), 3)
                    else:
                        self.unhighlight()
                        if self.border_y > self.height:
                            pygame.draw.rect(screen, "white", (self.border_rect), 3)
                else:
                    self.highlight()
                    pygame.draw.rect(screen, "white", (self.border_rect), 3)
            else:
                self.unhighlight()
                if self.border_y > self.height:
                    pygame.draw.rect(screen, "white", (self.border_rect), 3)
        else:
            self.unhighlight()
            if self.border_y > self.height:
                pygame.draw.rect(screen, "white", (self.border_rect), 3)


class Button_Button(Small_Button):
    def set_value(self, value):
        self.value = value

    def functionality(self, event, option_values, current_row):
        # self.scroll()
        if current_row == self.index:

            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):
                navigate_to(self.value)

    def set_visual(self):
        pass

    def visual(self, screen, option_values, current_row):
        pass


class Toggle_Button(Small_Button):
    def set_value(self, value):
        self.value = value

    def functionality(self, event, option_values, current_row):
        # self.scroll()
        if current_row == self.index:

            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):
                if self.value == True:
                    option_values[self.index] = False
                    self.value = option_values[self.index]
                else:
                    option_values[self.index] = True
                    self.value = option_values[self.index]

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        self.toggle = pygame.Surface((30, 30))
        self.toggle_rect = self.toggle.get_rect(center=(770, self.border_y_pos))

    def visual(self, screen, option_values, current_row):
        screen.blit(self.toggle, self.toggle_rect)
        if option_values[self.index]:
            self.toggle.fill("white")
        else:
            self.toggle.fill("grey5")


class Radio_Button(Small_Button):
    def set_value(self, value):
        self.options = value
        self.order = 0
        self.value = self.options[self.order]

    def functionality(self, event, option_values, current_row):
        # self.scroll()
        if current_row == self.index:

            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                self.order += 1

            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                self.order -= 1
            if self.order >= len(self.options):
                self.order = 0
            if self.order <= -1:
                self.order = len(self.options) - 1

            option_values[self.index] = self.options[self.order]
            self.value = option_values[self.index]

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        pass

    def visual(self, screen, option_values, current_row):
        self.option = the_font2.render(f"{option_values[self.index]}", True, (255, 255, 255))
        self.option_rect = self.option.get_rect(midright=(770, self.border_y_pos))
        screen.blit(self.option, self.option_rect)


class Slider_Button(Small_Button):
    def set_value(self, value, max):
        self.max = max
        self.value = value

    def functionality(self, event, option_values, current_row):
        # self.scroll()
        if current_row == self.index:
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                option_values[self.index] += 1
            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                option_values[self.index] -= 1

            if option_values[self.index] > self.max:
                option_values[self.index] = 0
            if option_values[self.index] < 0:
                option_values[self.index] = self.max
            self.value = option_values[self.index]

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        self.bar = pygame.Surface((200, 20))
        self.bar.fill("grey5")
        self.bar_rect = self.bar.get_rect(midright=(780, self.border_y_pos))
        self.meter = pygame.Surface(((200 / self.max) * self.value, 20))
        self.meter_rect = self.bar_rect.topleft

    def visual(self, screen, option_values, current_row):
        self.meter = pygame.Surface(((200 / self.max) * option_values[self.index], 20))
        self.meter.fill("white")
        screen.blit(self.bar, self.bar_rect)
        screen.blit(self.meter, self.meter_rect)


def create_buttons(button_list, options, option_values):
    x_pos = 480
    y_pos = 150
    index = 0
    for o in options:
        if o[1] == "toggle":
            button_list.append(Toggle_Button(x_pos, y_pos, o[0], o[2], None, index))
        elif o[1] == "slider":
            button_list.append(Slider_Button(x_pos, y_pos, o[0], o[2], o[3], index))
        elif o[1] == "radio":
            button_list.append(Radio_Button(x_pos, y_pos, o[0], o[2], None, index))
        elif o[1] == "button":
            button_list.append(Button_Button(x_pos, y_pos, o[0], o[2], None, index))
        y_pos += 50
        index += 1
        try:
            option_values.append(o[2][0])
        except:
            try:
                option_values.append(o[2])
            except:
                option_values.append(None)


randomizer_options = [
    ["Health Percentage", "radio", ["100%", "10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%"]],
    ["Scoring Damage", "radio", ["10%", "5%"]],
]

randomizer_buttons = []
randomizer_values = []

deck_options = [
    ["Health Percentage", "radio", ["100%", "10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%"]],
    ["Scoring Damage", "radio", ["10%", "5%"]],
]

deck_buttons = []
deck_values = []

create_buttons(randomizer_buttons, randomizer_options, randomizer_values)
create_buttons(deck_buttons, deck_options, deck_values)


# Screen State Manager!!!---------------------------------------------------------------------------------------
def enter(menu):
    global player_management_current_row, randomizer_current_row, deck_current_row
    global p1_char_selected, p2_char_selected, char_select_delay, char_selection
    global story_toggle
    if current_mode == "main":
        story_toggle = False
        if mode_screen_current == 0:
            navigate_to("randomizer")
            randomizer_current_row = -2
        if mode_screen_current == 1:
            navigate_to("deck")
            deck_current_row = -2
    if current_mode == "randomizer":
        if randomizer_current_row == -1:
            navigate_to("main")
            # if 0 < randomizer_current_row < len(randomizer_options):                       # NO NEED, BECAUSE button_button uses navigate_to("mod_select")
            #     if randomizer_options[randomizer_current_row][0] == "Select Mods":
            #         global mod_select_delay
            #         mod_select_delay = 0
        if randomizer_current_row == len(randomizer_options):
            navigate_to("player_management")
            use_set_devices_from_settings()
            player_management_current_row = -1
    if current_mode == "deck":
        if deck_current_row == -1:
            navigate_to("main")
        if deck_current_row == len(deck_options):
            navigate_to("player_management")
            use_set_devices_from_settings()
            player_management_current_row = -1
    if current_mode == "player_management":
        if player_management_current_row == 3:
            if story_toggle:
                mod_select_setup()
            else:
                navigate_to("char_select")
                p1_char_selected = False
                p2_char_selected = False
                char_select_delay = 0
                char_selection = True
        if player_management_current_row == 0:
            if story_toggle:
                navigate_to("main")
                menu.navigate_to("story")
                story_toggle = False
            else:
                if mode_screen_current == 0:
                    navigate_to("randomizer")
                    randomizer_current_row = -2
                else:
                    navigate_to("deck")
                    deck_current_row = -2


def escape(menu):
    global char_selection, story_toggle
    if current_mode == "main":
        menu.navigate_to("main")
        menu.menu_state = 1
    if current_mode == "randomizer" or current_mode == "deck":
        navigate_to("main")
    if current_mode == "player_management":
        if not player_management_device_selection:
            if story_toggle:
                navigate_to("main")
                menu.navigate_to("story")
                story_toggle = False
            if mode_screen_current == 0:
                navigate_to("randomizer")
            else:
                navigate_to("deck")
    if current_mode == "char_select":
        global p1_char_selected, p2_char_selected
        if not p1_char_selected and not p2_char_selected and char_selection:
            navigate_to("player_management")
    if current_mode == "mod_select":
        global p1_deck_selected, p2_deck_selected
        if not p1_deck_selected and not p2_deck_selected and deck_creation:
            if story_toggle:
                navigate_to("player_management")
            else:
                global char_select_delay
                navigate_to("char_select")
                p1_char_selected = False
                p2_char_selected = False
                char_select_delay = 0
                char_selection = True


def navigate_to(
        section):  # searches if section is an adjacent node to the current mode, and sets it to the new current mode if so
    global current_mode, transition_live, transition_opacity
    if section in graph.get(current_mode, []):
        transition_live = True  # add a transition sequence between section changes in here
        transition_opacity = 255
        current_mode = section


transition_surface = pygame.surface.Surface((960, 720))
transition_opacity = 0


def transition(surface):
    global transition_opacity
    transition_surface.set_alpha(transition_opacity)
    if transition_live:
        surface.blit(transition_surface, (0, 0))
        if transition_opacity > 0:
            transition_opacity -= 20
            if transition_opacity < 0:
                transition_opacity = 0


def run(event, engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, modifiers):
    if current_mode == "main":
        mode_screen(event)
    if current_mode == "randomizer":
        randomizer_screen(event)
    if current_mode == "deck":
        deck_screen(event)
    if current_mode == "mod_select":
        mod_screen(event, modifiers)
        global mod_select_delay
        if mod_select_delay < 1:
            mod_select_delay += 1
    if current_mode == "player_management":
        player_screen(event)
    if current_mode == "char_select":
        char_screen(event)
        global char_select_delay
        if char_select_delay < 1:
            char_select_delay += 1
    if current_mode == "end":
        end_screen(event, engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, mode_screen_current)


def display(surface, p1, p2, modifiers):
    if current_mode == "main":
        display_mode_screen(surface)
    if current_mode == "randomizer":
        display_randomizer_screen(surface)
    if current_mode == "deck":
        display_deck_screen(surface)
    if current_mode == "mod_select":
        display_mod_screen(surface, p1, p2, 0.6, 90, 75, modifiers)
    if current_mode == "player_management":
        display_player_screen(surface, p1, p2)
    if current_mode == "char_select":
        display_char_screen(surface, p1, p2, 0.6, 72, 60)
    transition(surface)
    if current_mode == "end":
        display_end_screen(surface)


# Mode_Select-------------------------------------------------------------------------------------------------

def mode_screen(event):
    global mode_screen_current
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        if mode_screen_current < 1:
            mode_screen_current += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        if mode_screen_current > 0:
            mode_screen_current -= 1


def display_mode_screen(surface):
    randomizer_logo = pygame.image.load("assets/arcade_ui/randomizer_logo.png").convert_alpha()
    randomizer_logo = pygame.transform.scale(randomizer_logo, (300, 300))
    randomizer_logo.set_alpha(100)
    randomizer_logo_rect = randomizer_logo.get_rect(center=(180, 180))
    surface.blit(randomizer_logo, randomizer_logo_rect)
    loadout_logo = pygame.image.load("assets/arcade_ui/loadout_logo.png").convert_alpha()
    loadout_logo = pygame.transform.scale(loadout_logo, (300, 300))
    loadout_logo.set_alpha(100)
    loadout_logo_rect = loadout_logo.get_rect(center=(180, 540))
    surface.blit(loadout_logo, loadout_logo_rect)

    randomizer_label = the_font5.render("CACHE", False, "white")
    randomizer_label_rect = randomizer_label.get_rect(center=(180, 180))
    surface.blit(randomizer_label, randomizer_label_rect)

    loadout_label = the_font5.render("STORAGE", False, "white")
    loadout_label_rect = loadout_label.get_rect(center=(180, 540))
    surface.blit(loadout_label, loadout_label_rect)

    randomizer_description = the_font6.render(f"PLAY WITH EVERY ABILITY IN PONG 2's MEMORY", False, "white")
    randomizer_description_rect = randomizer_description.get_rect(midright=(860, 180))

    loadout_description = the_font6.render(f"BUILD YOUR DISK DRIVE FROM PONG 2's ABILITIES", False, "white")
    loadout_description_rect = loadout_description.get_rect(midright=(860, 540))

    mode_screen_shade = pygame.surface.Surface((960, 360))
    mode_screen_shade.set_alpha(200)
    global mode_screen_current
    if mode_screen_current == 0:
        surface.blit(mode_screen_shade, (0, 360))
        surface.blit(randomizer_description, randomizer_description_rect)
    else:
        surface.blit(mode_screen_shade, (0, 0))
        surface.blit(loadout_description, loadout_description_rect)

    splitting_line = pygame.surface.Surface((960, 1))
    splitting_line.fill("white")
    surface.blit(splitting_line, (0, 360))
    device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)


# Player_Management-------------------------------------------------------------------------------------------------
player_management_current_row = -1
player_management_current_column = 0
player_management_device_selection = False
player_management_p1_player = 0
player_management_p2_player = 0
player_management_p1_device = 0
player_management_p2_device = 0
portrait_fps = 0
portrait_frame = 0


def player_screen(event):
    global player_management_current_row, player_management_current_column, player_management_device_selection, player_management_p1_player, player_management_p2_player
    global player_management_p1_device, player_management_p2_device

    if not player_management_device_selection:
        if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
            player_management_current_row += 1
            if player_management_current_row == 2:
                if player_management_current_column == 0 and player_management_p1_player == 1 or player_management_current_column == 1 and player_management_p2_player == 1:
                    player_management_current_row += 1
        if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                    [1, -0.4], None):
            player_management_current_row -= 1
            if player_management_current_row == 2:
                if player_management_current_column == 0 and player_management_p1_player == 1 or player_management_current_column == 1 and player_management_p2_player == 1:
                    player_management_current_row -= 1

        if player_management_current_row == 1 or (
                player_management_current_row == 2 and player_management_p1_player == 0 and player_management_p2_player == 0):
            if not story_toggle:
                if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                            [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [1, 0.4], None):
                    player_management_current_column += 1
                if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                            [pygame.CONTROLLER_BUTTON_DPAD_LEFT],
                                                            [1, -0.4], None):
                    player_management_current_column -= 1
    else:
        if player_management_current_row == 1:  # CHOOSE HUMAN OR AI FOR P1 OR P2
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [1, 0.4], None):
                if player_management_current_column == 0:
                    player_management_p1_player += 1
                if player_management_current_column == 1:
                    player_management_p2_player += 1
            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT],
                                                        [1, -0.4], None):
                if player_management_current_column == 0:
                    player_management_p1_player -= 1
                if player_management_current_column == 1:
                    player_management_p2_player -= 1
            if player_management_p1_player > 1:
                player_management_p1_player = 0
            if player_management_p1_player < 0:
                player_management_p1_player = 1
            if player_management_p2_player > 1:
                player_management_p2_player = 0
            if player_management_p2_player < 0:
                player_management_p2_player = 1


        if player_management_current_row == 2:  # CHOOSE DEVICE FOR HUMAN P1 OR HUMAN P2
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [1, 0.4], None):
                if player_management_current_column == 0:
                    player_management_p1_device += 1
                if player_management_current_column == 1:
                    player_management_p2_device += 1
            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT],
                                                        [1, -0.4], None):
                if player_management_current_column == 0:
                    player_management_p1_device -= 1
                if player_management_current_column == 1:
                    player_management_p2_device -= 1

            if player_management_p1_device > len(device_input.device_manager.joystick_names) - 1:
                player_management_p1_device = 0
            if player_management_p1_device < 0:
                player_management_p1_device = len(device_input.device_manager.joystick_names) - 1
            if player_management_p2_device > len(device_input.device_manager.joystick_names) - 1:
                player_management_p2_device = 0
            if player_management_p2_device < 0:
                player_management_p2_device = len(device_input.device_manager.joystick_names) - 1


        if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE], [pygame.CONTROLLER_BUTTON_BACK], None,
                                                    None):
            player_management_device_selection = False
            set_players_and_devices()

    if player_management_current_row > 3:
        player_management_current_row = 0
    if player_management_current_row < 0:
        player_management_current_row = 3

    if player_management_current_column > 1:
        player_management_current_column = 0
    if player_management_current_column < 0:
        player_management_current_column = 1

    if player_management_current_row == 2 or player_management_current_row == 1:

        if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                    None):
            if not player_management_device_selection:
                if player_management_current_row == 2 and (
                        player_management_current_column == 0 and player_management_p1_player == 0 or player_management_current_column == 1 and player_management_p2_player == 0) or (
                        player_management_current_row == 1 and not story_toggle):
                    player_management_device_selection = True
            else:
                player_management_device_selection = False
                set_players_and_devices()


def use_set_devices_from_settings():
    global player_management_p1_device, player_management_p2_device
    player_management_p1_device = device_input.device_manager.joystick_names.index(
        settings_interface.saved_input_settings[0])
    player_management_p2_device = device_input.device_manager.joystick_names.index(
        settings_interface.saved_input_settings[1])


def display_player_screen(surface, p1, p2):
    if player_management_current_row == 3:
        confirm_button_col = "white"
    else:
        confirm_button_col = "grey30"
    confirm_button_surface = the_font2.render("CONFIRM", False, confirm_button_col)
    confirm_button_rect = confirm_button_surface.get_rect(center=(480, 640))
    surface.blit(confirm_button_surface, confirm_button_rect)

    if player_management_current_row == 0:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)

    if story_toggle:
        p1_x = 412
        p1_centerx = 485
    else:
        p1_x = 200
        p1_centerx = 273
    display_player_portrait(chars[char_layout[p1_char_select[1]][p1_char_select[0]]][0], p1_x, 200, 1.5, surface,
                            p1.col, portrait_frame, False)  # PORTRAIT DISPLAY PLAYER 1
    if not story_toggle:
        display_player_portrait(chars[char_layout[p2_char_select[1]][p2_char_select[0]]][0], 625, 200, 1.5, surface,
                                p2.col, portrait_frame, True)  # PORTRAIT DISPLAY PLAYER 2

    player_types = ["HUMAN", "AI"]
    p1_player_button_col = "grey30"
    p2_player_button_col = "grey30"
    p1_player = player_types[player_management_p1_player]
    p2_player = player_types[player_management_p2_player]
    p1_device_button_col = "grey30"
    p2_device_button_col = "grey30"
    p1_device = device_input.device_manager.joystick_names[player_management_p1_device]
    p2_device = device_input.device_manager.joystick_names[player_management_p2_device]

    if player_management_current_row == 1:
        if player_management_current_column == 0:
            p1_player_button_col = "white"
            if player_management_device_selection:
                p1_player = f"< {player_types[player_management_p1_player]} >"
        if player_management_current_column == 1:
            p2_player_button_col = "white"
            if player_management_device_selection:
                p2_player = f"< {player_types[player_management_p2_player]} >"
    p1_player_button = the_font4.render(p1_player, False, p1_player_button_col)
    p1_player_button_rect = p1_player_button.get_rect(center=(p1_centerx, 400))
    surface.blit(p1_player_button, p1_player_button_rect)
    p2_player_button = the_font4.render(p2_player, False, p2_player_button_col)
    p2_player_button_rect = p2_player_button.get_rect(center=(698, 400))
    if not story_toggle:
        surface.blit(p2_player_button, p2_player_button_rect)

    if player_management_current_row == 2:
        if player_management_current_column == 0:
            p1_device_button_col = "white"
            if player_management_device_selection:
                p1_device = f"< {device_input.device_manager.joystick_names[player_management_p1_device]} >"
        if player_management_current_column == 1:
            p2_device_button_col = "white"
            if player_management_device_selection:
                p2_device = f"< {device_input.device_manager.joystick_names[player_management_p2_device]} >"
    p1_device_button = the_font2.render(p1_device, False, p1_device_button_col)
    p1_device_button_rect = p1_device_button.get_rect(center=(p1_centerx, 450))
    if player_management_p1_player == 0:
        surface.blit(p1_device_button, p1_device_button_rect)
    p2_device_button = the_font2.render(p2_device, False, p2_device_button_col)
    p2_device_button_rect = p2_device_button.get_rect(center=(698, 450))
    if player_management_p2_player == 0 and not story_toggle:
        surface.blit(p2_device_button, p2_device_button_rect)
    device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)


def set_players_and_devices():
    global settings_interface
    device_input.p1_controls.save_controller_id(
        device_input.device_manager.joystick_names[player_management_p1_device][0])
    device_input.p2_controls.save_controller_id(
        device_input.device_manager.joystick_names[player_management_p2_device][0])


# Randomizer_Screen-------------------------------------------------------------------------------------------------


randomizer_current_row = -2


def randomizer_screen(event):
    global randomizer_current_row
    for x in randomizer_buttons:
        x.functionality(event, randomizer_values, randomizer_current_row)
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        randomizer_current_row += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        randomizer_current_row -= 1
    if randomizer_current_row > len(randomizer_options):
        randomizer_current_row = -1
    if randomizer_current_row < -1:
        randomizer_current_row = len(randomizer_options)


def display_randomizer_screen(surface):
    for x in randomizer_buttons:
        x.show(surface, randomizer_current_row, randomizer_options)
        x.visual(surface, randomizer_values, randomizer_current_row)
    randomizer_title_surface = the_font4.render("CACHE", False, "white")
    randomizer_title_rect = randomizer_title_surface.get_rect(center=(480, 70))
    surface.blit(randomizer_title_surface, randomizer_title_rect)
    if randomizer_current_row == len(randomizer_options):
        confirm_button_col = "white"
    else:
        confirm_button_col = "grey30"
    confirm_button_surface = the_font2.render("CONFIRM", False, confirm_button_col)
    confirm_button_rect = confirm_button_surface.get_rect(center=(480, 640))
    surface.blit(confirm_button_surface, confirm_button_rect)

    if randomizer_current_row == -1:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)
    device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)


# Deck_Screen-------------------------------------------------------------------------------------------------


deck_current_row = -2


def deck_screen(event):
    global deck_current_row
    for x in deck_buttons:
        x.functionality(event, deck_values, deck_current_row)
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        deck_current_row += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        deck_current_row -= 1
    if deck_current_row > len(deck_options):
        deck_current_row = -1
    if deck_current_row < -1:
        deck_current_row = len(deck_options)


def display_deck_screen(surface):
    for x in deck_buttons:
        x.show(surface, deck_current_row, deck_options)
        x.visual(surface, deck_values, deck_current_row)
    deck_title_surface = the_font4.render("STORAGE", False, "white")
    deck_title_rect = deck_title_surface.get_rect(center=(480, 70))
    surface.blit(deck_title_surface, deck_title_rect)
    if deck_current_row == len(deck_options):
        confirm_button_col = "white"
    else:
        confirm_button_col = "grey30"
    confirm_button_surface = the_font2.render("CONFIRM", False, confirm_button_col)
    confirm_button_rect = confirm_button_surface.get_rect(center=(480, 640))
    surface.blit(confirm_button_surface, confirm_button_rect)

    if deck_current_row == -1:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)

    device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)


# Mod_Select-------------------------------------------------------------------------------------------------

def mod_select_setup():
    global deck_creation, p1_deck_selected, p2_deck_selected, mod_select_delay, p1_mod_select_section, p2_mod_select_section, p1_deck, p2_deck, p1_deck_wheel_cursor, p2_deck_wheel_cursor
    deck_creation = True
    navigate_to("mod_select")
    p1_deck_selected = False
    p2_deck_selected = False
    p1_mod_select_section = 2
    p2_mod_select_section = 2
    p1_deck = [deck_wheel_card("empty")]
    p2_deck = [deck_wheel_card("empty")]
    p1_deck_wheel_cursor = 0
    p2_deck_wheel_cursor = 0
    mod_select_delay = 0
    deck_creation = True

def mod_screen(event, modifiers):
    # global mod_select_delay
    # if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
    #                                             [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
    #     p1_mod_select[1] -= 1
    #     if p1_mod_select[1] < 0:
    #         if len(mod_layout[-1]) - 1 < p1_mod_select[0]:  # if next slot doesn't exist above
    #             p1_mod_select[1] = mod_select_rows - 2  # skip a row
    #         else:
    #             p1_mod_select[1] = mod_select_rows - 1  # move to next row
    # if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
    #
    #                                             [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
    #     p1_mod_select[1] += 1
    #     if p1_mod_select[1] > mod_select_rows - 1:  # if at bottom of grid
    #         p1_mod_select[1] = 0  # move to top
    #     if len(mod_layout[p1_mod_select[1]]) - 1 < p1_mod_select[0]:  # if next slot doesn't exist below
    #         p1_mod_select[1] = 0  # move to top
    # if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
    #                                             [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
    #     p1_mod_select[0] -= 1
    #     if p1_mod_select[0] < 0:
    #         p1_mod_select[0] = len(mod_layout[p1_mod_select[1]]) - 1
    # if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
    #                                             [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
    #     p1_mod_select[0] += 1
    #     if p1_mod_select[0] > len(mod_layout[p1_mod_select[1]]) - 1:
    #         p1_mod_select[0] = 0
    #
    global p1_mod_select_current_option, p2_mod_select_current_option
    p1_mod_select_current_option = mod_layout[p1_mod_select[1]][p1_mod_select[0]]
    p2_mod_select_current_option = mod_layout[p2_mod_select[1]][p2_mod_select[0]]

    # LIVE calculation of max GB in a deck
    global p1_deck, p2_deck, p1_deck_data, p2_deck_data
    p1_deck_data = 0
    for card in p1_deck:
        try:
            p1_deck_data += (modifiers.ability_info_dict[card.ability][0])
        except KeyError:
            pass
    p2_deck_data = 0
    for card in p2_deck:
        try:
            p2_deck_data += (modifiers.ability_info_dict[card.ability][0])
        except KeyError:
            pass
    global p1_deck_selected, p2_deck_selected, mod_select_ready_timer, deck_creation, mod_select_delay, p1_mod_select_section, p2_mod_select_section, p1_deck_wheel_cursor, p2_deck_wheel_cursor

    if deck_creation:
        if player_management_p1_player == 0 and player_management_p2_player == 0:  # If both players are HUMAN
            mod_select_navigation(device_input.p1_controls, p1_mod_select, p1_deck_selected, "p1", event)
            mod_select_navigation(device_input.p2_controls, p2_mod_select, p2_deck_selected, "p2", event)
        else:  # If one or more players are AI, do sequential character picking
            if not p1_deck_selected:
                sequential_mod_select_navigation(p1_mod_select, p1_deck_selected, "p1", event)
            if p1_deck_selected:
                if not story_toggle:
                    sequential_mod_select_navigation(p2_mod_select, p2_deck_selected, "p2", event)
            if p1_deck_selected and not p2_deck_selected:
                if mod_select_delay >= 1:
                    if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE],
                                                                [pygame.CONTROLLER_BUTTON_BACK], None,
                                                                None):
                        p1_deck_selected = False
                        p1_deck_wheel_cursor = len(
                            p1_deck) - 1  # moves cursor back to "empty" placeholder card for roster picking
                        p1_mod_select_section = 2
                        mod_select_delay = 0
                        p2_deck_wheel_cursor = 0
                        p2_deck = [deck_wheel_card("empty")]
            if p2_deck_selected:
                if mod_select_delay >= 1:
                    if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE],
                                                                [pygame.CONTROLLER_BUTTON_BACK], None,
                                                                None):
                        p2_deck_selected = False
                        p2_deck_wheel_cursor = 0
                        p2_mod_select_section = 2
                        mod_select_delay = 0
                        if story_toggle:
                            p1_deck_selected = False
                            p1_deck_wheel_cursor = len(
                                p1_deck) - 1  # moves cursor back to "empty" placeholder card for roster picking
                            p1_mod_select_section = 2
                            mod_select_delay = 0
                            p2_deck_wheel_cursor = 0
                            p2_deck = [deck_wheel_card("empty")]





    else:
        navigate_to("end")

    if p1_deck_selected and p2_deck_selected:
        mod_select_ready_timer += 1
    else:
        mod_select_ready_timer = 0
    if mod_select_ready_timer >= 90 and mode_screen_current == 0 or mod_select_ready_timer >= 45 and mode_screen_current == 1:
        deck_creation = False


def display_mod_screen(surface, p1, p2, card_scale, x_spacing, y_spacing, modifiers):
    x_offset = (960 - (card_scale * 90 * mod_select_columns + (x_spacing - card_scale * 90) * (
            mod_select_columns - 1))) / 2  # formula calculating size of roster to x-center it
    for row in range(len(mod_layout)):
        for mod in range(len(mod_layout[row])):
            display_mod_card(f"assets/game_ui/card_art/{mod_layout[row][mod]}.png", x_offset + x_spacing * mod,
                             470 + y_spacing * row,
                             card_scale, surface, mod_layout[row][mod])

    if story_toggle:
        p1_centerx = 480
    else:
        p1_centerx = 240

    if p1_mod_select_section == 2:
        p1_current_ability = p1_mod_select_current_option
    else:
        p1_current_ability = p1_deck[p1_deck_wheel_cursor].ability
    if p1_mod_select_section == 1:
        p1_current_mod_text_col = "grey20"
    else:
        p1_current_mod_text_col = "white"

    if p2_mod_select_section == 2:
        p2_current_ability = p2_mod_select_current_option
    else:
        p2_current_ability = p2_deck[p2_deck_wheel_cursor].ability
    if p2_mod_select_section == 1:
        p2_current_mod_text_col = "grey20"
    else:
        p2_current_mod_text_col = "white"

    p1_current_mod_text = the_font4.render(p1_current_ability, False, p1_current_mod_text_col)
    p1_current_mod_text_rect = p1_current_mod_text.get_rect(center=(p1_centerx, 370))
    surface.blit(p1_current_mod_text, p1_current_mod_text_rect)
    try:
        p1_current_mod_description = the_font6.render(modifiers.ability_info_dict[p1_current_ability][1],
                                                      False, p1_current_mod_text_col)
        p1_current_mod_properties = the_font6.render(
            f"{modifiers.ability_info_dict[p1_current_ability][0]} GB | {modifiers.ability_info_dict[p1_current_ability][2]}",
            False, p1_current_mod_text_col)
        p1_current_mod_description_rect = p1_current_mod_description.get_rect(midtop=(p1_centerx, 400))
        p1_current_mod_properties_rect = p1_current_mod_properties.get_rect(midtop=(p1_centerx, 50))
        surface.blit(p1_current_mod_description, p1_current_mod_description_rect)
        surface.blit(p1_current_mod_properties, p1_current_mod_properties_rect)
    except KeyError:  # bug where mod_select_current_option is not assigned a string value in mod_screen() before this function --> leads to calling a key that doens't exist in ability_info_dict
        pass

    p2_current_mod_text = the_font4.render(p2_current_ability, False, p2_current_mod_text_col)
    p2_current_mod_text_rect = p2_current_mod_text.get_rect(center=(720, 370))
    if not story_toggle:
        surface.blit(p2_current_mod_text, p2_current_mod_text_rect)
    try:
        p2_current_mod_description = the_font6.render(modifiers.ability_info_dict[p2_current_ability][1],
                                                      False, p2_current_mod_text_col)
        p2_current_mod_properties = the_font6.render(
            f"{modifiers.ability_info_dict[p2_current_ability][0]} GB | {modifiers.ability_info_dict[p2_current_ability][2]}",
            False, p2_current_mod_text_col)
        p2_current_mod_description_rect = p2_current_mod_description.get_rect(midtop=(720, 400))
        p2_current_mod_properties_rect = p2_current_mod_properties.get_rect(midtop=(720, 50))
        if not story_toggle:
            surface.blit(p2_current_mod_description, p2_current_mod_description_rect)
            surface.blit(p2_current_mod_properties, p2_current_mod_properties_rect)
    except KeyError:  # bug where mod_select_current_option is not assigned a string value in mod_screen() before this function --> leads to calling a key that doens't exist in ability_info_dict
        pass

    line = pygame.Surface((2, 450))
    line.fill("grey10")
    if not story_toggle:
        surface.blit(line, (480, 0))

    if p1_mod_select_section == 2:
        p1_mod_select_cursor = pygame.surface.Surface((10, 10))
        p1_mod_select_cursor.fill(p1.col)
        p1_mod_select_cursor_rect = p1_mod_select_cursor.get_rect(
            topleft=(x_offset + x_spacing * p1_mod_select[0], 470 + y_spacing * p1_mod_select[1]))
        surface.blit(p1_mod_select_cursor, p1_mod_select_cursor_rect)

    if (player_management_p1_player == 0 and player_management_p2_player == 0) or (
            p1_deck_selected):  # If both players are HUMAN
        if p2_mod_select_section == 2:
            p2_mod_select_cursor = pygame.surface.Surface((10, 10))
            p2_mod_select_cursor.fill(p2.col)
            p2_mod_select_cursor_rect = p2_mod_select_cursor.get_rect(
                topright=(
                    x_offset + x_spacing * p2_mod_select[0] + card_scale * 90, 470 + y_spacing * p2_mod_select[1]))
            if not story_toggle:
                surface.blit(p2_mod_select_cursor, p2_mod_select_cursor_rect)

    render_deck_wheel(surface, p1_deck, p1_deck_wheel_cursor, p1_mod_select_current_option, p1_centerx, p1.col)
    if not story_toggle:
        render_deck_wheel(surface, p2_deck, p2_deck_wheel_cursor, p2_mod_select_current_option, 720, p2.col)

    if len(p1_deck) - 1 >= 7:
        p1_deck_card_count_col_indicator = "white"
    else:
        p1_deck_card_count_col_indicator = (255, 62, 62)
    p1_deck_card_count = the_font7.render(f"{len(p1_deck) - 1}", False, p1_deck_card_count_col_indicator)
    p1_deck_card_count_rect = p1_deck_card_count.get_rect(topleft=(20, 470))
    p1_deck_card_count_label = the_font6.render("CHIPS", False, p1.col)
    p1_deck_card_count_label_rect = p1_deck_card_count_label.get_rect(
        topleft=(p1_deck_card_count_rect.right + 10, p1_deck_card_count_rect.y))
    p1_deck_card_count_criteria = the_font6.render("MIN. 7", False, "grey30")
    p1_deck_card_count_criteria_rect = p1_deck_card_count_criteria.get_rect(
        topleft=(p1_deck_card_count_rect.left, p1_deck_card_count_rect.y + 20))

    if p1_deck_data <= 14:
        p1_deck_data_count_col_indicator = "white"
    else:
        p1_deck_data_count_col_indicator = (255, 62, 62)
    p1_deck_data_count = the_font7.render(f"{p1_deck_data}", False, p1_deck_data_count_col_indicator)
    p1_deck_data_count_rect = p1_deck_data_count.get_rect(topleft=(20, 540))
    p1_deck_data_count_label = the_font6.render("GB", False, p1.col)
    p1_deck_data_count_label_rect = p1_deck_data_count_label.get_rect(
        topleft=(p1_deck_data_count_rect.right + 10, p1_deck_data_count_rect.y))
    p1_deck_data_count_criteria = the_font6.render("MAX. 14", False, "grey30")
    p1_deck_data_count_criteria_rect = p1_deck_data_count_criteria.get_rect(
        topleft=(p1_deck_data_count_rect.left, p1_deck_data_count_rect.y + 20))

    if len(p2_deck) - 1 >= 7:
        p2_deck_card_count_col_indicator = "white"
    else:
        p2_deck_card_count_col_indicator = (255, 62, 62)
    p2_deck_card_count = the_font7.render(f"{len(p2_deck) - 1}", False, p2_deck_card_count_col_indicator)
    p2_deck_card_count_rect = p2_deck_card_count.get_rect(topright=(940, 470))
    p2_deck_card_count_label = the_font6.render("CHIPS", False, p2.col)
    p2_deck_card_count_label_rect = p2_deck_card_count_label.get_rect(
        topright=(p2_deck_card_count_rect.left - 10, p2_deck_card_count_rect.y))
    p2_deck_card_count_criteria = the_font6.render("MIN. 7", False, "grey30")
    p2_deck_card_count_criteria_rect = p2_deck_card_count_criteria.get_rect(
        topright=(p2_deck_card_count_rect.right, p2_deck_card_count_rect.y + 20))

    if p2_deck_data <= 14:
        p2_deck_data_count_col_indicator = "white"
    else:
        p2_deck_data_count_col_indicator = (255, 62, 62)
    p2_deck_data_count = the_font7.render(f"{p2_deck_data}", False, p2_deck_data_count_col_indicator)
    p2_deck_data_count_rect = p2_deck_data_count.get_rect(topright=(940, 540))
    p2_deck_data_count_label = the_font6.render("GB", False, p2.col)
    p2_deck_data_count_label_rect = p2_deck_data_count_label.get_rect(
        topright=(p2_deck_data_count_rect.left - 10, p2_deck_data_count_rect.y))
    p2_deck_data_count_criteria = the_font6.render("MAX. 14", False, "grey30")
    p2_deck_data_count_criteria_rect = p2_deck_data_count_criteria.get_rect(
        topright=(p2_deck_data_count_rect.right, p2_deck_data_count_rect.y + 20))

    surface.blit(p1_deck_card_count, p1_deck_card_count_rect)
    surface.blit(p1_deck_card_count_label, p1_deck_card_count_label_rect)
    surface.blit(p1_deck_card_count_criteria, p1_deck_card_count_criteria_rect)
    surface.blit(p1_deck_data_count, p1_deck_data_count_rect)
    surface.blit(p1_deck_data_count_label, p1_deck_data_count_label_rect)
    surface.blit(p1_deck_data_count_criteria, p1_deck_data_count_criteria_rect)

    if not story_toggle:
        surface.blit(p2_deck_card_count, p2_deck_card_count_rect)
        surface.blit(p2_deck_card_count_label, p2_deck_card_count_label_rect)
        surface.blit(p2_deck_card_count_criteria, p2_deck_card_count_criteria_rect)
        surface.blit(p2_deck_data_count, p2_deck_data_count_rect)
        surface.blit(p2_deck_data_count_label, p2_deck_data_count_label_rect)
        surface.blit(p2_deck_data_count_criteria, p2_deck_data_count_criteria_rect)

    # control prompts to help the user navigate:

    if p1_mod_select_section == 0:
        p1_deck_wheel_arrows_col_indicator = "white"
        p1_deck_wheel_remove_col_indicator = (255, 62, 62)
    else:
        p1_deck_wheel_arrows_col_indicator = "grey20"
        p1_deck_wheel_remove_col_indicator = (0, 0, 0, 0)
    p1_deck_wheel_arrows = the_font7.render(f"<                >", False, p1_deck_wheel_arrows_col_indicator)
    p1_deck_wheel_arrows_rect = p1_deck_wheel_arrows.get_rect(center=(p1_centerx, 200))
    p1_deck_wheel_remove = the_font6.render(f"DELETE", False, p1_deck_wheel_remove_col_indicator)
    p1_deck_wheel_remove_rect = p1_deck_wheel_remove.get_rect(center=(p1_centerx, 110))

    if p2_mod_select_section == 0:
        p2_deck_wheel_arrows_col_indicator = "white"
        p2_deck_wheel_remove_col_indicator = (255, 62, 62)
    else:
        p2_deck_wheel_arrows_col_indicator = "grey20"
        p2_deck_wheel_remove_col_indicator = (0, 0, 0, 0)
    p2_deck_wheel_arrows = the_font7.render(f"<                >", False, p2_deck_wheel_arrows_col_indicator)
    p2_deck_wheel_arrows_rect = p2_deck_wheel_arrows.get_rect(center=(720, 200))
    p2_deck_wheel_remove = the_font6.render(f"DELETE", False, p2_deck_wheel_remove_col_indicator)
    p2_deck_wheel_remove_rect = p2_deck_wheel_remove.get_rect(center=(720, 110))

    surface.blit(p1_deck_wheel_arrows, p1_deck_wheel_arrows_rect)
    surface.blit(p1_deck_wheel_remove, p1_deck_wheel_remove_rect)
    if not story_toggle:
        surface.blit(p2_deck_wheel_arrows, p2_deck_wheel_arrows_rect)
        surface.blit(p2_deck_wheel_remove, p2_deck_wheel_remove_rect)

    if p1_deck_selected:
        p1_deck_wheel_ready_col_indicator = p1.col
    elif p1_mod_select_section == 1:
        p1_deck_wheel_ready_col_indicator = "white"
    else:
        p1_deck_wheel_ready_col_indicator = "grey20"
    p1_deck_wheel_ready = the_font7.render(f"READY", False, p1_deck_wheel_ready_col_indicator)
    p1_deck_wheel_ready_rect = p1_deck_wheel_ready.get_rect(center=(p1_centerx, 310))

    if p2_deck_selected:
        p2_deck_wheel_ready_col_indicator = p2.col
    elif p2_mod_select_section == 1:
        p2_deck_wheel_ready_col_indicator = "white"
    else:
        p2_deck_wheel_ready_col_indicator = "grey20"
    p2_deck_wheel_ready = the_font7.render(f"READY", False, p2_deck_wheel_ready_col_indicator)
    p2_deck_wheel_ready_rect = p2_deck_wheel_ready.get_rect(center=(720, 310))

    surface.blit(p1_deck_wheel_ready, p1_deck_wheel_ready_rect)
    if not story_toggle:
        surface.blit(p2_deck_wheel_ready, p2_deck_wheel_ready_rect)

    if (player_management_p1_player == 0 and player_management_p2_player == 0):
        device_input.controls_prompt([[pygame.key.name(device_input.p1_controls.keys["SELECT"]), "P1 Select"],
                                      [pygame.key.name(device_input.p1_controls.keys["CANCEL"]), "P1 Cancel"],
                                      [pygame.key.name(device_input.p2_controls.keys["SELECT"]), "P2 Select"],
                                      [pygame.key.name(device_input.p2_controls.keys["CANCEL"]), "P2 Cancel"]], surface)

    else:
        device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)


def render_deck_wheel(surface, deck, wheel_cursor, player_mod_select_current_option, x_pivot, col):
    for card_number in range(len(deck)):

        wheel_pos = card_number - wheel_cursor  # 0 = middle,  1 = 1 to the right,  -2 = 2 to the left

        if deck[card_number].ability == "empty":
            if wheel_cursor == card_number:
                deck[card_number].render(wheel_pos, surface, player_mod_select_current_option, "grey10",
                                         x_pivot)  # blit a card of the ability the mod_cursor is currently on
        else:
            deck[card_number].render(wheel_pos, surface, deck[card_number].ability, col,
                                     x_pivot)  # function blitting this card from the deck - position and width depends on current wheel_cursor location


# def render_deck_wheel_card(surface, card, wheel_pos, x_pivot, placeholder, col):
#     rotation = math.sin(math.radians(0 + wheel_pos * 30))
#
#     chip_image = pygame.image.load("assets/game_ui/ability_chip.png").convert_alpha()
#     chip_image = pygame.transform.scale_by(chip_image, 2)
#     rect = chip_image.get_rect(center=(x_pivot, 200))
#     rect.width -= rect.width * abs(rotation)
#     rect.centerx = x_pivot + 180 * rotation
#     chip = pygame.transform.scale(chip_image, (rect.width, rect.height))
#
#     try:
#         cover_image = pygame.image.load(
#             f"assets/game_ui/card_art/{card}.png").convert_alpha()
#     except FileNotFoundError:
#         cover_image = pygame.Surface((21, 21))
#     cover_image = pygame.transform.scale(cover_image, (rect.width, rect.height))
#     cover_rect = cover_image.get_rect(center=(x_pivot, 200))
#     cover_rect.width -= cover_rect.width * abs(rotation)
#     cover_rect.centerx = x_pivot + 190 * rotation
#     cover = pygame.transform.scale(cover_image, (cover_rect.width, cover_rect.height))
#     chip.set_colorkey((0, 255, 0))
#     hue = pygame.mask.from_surface(chip)
#
#     surface.blit(cover, cover_rect)
#     surface.blit(chip, rect)
#
#     if placeholder:
#         chip_image.set_alpha(100)
#         surface.blit(hue.to_surface(unsetcolor=(pygame.Color("grey10")), setcolor=(0, 0, 0, 0)),
#                      rect)
#     else:
#         chip_image.set_alpha(255)
#         surface.blit(hue.to_surface(unsetcolor=(pygame.Color(col)), setcolor=(0, 0, 0, 0)),
#                      rect)


def display_mod_card(png, x, y, scale, surface, name):
    try:
        portrait = pygame.image.load(png).convert_alpha()
        portrait = pygame.transform.scale_by(portrait, 3)
    except:
        portrait = pygame.Surface((90, 90))
        portrait.fill("white")

    portrait = pygame.transform.scale_by(portrait, scale)
    portrait_dummy = portrait.copy()
    portrait_rect = portrait.get_rect(topleft=(x, y))
    portrait.set_colorkey(((0, 0, 0)))
    portrait_dummy.set_colorkey(((0, 0, 0, 0)))
    hue = pygame.mask.from_surface(portrait)
    border_delete = pygame.mask.from_surface(portrait_dummy)
    # surface.blit(portrait, portrait_rect, ((portrait_rect.width), 0, (portrait_rect.width/4), portrait_rect.height))
    surface.blit(portrait, portrait_rect)
    global p1_mod_select_current_option, p2_mod_select_current_option, p1_mod_select_section, p2_mod_select_section
    if player_management_p1_player == 1 or player_management_p2_player == 1:
        if p1_deck_selected and name != p2_mod_select_current_option or not p1_deck_selected and name != p1_mod_select_current_option:
            unhighlight_roster_card(surface, hue, portrait_rect, border_delete)
    else:
        if (name != p1_mod_select_current_option or p1_mod_select_section != 2) and (
                name != p2_mod_select_current_option or p2_mod_select_section != 2):
            unhighlight_roster_card(surface, hue, portrait_rect, border_delete)


def unhighlight_roster_card(surface, hue, portrait_rect, border_delete):
    surface.blit(hue.to_surface(unsetcolor=(pygame.Color("grey3")), setcolor=(pygame.Color(30, 30, 30, 255))),
                 portrait_rect)
    surface.blit(border_delete.to_surface(unsetcolor=(pygame.Color("grey3")), setcolor=(pygame.Color(0, 0, 0, 0))),
                 portrait_rect)


def mod_select_navigation(player_controls, player_mod_select, player_deck_selected, player, event):
    global p1_deck_selected, p2_deck_selected, p1_mod_select_section, p2_mod_select_section, p1_deck_wheel_cursor, p2_deck_wheel_cursor
    if not player_deck_selected:

        if player == "p1" and p1_mod_select_section == 0 or player == "p2" and p2_mod_select_section == 0:  # if player is currently on the DECK WHEEL:

            if device_input.device_manager.decide_input(event, [player_controls.keys["DOWN"]],
                                                        [player_controls.buttons["DOWN"]], None,
                                                        player_controls.controller_id):
                if player == "p1":
                    p1_mod_select_section = 1  # send player cursor to mod roster below
                if player == "p2":
                    p2_mod_select_section = 1  # send player cursor to mod roster below

            if device_input.device_manager.decide_input(event, [player_controls.keys["RIGHT"]],
                                                        [player_controls.buttons["RIGHT"]], None,
                                                        player_controls.controller_id):
                if player == "p1":
                    if len(p1_deck) > 1 and (p1_deck_wheel_cursor + 1) < len(
                            p1_deck) - 1:  # if there are cards in the deck and the next element isn't "empty"/the last element:
                        p1_deck_wheel_cursor += 1  # next element in player_deck to right
                if player == "p2":
                    if len(p2_deck) > 1 and (p2_deck_wheel_cursor + 1) < len(
                            p2_deck) - 1:  # if there are cards in the deck and the next element isn't "empty"/the last element:
                        p2_deck_wheel_cursor += 1  # next element in player_deck to right

            if device_input.device_manager.decide_input(event, [player_controls.keys["LEFT"]],
                                                        [player_controls.buttons["LEFT"]], None,
                                                        player_controls.controller_id):
                if player == "p1":
                    if len(p1_deck) > 1 and (p1_deck_wheel_cursor - 1) >= 0:
                        p1_deck_wheel_cursor -= 1  # next element in player_deck to left
                if player == "p2":
                    if len(p2_deck) > 1 and (p2_deck_wheel_cursor - 1) >= 0:
                        p2_deck_wheel_cursor -= 1  # next element in player_deck to left

            if device_input.device_manager.decide_input(event, [player_controls.keys["SELECT"]],
                                                        [player_controls.buttons["SELECT"]],
                                                        None, player_controls.controller_id):
                if player == "p1":
                    if p1_deck[p1_deck_wheel_cursor].ability != "empty":
                        p1_deck.pop(p1_deck_wheel_cursor)
                        if p1_deck_wheel_cursor > 0:
                            p1_deck_wheel_cursor -= 1
                else:
                    if p2_deck[p1_deck_wheel_cursor].ability != "empty":
                        p2_deck.pop(p2_deck_wheel_cursor)
                        if p2_deck_wheel_cursor > 0:
                            p2_deck_wheel_cursor -= 1






        elif player == "p1" and p1_mod_select_section == 1 or player == "p2" and p2_mod_select_section == 1:  # if player is currently on the READY button:
            if device_input.device_manager.decide_input(event, [player_controls.keys["UP"]],
                                                        [player_controls.buttons["UP"]], None,
                                                        player_controls.controller_id):
                if player == "p1":
                    p1_mod_select_section = 0  # send player cursor to "deck wheel" above
                if player == "p2":
                    p2_mod_select_section = 0  # send player cursor to "deck wheel" above

            if device_input.device_manager.decide_input(event, [player_controls.keys["DOWN"]],
                                                        [player_controls.buttons["DOWN"]], None,
                                                        player_controls.controller_id):
                if player == "p1":
                    p1_mod_select_section = 2  # send player cursor to mod roster below
                    p1_deck_wheel_cursor = len(p1_deck) - 1  # move cursor to "empty" element
                if player == "p2":
                    p2_mod_select_section = 2  # send player cursor to mod roster below
                    p2_deck_wheel_cursor = len(p2_deck) - 1  # move cursor to "empty" element

            if device_input.device_manager.decide_input(event, [player_controls.keys["SELECT"]],
                                                        [player_controls.buttons["SELECT"]],
                                                        None, player_controls.controller_id):
                if player == "p1":
                    if len(p1_deck) - 1 >= 7 and p1_deck_data <= 14:  # -1 from deck length to ignore "empty" card
                        p1_deck_selected = True
                if player == "p2":
                    if len(p2_deck) - 1 >= 7 and p2_deck_data <= 14:  # -1 from deck length to ignore "empty" card
                        p2_deck_selected = True

        elif player == "p1" and p1_mod_select_section == 2 or player == "p2" and p2_mod_select_section == 2:  # if player is currently on the roster section:
            if device_input.device_manager.decide_input(event, [player_controls.keys["UP"]],
                                                        [player_controls.buttons["UP"]], None,
                                                        player_controls.controller_id):
                player_mod_select[1] -= 1
                if player_mod_select[1] < 0:  # if at top of roster and going up:
                    player_mod_select[1] = 0  # stop fom going further
                    if player == "p1":
                        p1_mod_select_section = 1  # send player cursor to READY button above
                        if len(p1_deck) > 1:
                            p1_deck_wheel_cursor = len(p1_deck) - 2  # move cursor to element Before "empty"
                    if player == "p2":
                        p2_mod_select_section = 1  # send player cursor to READY button above
                        if len(p2_deck) > 1:
                            p2_deck_wheel_cursor = len(p2_deck) - 2  # move cursor to element Before "empty"

            if device_input.device_manager.decide_input(event, [player_controls.keys["DOWN"]],
                                                        [player_controls.buttons["DOWN"]], None,
                                                        player_controls.controller_id):
                player_mod_select[1] += 1
                if player_mod_select[1] > mod_select_rows - 1:  # if at bottom of grid          unecessary?
                    player_mod_select[1] = mod_select_rows - 1  # stop from going further       unecessary?
                if len(mod_layout[player_mod_select[1]]) - 1 < player_mod_select[0]:  # if next slot doesn't exist below
                    player_mod_select[1] = mod_select_rows - 1  # stop from going further
            if device_input.device_manager.decide_input(event, [player_controls.keys["LEFT"]],
                                                        [player_controls.buttons["LEFT"]], None,
                                                        player_controls.controller_id):
                player_mod_select[0] -= 1
                if player_mod_select[0] < 0:
                    player_mod_select[0] = len(mod_layout[player_mod_select[1]]) - 1
            if device_input.device_manager.decide_input(event, [player_controls.keys["RIGHT"]],
                                                        [player_controls.buttons["RIGHT"]], None,
                                                        player_controls.controller_id):
                player_mod_select[0] += 1
                if player_mod_select[0] > len(mod_layout[player_mod_select[1]]) - 1:
                    player_mod_select[0] = 0

            if mod_select_delay >= 1:
                if device_input.device_manager.decide_input(event, [player_controls.keys["SELECT"]],
                                                            [player_controls.buttons["SELECT"]],
                                                            None, player_controls.controller_id):
                    if player == "p1":
                        # if p1_mod_select_current_option not in p1_deck.ability:
                        p1_deck_abilities = []
                        for obj in p1_deck:
                            p1_deck_abilities.append(obj.ability)
                        if p1_mod_select_current_option not in p1_deck_abilities:
                            p1_deck.insert(-1,
                                           deck_wheel_card(
                                               p1_mod_select_current_option))  # if ability not already picked, insert it to player 1's deck, before "empty" element
                            p1_deck_wheel_cursor = len(p1_deck) - 1  # move cursor to "empty" element
                    else:
                        # if p2_mod_select_current_option not in p2_deck.ability:
                        p2_deck_abilities = []
                        for obj in p2_deck:
                            p2_deck_abilities.append(obj.ability)
                        if p2_mod_select_current_option not in p2_deck_abilities:
                            p2_deck.insert(-1,
                                           deck_wheel_card(
                                               p2_mod_select_current_option))  # if ability not already picked, insert it to player 1's deck, before "empty" element
                            p2_deck_wheel_cursor = len(p2_deck) - 1  # move cursor to "empty" element

    else:
        if device_input.device_manager.decide_input(event, [player_controls.keys["CANCEL"]],
                                                    [player_controls.buttons["CANCEL"]],
                                                    None, player_controls.controller_id):
            if player == "p1":
                p1_deck_selected = False
            else:
                p2_deck_selected = False


def sequential_mod_select_navigation(player_mod_select, player_deck_selected, player, event):
    global p1_deck_selected, p2_deck_selected, p1_mod_select_section, p2_mod_select_section, p1_deck_wheel_cursor, p2_deck_wheel_cursor, mod_select_delay
    if not player_deck_selected:

        if player == "p1" and p1_mod_select_section == 0 or player == "p2" and p2_mod_select_section == 0:  # if player is currently on the DECK WHEEL:

            if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
                if player == "p1":
                    p1_mod_select_section = 1  # send player cursor to mod roster below
                if player == "p2":
                    p2_mod_select_section = 1  # send player cursor to mod roster below

            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                if player == "p1":
                    if len(p1_deck) > 1 and (p1_deck_wheel_cursor + 1) < len(
                            p1_deck) - 1:  # if there are cards in the deck and the next element isn't "empty"/the last element:
                        p1_deck_wheel_cursor += 1  # next element in player_deck to right
                if player == "p2":
                    if len(p2_deck) > 1 and (p2_deck_wheel_cursor + 1) < len(
                            p2_deck) - 1:  # if there are cards in the deck and the next element isn't "empty"/the last element:
                        p2_deck_wheel_cursor += 1  # next element in player_deck to right

            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                if player == "p1":
                    if len(p1_deck) > 1 and (p1_deck_wheel_cursor - 1) >= 0:
                        p1_deck_wheel_cursor -= 1  # next element in player_deck to left
                if player == "p2":
                    if len(p2_deck) > 1 and (p2_deck_wheel_cursor - 1) >= 0:
                        p2_deck_wheel_cursor -= 1  # next element in player_deck to left

            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):
                if player == "p1":
                    if p1_deck[p1_deck_wheel_cursor].ability != "empty":
                        p1_deck.pop(p1_deck_wheel_cursor)
                        if p1_deck_wheel_cursor > 0:
                            p1_deck_wheel_cursor -= 1
                else:
                    if p2_deck[p2_deck_wheel_cursor].ability != "empty":
                        p2_deck.pop(p2_deck_wheel_cursor)
                        if p2_deck_wheel_cursor > 0:
                            p2_deck_wheel_cursor -= 1






        elif player == "p1" and p1_mod_select_section == 1 or player == "p2" and p2_mod_select_section == 1:  # if player is currently on the READY button:
            if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
                if player == "p1":
                    p1_mod_select_section = 0  # send player cursor to "deck wheel" above
                if player == "p2":
                    p2_mod_select_section = 0  # send player cursor to "deck wheel" above

            if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
                if player == "p1":
                    p1_mod_select_section = 2  # send player cursor to mod roster below
                    p1_deck_wheel_cursor = len(p1_deck) - 1  # move cursor to "empty" element
                if player == "p2":
                    p2_mod_select_section = 2  # send player cursor to mod roster below
                    p2_deck_wheel_cursor = len(p2_deck) - 1  # move cursor to "empty" element

            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):
                if player == "p1":
                    if len(p1_deck) - 1 >= 7 and p1_deck_data <= 14:  # -1 from deck length to ignore "empty" card
                        p1_deck_selected = True
                        mod_select_delay = 0
                        if story_toggle:
                            p2_deck_selected = True
                if player == "p2":
                    if len(p2_deck) - 1 >= 7 and p2_deck_data <= 14:  # -1 from deck length to ignore "empty" card
                        p2_deck_selected = True

        elif player == "p1" and p1_mod_select_section == 2 or player == "p2" and p2_mod_select_section == 2:  # if player is currently on the roster section:
            if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
                player_mod_select[1] -= 1
                if player_mod_select[1] < 0:  # if at top of roster and going up:
                    player_mod_select[1] = 0  # stop fom going further
                    if player == "p1":
                        p1_mod_select_section = 1  # send player cursor to READY button above
                        if len(p1_deck) > 1:
                            p1_deck_wheel_cursor = len(p1_deck) - 2  # move cursor to element Before "empty"
                    if player == "p2":
                        p2_mod_select_section = 1  # send player cursor to READY button above
                        if len(p2_deck) > 1:
                            p2_deck_wheel_cursor = len(p2_deck) - 2  # move cursor to element Before "empty"

            if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
                player_mod_select[1] += 1
                if player_mod_select[1] > mod_select_rows - 1:  # if at bottom of grid          unecessary?
                    player_mod_select[1] = mod_select_rows - 1  # stop from going further       unecessary?
                if len(mod_layout[player_mod_select[1]]) - 1 < player_mod_select[0]:  # if next slot doesn't exist below
                    player_mod_select[1] = mod_select_rows - 1  # stop from going further
            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                player_mod_select[0] -= 1
                if player_mod_select[0] < 0:
                    player_mod_select[0] = len(mod_layout[player_mod_select[1]]) - 1
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                player_mod_select[0] += 1
                if player_mod_select[0] > len(mod_layout[player_mod_select[1]]) - 1:
                    player_mod_select[0] = 0
            if mod_select_delay >= 1:
                if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A],
                                                            None,
                                                            None):
                    if player == "p1":
                        # if p1_mod_select_current_option not in p1_deck.ability:
                        p1_deck_abilities = []
                        for obj in p1_deck:
                            p1_deck_abilities.append(obj.ability)
                        if p1_mod_select_current_option not in p1_deck_abilities:
                            p1_deck.insert(-1,
                                           deck_wheel_card(
                                               p1_mod_select_current_option))  # if ability not already picked, insert it to player 1's deck, before "empty" element
                            p1_deck_wheel_cursor = len(p1_deck) - 1  # move cursor to "empty" element
                    else:
                        # if p2_mod_select_current_option not in p2_deck.ability:
                        p2_deck_abilities = []
                        for obj in p2_deck:
                            p2_deck_abilities.append(obj.ability)
                        if p2_mod_select_current_option not in p2_deck_abilities:
                            p2_deck.insert(-1,
                                           deck_wheel_card(
                                               p2_mod_select_current_option))  # if ability not already picked, insert it to player 1's deck, before "empty" element
                            p2_deck_wheel_cursor = len(p2_deck) - 1  # move cursor to "empty" element




# Char_Select-------------------------------------------------------------------------------------------------

def char_screen(event):
    global p1_char_selected, p2_char_selected, char_select_ready_timer, char_selection, char_select_delay
    if char_selection:
        if player_management_p1_player == 0 and player_management_p2_player == 0:  # If both players are HUMAN
            char_select_roster_navigation(device_input.p1_controls, p1_char_select, p1_char_selected, "p1", event)
            char_select_roster_navigation(device_input.p2_controls, p2_char_select, p2_char_selected, "p2", event)
        else:  # If one or more players are AI, do sequential character picking
            if not p1_char_selected:
                sequential_char_select_roster_navigation(p1_char_select, p1_char_selected, "p1", event)
            if p1_char_selected:
                sequential_char_select_roster_navigation(p2_char_select, p2_char_selected, "p2", event)
            if p1_char_selected and not p2_char_selected:
                if char_select_delay >= 1:
                    if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE],
                                                                [pygame.CONTROLLER_BUTTON_BACK], None,
                                                                None):
                        p1_char_selected = False
                        char_select_delay = 0
            if p2_char_selected:
                if char_select_delay >= 1:
                    if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE],
                                                                [pygame.CONTROLLER_BUTTON_BACK], None,
                                                                None):
                        p2_char_selected = False
                        char_select_delay = 0



    else:
        if mode_screen_current == 0:
            navigate_to("end")
        if mode_screen_current == 1:
            mod_select_setup()

    if p1_char_selected and p2_char_selected:
        char_select_ready_timer += 1
    else:
        char_select_ready_timer = 0
    if char_select_ready_timer >= 90 and mode_screen_current == 0 or char_select_ready_timer >= 45 and mode_screen_current == 1:
        char_selection = False


def display_char_screen(surface, p1, p2, portrait_scale, x_spacing, y_spacing):
    global portrait_fps, portrait_frame

    x_offset = (960 - (portrait_scale * 90 * char_select_columns + (x_spacing - portrait_scale * 90) * (
            char_select_columns - 1))) / 2  # formula calculating size of roster to x-center it
    for row in range(len(char_layout)):
        for char in range(len(char_layout[row])):
            display_char_portrait(chars[char_layout[row][char]][0], x_offset + x_spacing * char, 470 + y_spacing * row,
                                  portrait_scale, surface)

    p1_char_select_cursor = pygame.surface.Surface((10, 10))
    p1_char_select_cursor.fill(p1.col)
    p1_char_select_cursor_rect = p1_char_select_cursor.get_rect(
        topleft=(x_offset + x_spacing * p1_char_select[0], 470 + y_spacing * p1_char_select[1]))
    surface.blit(p1_char_select_cursor, p1_char_select_cursor_rect)

    if (player_management_p1_player == 0 and player_management_p2_player == 0) or (
            p1_char_selected):  # If both players are HUMAN
        p2_char_select_cursor = pygame.surface.Surface((10, 10))
        p2_char_select_cursor.fill(p2.col)
        p2_char_select_cursor_rect = p2_char_select_cursor.get_rect(
            topright=(
                x_offset + x_spacing * p2_char_select[0] + portrait_scale * 90, 470 + y_spacing * p2_char_select[1]))
        surface.blit(p2_char_select_cursor, p2_char_select_cursor_rect)
    if (player_management_p1_player == 0 and player_management_p2_player == 0):
        device_input.controls_prompt([[pygame.key.name(device_input.p1_controls.keys["SELECT"]), "P1 Select"],
                                      [pygame.key.name(device_input.p1_controls.keys["CANCEL"]), "P1 Cancel"],
                                      [pygame.key.name(device_input.p2_controls.keys["SELECT"]), "P2 Select"],
                                      [pygame.key.name(device_input.p2_controls.keys["CANCEL"]), "P2 Cancel"]], surface)
    else:
        device_input.controls_prompt([["ENTER", "Select"], ["ESC", "Cancel"]], surface)

    display_player_portrait(chars[char_layout[p1_char_select[1]][p1_char_select[0]]][0], 150, 100, 2, surface, p1.col,
                            portrait_frame, False)  # PORTRAIT DISPLAY PLAYER 1
    display_player_portrait(chars[char_layout[p2_char_select[1]][p2_char_select[0]]][0], 630, 100, 2, surface,
                            p2.col, portrait_frame, True)  # PORTRAIT DISPLAY PLAYER 2

    line = pygame.Surface((2, 450))
    line.fill("grey10")
    surface.blit(line, (480, 0))

    global char_shade_opacity

    player1_title_text = the_font6.render(chars[char_layout[p1_char_select[1]][p1_char_select[0]]][1], False, "white")
    player1_title_text_rect = player1_title_text.get_rect(center=(240, 420))
    player2_title_text = the_font6.render(chars[char_layout[p2_char_select[1]][p2_char_select[0]]][1], False, "white")
    player2_title_text_rect = player2_title_text.get_rect(center=(720, 420))
    surface.blit(player1_title_text, player1_title_text_rect)
    surface.blit(player2_title_text, player2_title_text_rect)

    shade = pygame.Surface((960, 720))
    if p1_char_selected and p2_char_selected and mode_screen_current == 0:
        char_shade_opacity += 15
        shade.set_alpha(char_shade_opacity)
        surface.blit(shade, (0, 0))
    else:
        char_shade_opacity = 0

    portrait_fps += 1
    if portrait_fps >= 9:
        portrait_fps = 0
        portrait_frame += 1
        if portrait_frame > 3:
            portrait_frame = 0

    player1_name_text = the_font4.render(char_layout[p1_char_select[1]][p1_char_select[0]], False, "white")
    player1_name_text_rect = player1_name_text.get_rect(center=(240, 370))
    player2_name_text = the_font4.render(char_layout[p2_char_select[1]][p2_char_select[0]], False, "white")
    player2_name_text_rect = player2_name_text.get_rect(center=(720, 370))
    surface.blit(player1_name_text, player1_name_text_rect)
    surface.blit(player2_name_text, player2_name_text_rect)

    player1_ready_text = the_font2.render("READY", False, p1.col)
    player1_ready_text_rect = player1_ready_text.get_rect(center=(240, 310))
    player1_ready_bar = pygame.Surface((480, 2))
    player1_ready_bar.fill(p1.col)
    player2_ready_text = the_font2.render("READY", False, p2.col)
    player2_ready_text_rect = player2_ready_text.get_rect(center=(720, 310))
    player2_ready_bar = pygame.Surface((480, 2))
    player2_ready_bar.fill(p2.col)
    if p1_char_selected:
        surface.blit(player1_ready_text, player1_ready_text_rect)
        surface.blit(player1_ready_bar, (0, 340))
    if p2_char_selected:
        surface.blit(player2_ready_text, player2_ready_text_rect)
        surface.blit(player2_ready_bar, (480, 340))


def display_char_portrait(png, x, y, scale, surface):
    portrait = pygame.image.load(png).convert_alpha()
    portrait = pygame.transform.scale_by(portrait, scale)
    portrait_rect = portrait.get_rect(topleft=(x, y))
    portrait.set_colorkey(((255, 0, 0)))
    hue = pygame.mask.from_surface(portrait)
    # surface.blit(portrait, (x, y))
    surface.blit(portrait, portrait_rect,
                 ((portrait_rect.width / 4), 0, (portrait_rect.width / 4), portrait_rect.height))
    surface.blit(hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(20, 20, 20, 220))), portrait_rect,
                 ((portrait_rect.width / 4), 0, (portrait_rect.width / 4), portrait_rect.height))


def display_player_portrait(png, x, y, scale, surface, col, current_frame, flip):
    colour = pygame.Color(col)
    colour[3] = 60
    portrait = pygame.image.load(png).convert_alpha()
    portrait = pygame.transform.scale_by(portrait, scale)
    if flip:
        portrait = pygame.transform.flip(portrait, True, False)
    portrait_rect = portrait.get_rect(topleft=(x, y))
    if flip:
        portrait_rect.x -= portrait_rect.width / 4 - 90 * scale
    portrait.set_colorkey(((255, 0, 0)))
    hue = pygame.mask.from_surface(portrait)
    if not flip:
        surface.blit(portrait, portrait_rect,
                     ((portrait_rect.width / 4) * int(current_frame), 0, portrait_rect.width / 4, portrait_rect.height))
        surface.blit(hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(colour))), portrait_rect,
                     ((portrait_rect.width / 4) * int(current_frame), 0, portrait_rect.width / 4, portrait_rect.height))
    else:
        surface.blit(portrait, portrait_rect,
                     ((portrait_rect.width / 4) * ((4 - 1) - int(current_frame)), 0, portrait_rect.width / 4,
                      portrait_rect.height))
        surface.blit(hue.to_surface(unsetcolor=(0, 0, 0, 0), setcolor=(pygame.Color(colour))), portrait_rect,
                     ((portrait_rect.width / 4) * ((4 - 1) - int(current_frame)), 0, portrait_rect.width / 4,
                      portrait_rect.height))


def char_select_roster_navigation(player_controls, player_char_select, player_char_selected, player, event):
    global p1_char_selected, p2_char_selected
    if not player_char_selected:
        if device_input.device_manager.decide_input(event, [player_controls.keys["UP"]],
                                                    [player_controls.buttons["UP"]], None,
                                                    player_controls.controller_id):
            player_char_select[1] -= 1
            if player_char_select[1] < 0:
                if len(char_layout[-1]) - 1 < player_char_select[0]:  # if next slot doesn't exist above
                    player_char_select[1] = char_select_rows - 2  # skip a row
                else:
                    player_char_select[1] = char_select_rows - 1  # move to next row
        if device_input.device_manager.decide_input(event, [player_controls.keys["DOWN"]],
                                                    [player_controls.buttons["DOWN"]], None,
                                                    player_controls.controller_id):
            player_char_select[1] += 1
            if player_char_select[1] > char_select_rows - 1:  # if at bottom of grid
                player_char_select[1] = 0  # move to top
            if len(char_layout[player_char_select[1]]) - 1 < player_char_select[0]:  # if next slot doesn't exist below
                player_char_select[1] = 0  # move to top
        if device_input.device_manager.decide_input(event, [player_controls.keys["LEFT"]],
                                                    [player_controls.buttons["LEFT"]], None,
                                                    player_controls.controller_id):
            player_char_select[0] -= 1
            if player_char_select[0] < 0:
                player_char_select[0] = len(char_layout[player_char_select[1]]) - 1
        if device_input.device_manager.decide_input(event, [player_controls.keys["RIGHT"]],
                                                    [player_controls.buttons["RIGHT"]], None,
                                                    player_controls.controller_id):
            player_char_select[0] += 1
            if player_char_select[0] > len(char_layout[player_char_select[1]]) - 1:
                player_char_select[0] = 0

        if char_select_delay >= 1:
            if device_input.device_manager.decide_input(event, [player_controls.keys["SELECT"]],
                                                        [player_controls.buttons["SELECT"]],
                                                        None, player_controls.controller_id):
                if player == "p1":
                    p1_char_selected = True
                else:
                    p2_char_selected = True

    else:
        if device_input.device_manager.decide_input(event, [player_controls.keys["CANCEL"]],
                                                    [player_controls.buttons["CANCEL"]],
                                                    None, player_controls.controller_id):
            if player == "p1":
                p1_char_selected = False
            else:
                p2_char_selected = False


def sequential_char_select_roster_navigation(player_char_select, player_char_selected, player, event):
    global p1_char_selected, p2_char_selected
    global char_select_delay
    if not player_char_selected:
        if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
            player_char_select[1] -= 1
            if player_char_select[1] < 0:
                if len(char_layout[-1]) - 1 < player_char_select[0]:  # if next slot doesn't exist above
                    player_char_select[1] = char_select_rows - 2  # skip a row
                else:
                    player_char_select[1] = char_select_rows - 1  # move to next row
        if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
            player_char_select[1] += 1
            if player_char_select[1] > char_select_rows - 1:  # if at bottom of grid
                player_char_select[1] = 0  # move to top
            if len(char_layout[player_char_select[1]]) - 1 < player_char_select[0]:  # if next slot doesn't exist below
                player_char_select[1] = 0  # move to top
        if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
            player_char_select[0] -= 1
            if player_char_select[0] < 0:
                player_char_select[0] = len(char_layout[player_char_select[1]]) - 1
        if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
            player_char_select[0] += 1
            if player_char_select[0] > len(char_layout[player_char_select[1]]) - 1:
                player_char_select[0] = 0

        if char_select_delay >= 1:
            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):

                if player == "p1":
                    p1_char_selected = True
                else:
                    p2_char_selected = True
                char_select_delay = 0


# End_State-------------------------------------------------------------------------------------------------

def end_screen(event, engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode):
    if story_toggle:
        start_BOSS_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode)
    elif game_mode == 0:  # CACHE
        start_CACHE_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode)
    else:  # STORAGE
        start_STORAGE_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode)
    global current_mode
    current_mode = "main"


def display_end_screen(surface):
    black_screen = pygame.Surface((960, 720))
    surface.blit(black_screen, (0, 0))


def start_CACHE_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode):
    engine.state = 1
    ball.reset()
    p1_ability_system.wipe_abilities()
    p2_ability_system.wipe_abilities()
    p1_ability_system.reset_for_next_round()
    p2_ability_system.reset_for_next_round()
    p1_ability_system.set_abilities(None)
    p2_ability_system.set_abilities(None)
    p1_ability_system.order = 4
    p2_ability_system.order = 4
    p1.reset_score()
    p2.reset_score()
    p1.reset(p1_ability_system)
    p2.reset(p2_ability_system)
    engine.set_up_match_intro()
    engine.set_up_randomizer_match(randomizer_values, char_layout[p1_char_select[1]][p1_char_select[0]],
                                   char_layout[p2_char_select[1]][p2_char_select[0]])
    engine.gamestate = True


def start_STORAGE_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode):
    engine.state = 1
    ball.reset()
    p1_ability_system.wipe_abilities()
    p2_ability_system.wipe_abilities()
    p1_ability_system.reset_for_next_round()
    p2_ability_system.reset_for_next_round()
    p1_ability_system.set_abilities(p1_deck)
    p2_ability_system.set_abilities(p2_deck)
    p1_ability_system.set_cards_STORAGE()  # manages both p1 and p2 card UIs
    p1_ability_system.order = len(p1_deck)
    p2_ability_system.order = len(p2_deck)
    p1.reset_score()
    p2.reset_score()
    p1.reset(p1_ability_system)
    p2.reset(p2_ability_system)
    engine.set_up_match_intro()
    engine.set_up_deck_match(deck_values, char_layout[p1_char_select[1]][p1_char_select[0]],
                             char_layout[p2_char_select[1]][p2_char_select[0]])
    engine.gamestate = True


def start_BOSS_game(engine, ball, p1_ability_system, p2_ability_system, p1, p2, matchmaker, game_mode):
    global boss_deck
    boss_deck = []
    for ability in chars[boss][2]:
        boss_deck.insert(-1, deck_wheel_card(ability))

    engine.state = 1
    ball.reset()
    p1_ability_system.wipe_abilities()
    p2_ability_system.wipe_abilities()
    p1_ability_system.reset_for_next_round()
    p2_ability_system.reset_for_next_round()
    p1_ability_system.set_abilities(p1_deck)
    p2_ability_system.set_abilities(boss_deck)
    p1_ability_system.set_cards_STORAGE()  # manages both p1 and p2 card UIs
    p1_ability_system.order = len(p1_deck)
    p2_ability_system.order = len(boss_deck)
    p1.reset_score()
    p2.reset_score()
    p1.reset(p1_ability_system)
    p2.reset(p2_ability_system)
    engine.set_up_match_intro()
    engine.set_up_deck_match(['100%', '10%'], "Kakumei", boss)
    engine.gamestate = True
