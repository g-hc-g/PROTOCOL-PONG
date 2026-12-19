import pygame, device_input
import ast

the_font = pygame.font.Font("fonts/ThinPixel.ttf", 58)
the_font2 = pygame.font.Font("fonts/ThinPixel.ttf", 48)


class Settings_Navigation:
    def __init__(self, sound_list, input_list, display_list, gameplay_list):
        self.sound_list = sound_list
        self.input_list = input_list
        self.display_list = display_list
        self.gameplay_list = gameplay_list
        self.grid = [["sound", "input"],
                     ["display", "gameplay"],
                     ["back"]
                     ]
        self.x_order = 0
        self.y_order = 0
        self.location = self.grid[self.y_order][self.x_order]
        self.down_press = True
        self.up_press = True
        self.right_press = True
        self.left_press = True
        self.press = True
        self.button1 = Button(330, 210, "sound", None)
        self.button2 = Button(630, 210, "input", None)
        self.button3 = Button(330, 410, "display", None)
        self.button4 = Button(630, 410, "gameplay", None)
        self.button5 = Button(480, 560, "back", None)

    def navigation(self, event):

        self.location = self.grid[self.y_order][self.x_order]

        if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
            self.y_order += 1

        if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
            self.y_order -= 1

        if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
            self.x_order += 1

        if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
            self.x_order -= 1

        # if self.current_menu == "main":
        if self.y_order >= len(self.grid):
            self.y_order = 0
        if self.y_order <= -1:
            self.y_order = len(self.grid) - 1
        if self.x_order >= len(self.grid[self.y_order]):
            self.x_order = 0
        if self.x_order <= -1:
            self.x_order = len(self.grid[self.y_order]) - 1

    def enter(self, pauseUI):
        # if self.location == "sound":
        #   set state to sound settings, list format to be a class for every
        if self.location == "back":
            pauseUI.navigate_to("main")
            try:
                pauseUI.menu_state = 1  # menu.menu_state from main_menu.py, pauseUI doesn't require this
            except:
                pass
        if self.location == "sound":
            self.sound_list.reset()
            pauseUI.navigate_to("sound")
        if self.location == "input":
            self.input_list.reset()
            pauseUI.navigate_to("input")
        if self.location == "display":
            self.display_list.reset()
            pauseUI.navigate_to("display")
        if self.location == "gameplay":
            self.display_list.reset()
            pauseUI.navigate_to("gameplay")

    def get_location(self):
        return self.location

    def show_buttons(self, screen):
        self.button1.state(self.location)
        self.button2.state(self.location)
        self.button3.state(self.location)
        self.button4.state(self.location)
        self.button5.state(self.location)
        self.button1.show(screen, None)
        self.button2.show(screen, None)
        self.button3.show(screen, None)
        self.button4.show(screen, None)
        self.button5.show(screen, None)


class Button:
    def __init__(self, x_pos, y_pos, label, label2):
        # to be used in both settings navigation and list navigation
        # make a child class, where the button is smaller + smaller font?
        # make sure functionality method is left unchanged, only appearance
        self.duration = pygame.time.get_ticks()
        self.blink_duration = pygame.time.get_ticks()
        self.blinking = False
        self.name = label

        self.name2 = label2  # config button exclusive

        self.width = 200
        self.height = 100
        self.box = pygame.Surface((self.width, self.height))
        self.border_x_pos = x_pos
        self.border_y_pos = y_pos
        self.border_x = self.box.get_width()
        self.border_y = self.box.get_height()
        if self.name == "config":
            if self.name2 == 0:
                self.label = the_font.render("Back", True, (255, 255, 255))
            if self.name2 == 1:
                self.label = the_font.render("Save", True, (255, 255, 255))
            if self.name2 == 2:
                self.label = the_font.render("Discard", True, (255, 255, 255))
            if self.name2 == 3:
                self.label = the_font.render("Default", True, (255, 255, 255))
        else:
            self.label = the_font.render(label, True, (255, 255, 255))
        self.rect = self.box.get_rect(center=(x_pos, y_pos))
        self.label_rect = self.label.get_rect(center=(self.rect.center))

    def highlight(self, screen):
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

    def unhighlight(self, screen):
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
            # pygame.draw.rect(screen, "white", (self.border_rect), 3)
            pass

    def state(self, grid_location):
        self.grid_location = grid_location

    def show(self, screen, column):
        screen.blit(self.box, self.rect)
        screen.blit(self.label, self.label_rect)
        self.border_rect = pygame.Rect(self.rect.left, self.rect.top, self.border_x, self.border_y)
        self.border_rect.center = self.rect.center
        # pygame.draw.rect(screen, "white",(self.border_rect), 3)
        if self.grid_location == self.name:
            if self.grid_location == "config":
                if self.name2 == column:
                    self.highlight(screen)
                    pygame.draw.rect(screen, "white", (self.border_rect), 3)
                else:
                    self.unhighlight(screen)
                    if self.border_y > self.height:
                        pygame.draw.rect(screen, "white", (self.border_rect), 3)
            else:
                self.highlight(screen)
                pygame.draw.rect(screen, "white", (self.border_rect), 3)
        else:
            self.unhighlight(screen)
            if self.border_y > self.height:
                pygame.draw.rect(screen, "white", (self.border_rect), 3)

    def blink(self, current_time):
        if self.blinking:
            if current_time - self.duration <= 800:
                if current_time - self.blink_duration >= 0:
                    self.label.set_alpha(0)
                if current_time - self.blink_duration >= 80:
                    self.label.set_alpha(255)
                if current_time - self.blink_duration >= 160:
                    self.blink_duration = current_time
            else:
                self.blinking = False
                self.label.set_alpha(255)


class Small_Button(Button):
    def __init__(self, x_pos, y_pos, label, value, value2, label2, category, option_list):
        super().__init__(x_pos, y_pos, label, label2)
        self.join_rows(option_list)
        self.name = label
        self.category = category
        self.option_list = option_list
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
            # self.set_visual()
        except:
            pass
        self.set_visual()

    def join_rows(self, option_list):
        option_list.rows.append(self)

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        pass

    def visual(self, screen):
        pass


class Header:
    def __init__(self, x_pos, y_pos, label, option_list):
        self.join_rows(option_list)
        self.name = label
        self.width = 600
        self.height = 25
        self.true_y_pos = y_pos
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.option_list = option_list
        self.box = pygame.Surface((self.width, self.height))
        self.box.fill((255, 255, 255))
        self.label = the_font.render(label, True, (0, 0, 0))
        self.rect = self.box.get_rect(center=(x_pos, y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.left + 10, self.rect.centery - 5))

    def join_rows(self, option_list):
        option_list.rows.append(self)

    def scroll(self):
        self.y_pos = self.true_y_pos - self.option_list.lower_bound * 50
        self.rect = self.box.get_rect(center=(self.x_pos, self.y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.left + 10, self.rect.centery - 5))

    def show(self, screen):
        self.scroll()
        screen.blit(self.box, self.rect)
        screen.blit(self.label, self.label_rect)


class Entry_Button(Small_Button):
    def set_value(self, value):
        self.value = value

    def functionality(self, event, pauseUI, menu_current_mode, current_settings, dictionary):
        self.scroll()
        if self.grid_location == self.name:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and menu_current_mode != "entry_button":
                    # enter a key...
                    pauseUI.navigate_to("entry_button")
                if menu_current_mode == "entry_button":
                    if event.key == pygame.K_RETURN:
                        pass
                    elif event.key == pygame.K_ESCAPE:
                        pauseUI.navigate_to(self.category)
                        self.value = current_settings[dictionary[self.name]]
                    else:
                        if "GamePad" not in self.name:
                            current_settings[dictionary[self.name]] = event.key
                            self.value = current_settings[dictionary[self.name]]

                            pauseUI.navigate_to(self.category)
            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == pygame.CONTROLLER_BUTTON_A and menu_current_mode != "entry_button":
                    # enter a key...
                    pauseUI.navigate_to("entry_button")
                if menu_current_mode == "entry_button":
                    if "GamePad" in self.name:
                        current_settings[dictionary[self.name]] = event.button
                        self.value = current_settings[dictionary[self.name]]

                        pauseUI.navigate_to(self.category)

    def scroll(self):
        self.border_y_pos = self.true_y_pos - self.option_list.lower_bound * 50
        self.rect = self.box.get_rect(center=(self.border_x_pos, self.border_y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.midleft))

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        self.toggle = pygame.Surface((30, 30))
        self.toggle_rect = self.toggle.get_rect(center=(770, self.border_y_pos))

    def visual(self, screen, current_settings, dictionary):
        if "GamePad" in self.name:
            self.option = the_font2.render(f"{current_settings[dictionary[self.name]]}", True, (255, 255, 255))
        else:
            self.option = the_font2.render(f"{pygame.key.name(current_settings[dictionary[self.name]])}", True,
                                           (255, 255, 255))
        self.option_rect = self.option.get_rect(midright=(770, self.border_y_pos))
        screen.blit(self.option, self.option_rect)


class Toggle_Button(Small_Button):
    def set_value(self, value):
        self.value = value

    def functionality(self, event, current_settings, dictionary):
        self.scroll()
        if self.grid_location == self.name:

            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None,
                                                        None):
                if self.value == True:
                    current_settings[dictionary[self.name]] = False
                else:
                    current_settings[dictionary[self.name]] = True
        self.value = current_settings[dictionary[self.name]]

    def scroll(self):
        self.border_y_pos = self.true_y_pos - self.option_list.lower_bound * 50
        self.rect = self.box.get_rect(center=(self.border_x_pos, self.border_y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.midleft))

        self.toggle_rect = self.toggle.get_rect(center=(770, self.border_y_pos))

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        self.toggle = pygame.Surface((30, 30))
        self.toggle_rect = self.toggle.get_rect(center=(770, self.border_y_pos))

    def visual(self, screen, current_settings, dictionary):
        screen.blit(self.toggle, self.toggle_rect)
        if current_settings[dictionary[self.name]]:
            self.toggle.fill("white")
        else:
            self.toggle.fill("grey5")


class Radio_Button(Small_Button):
    def set_value(self, value):
        self.options = value
        self.order = 0
        self.value = self.options[self.order]

    def functionality(self, event, current_settings, dictionary):
        self.scroll()
        if self.grid_location == self.name:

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

            current_settings[dictionary[self.name]] = self.options[self.order]
        self.value = current_settings[dictionary[self.name]]
        self.order = self.options.index(self.value)

    def scroll(self):
        self.border_y_pos = self.true_y_pos - self.option_list.lower_bound * 50
        self.rect = self.box.get_rect(center=(self.border_x_pos, self.border_y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.midleft))

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        pass

    def visual(self, screen, current_settings, dictionary):
        self.option = the_font2.render(f"{current_settings[dictionary[self.name]]}", True, (255, 255, 255))
        self.option_rect = self.option.get_rect(midright=(770, self.border_y_pos))
        screen.blit(self.option, self.option_rect)


class Slider_Button(Small_Button):
    def set_value(self, value, max):
        self.max = max
        self.value = value

    def functionality(self, event, current_settings, dictionary):
        self.scroll()
        if self.grid_location == self.name:
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                current_settings[dictionary[self.name]] += 1
            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                current_settings[dictionary[self.name]] -= 1

            if current_settings[dictionary[self.name]] > self.max:
                current_settings[dictionary[self.name]] = 0
            if current_settings[dictionary[self.name]] < 0:
                current_settings[dictionary[self.name]] = self.max
            self.value = current_settings[dictionary[self.name]]

    def scroll(self):
        self.border_y_pos = self.true_y_pos - self.option_list.lower_bound * 50
        self.rect = self.box.get_rect(center=(self.border_x_pos, self.border_y_pos))
        self.label_rect = self.label.get_rect(midleft=(self.rect.midleft))

        self.bar_rect = self.bar.get_rect(midright=(780, self.border_y_pos))
        self.meter_rect = self.bar_rect.topleft

    def set_visual(self):
        # add to all button classes - slider, toggle, radio UI displayed onto button
        self.bar = pygame.Surface((200, 20))
        self.bar.fill("grey5")
        self.bar_rect = self.bar.get_rect(midright=(780, self.border_y_pos))
        self.meter = pygame.Surface(((200 / self.max) * self.value, 20))
        self.meter_rect = self.bar_rect.topleft

    def visual(self, screen, current_settings, dictionary):
        self.meter = pygame.Surface(((200 / self.max) * current_settings[dictionary[self.name]], 20))
        self.meter.fill("white")
        screen.blit(self.bar, self.bar_rect)
        screen.blit(self.meter, self.meter_rect)


sound_options_list = [["Master Volume", "slider", 20, 20],
                      ["BGM Volume", "slider", 20, 20],
                      ["SFX Volume", "slider", 20, 20],
                      ]

input_options_list = [
    ["P1 - Input Device", "radio", device_input.device_manager.joystick_names],
    ["P2 - Input Device", "radio", device_input.device_manager.joystick_names],
    ["P1 Stick Deadzone", "slider", 3, 9],
    ["P2 Stick Deadzone", "slider", 3, 9],
    ["P1 Keyboard", "header"],
    ["P1 - Up", "entry", pygame.K_w],
    ["P1 - Down", "entry", pygame.K_s],
    ["P1 - Right", "entry", pygame.K_d],
    ["P1 - Left", "entry", pygame.K_a],
    ["P1 - Select", "entry", pygame.K_z],
    ["P1 - Cancel", "entry", pygame.K_x],
    ["P1 Controller", "header"],
    ["P1 - GamePad - Up", "entry", pygame.CONTROLLER_BUTTON_DPAD_UP],
    ["P1 - GamePad - Down", "entry", pygame.CONTROLLER_BUTTON_DPAD_DOWN],
    ["P1 - GamePad - Right", "entry", pygame.CONTROLLER_BUTTON_RIGHTSHOULDER],
    ["P1 - GamePad - Left", "entry", pygame.CONTROLLER_BUTTON_LEFTSHOULDER],
    ["P1 - GamePad - Select", "entry", pygame.CONTROLLER_BUTTON_A],
    ["P1 - GamePad - Cancel", "entry", pygame.CONTROLLER_BUTTON_B],
    ["P2 Keyboard", "header"],
    ["P2 - Up", "entry", pygame.K_UP],
    ["P2 - Down", "entry", pygame.K_DOWN],
    ["P2 - Right", "entry", pygame.K_RIGHT],
    ["P2 - Left", "entry", pygame.K_LEFT],
    ["P2 - Select", "entry", pygame.K_LEFTBRACKET],
    ["P2 - Cancel", "entry", pygame.K_RIGHTBRACKET],
    ["P2 Controller", "header"],
    ["P2 - GamePad - Up", "entry", pygame.CONTROLLER_BUTTON_DPAD_UP],
    ["P2 - GamePad - Down", "entry", pygame.CONTROLLER_BUTTON_DPAD_DOWN],
    ["P2 - GamePad - Right", "entry", pygame.CONTROLLER_BUTTON_RIGHTSHOULDER],
    ["P2 - GamePad - Left", "entry", pygame.CONTROLLER_BUTTON_LEFTSHOULDER],
    ["P2 - GamePad - Select", "entry", pygame.CONTROLLER_BUTTON_A],
    ["P2 - GamePad - Cancel", "entry", pygame.CONTROLLER_BUTTON_B],
]

display_options_list = [["Resolution", "radio", ["960x720", "1280x960"]],
                        ]

gameplay_options_list = [["placeholder", "toggle", True],
                         ]

default_sound_settings = []
default_input_settings = []
default_display_settings = []
default_gameplay_settings = []

saved_sound_settings = []
saved_input_settings = []
saved_display_settings = []
saved_gameplay_settings = []

current_sound_settings = []
current_input_settings = []
current_display_settings = []
current_gameplay_settings = []

sound_dictionary = {}
input_dictionary = {}
display_dictionary = {}
gameplay_dictionary = {}


class List_Navigation:
    def __init__(self, options_list, pauseUI, category):
        # the menu for sound, input, display, options
        global default_sound_settings
        global default_input_settings
        global default_display_settings
        global default_gameplay_settings

        global saved_sound_settings
        global saved_input_settings
        global saved_display_settings
        global saved_gameplay_settings

        global current_sound_settings
        global current_input_settings
        global current_display_settings
        global current_gameplay_settings

        global sound_dictionary
        global input_dictionary
        global display_dictionary
        global gameplay_dictionary

        self.set_entry_button_message()
        self.options_list = options_list
        self.pauseUI = pauseUI
        self.category = category
        self.buttons = []
        self.button_order = []
        self.headers = []
        self.rows = []
        self.lower_bound = 0
        self.upper_bound = 8
        self.sound_index = 0
        self.input_index = 0
        self.display_index = 0
        self.gameplay_index = 0
        x_pos = 480
        y_pos = 100
        for o in options_list:
            if o[1] == "small":
                self.buttons.append(Small_Button(x_pos, y_pos, o[0], None, None, None, category, self))
            elif o[1] == "header":
                self.headers.append(Header(x_pos, y_pos, o[0], self))
            elif o[1] == "entry":
                self.buttons.append(Entry_Button(x_pos, y_pos, o[0], o[2], None, None, category, self))
                self.set_default(o, o[2])
            elif o[1] == "toggle":
                self.buttons.append(Toggle_Button(x_pos, y_pos, o[0], o[2], None, None, category, self))
                self.set_default(o, o[2])
            elif o[1] == "slider":
                self.buttons.append(Slider_Button(x_pos, y_pos, o[0], o[2], o[3], None, category, self))
                self.set_default(o, o[2])
            elif o[1] == "radio":
                self.buttons.append(Radio_Button(x_pos, y_pos, o[0], o[2], None, None, category, self))
                self.set_default(o, o[2][0])
            if o[1] != "header":
                self.button_order.append(o[0])  # adds only buttons to a list for self.location to refer to
            y_pos += 50
        self.get_settings(saved_sound_settings, current_sound_settings, "[sound]")

        self.get_settings(saved_input_settings, current_input_settings, "[input]")

        self.get_settings(saved_display_settings, current_display_settings, "[display]")

        self.get_settings(saved_gameplay_settings, current_gameplay_settings, "[gameplay]")

        self.options_list.append(
            ["config"])  # adds a space for "back", "save", "discard", "restore default" to be used in the list
        self.button_order.append("config")
        self.button_order.append("none")  # adds a none existent button to be selected while not in a list, removes
        # interference when entering a list with a toggle button/entry button as its first option, otherwise the
        # button will be interacted with when entering a list
        self.back_button = Button(192, 600, "config", 0)
        self.save_button = Button(384, 600, "config", 1)
        self.discard_button = Button(576, 600, "config", 2)
        self.restore_button = Button(768, 600, "config", 3)

        self.location = len(self.buttons) + 1  # if this was 0 when entering a list, the enter button would also
        # activate a toggle button if location 0 were to be one, setting a location out of bounds means a button that
        # doesn't exist is interacted with before returning back to an existing button
        self.column = 0

    def set_default(self, o, value):  # runs once at every execution of program
        if self.options_list == sound_options_list:
            default_sound_settings.append(value)
            sound_dictionary[o[0]] = self.sound_index
            self.sound_index += 1
        if self.options_list == input_options_list:
            default_input_settings.append(value)
            input_dictionary[o[0]] = self.input_index
            self.input_index += 1
        if self.options_list == display_options_list:
            default_display_settings.append(value)
            display_dictionary[o[0]] = self.display_index
            self.display_index += 1
        if self.options_list == gameplay_options_list:
            default_gameplay_settings.append(value)
            gameplay_dictionary[o[0]] = self.gameplay_index
            self.gameplay_index += 1

    def save_settings(self, saved_settings, current_settings, section):
        del saved_settings[:]
        with open("settings.txt", "r") as custom_settings:
            lines = custom_settings.readlines()  # read all lines into memory

        index = 0
        in_section = False
        updated_lines = []

        for line in lines:
            stripped_line = line.strip("\n")  # remove trailing newline for comparison
            # Detect section start
            if stripped_line == section:
                in_section = True
                updated_lines.append(line)  # keep the section label
                continue

            # detect section end (another section or empty line)
            if in_section:
                if stripped_line.startswith("[") or stripped_line == "":
                    in_section = False  # stop modifying

                else:
                    key, _ = stripped_line.split("=", 1)  # get key
                    new_value = current_settings[index]
                    if isinstance(new_value, str):
                        line = f"{key}='{new_value}'\n"  # update value
                    else:
                        line = f"{key}={new_value}\n"  # update value
                    saved_settings.append(current_settings[index])  # update saved settings list
                    index += 1

            updated_lines.append(line)  # append modified or unchanged line
        # Write back to custom_settings
        with open("settings.txt", "w") as custom_settings:
            custom_settings.writelines(updated_lines)  # write all updated lines at once

    def discard_settings(self, saved_settings, current_settings):
        del current_settings[:]
        for o in saved_settings:
            current_settings.append(o)

    def restore_default(self, saved_settings, current_settings, default_settings, section):
        del saved_settings[:]
        del current_settings[:]
        with open("settings.txt", "r") as custom_settings:
            lines = custom_settings.readlines()  # read all lines into memory

        index = 0
        in_section = False
        updated_lines = []

        for line in lines:
            stripped_line = line.strip("\n")  # remove trailing newline for comparison
            # Detect section start
            if stripped_line == section:
                in_section = True
                updated_lines.append(line)  # keep the section label
                continue

            # detect section end (another section or empty line)
            if in_section:
                if stripped_line.startswith("[") or stripped_line == "":
                    in_section = False  # Stop modifying

                else:
                    key, _ = stripped_line.split("=", 1)  # get key
                    new_value = default_settings[index]
                    if isinstance(new_value, str):
                        line = f"{key}='{new_value}'\n"  # update value
                    else:
                        line = f"{key}={new_value}\n"  # update value
                    saved_settings.append(default_settings[index])  # update saved settings and current settings list
                    current_settings.append(default_settings[index])
                    index += 1

            updated_lines.append(line)  # append modified or unchanged line
        # Write back to custom_settings
        with open("settings.txt", "w") as custom_settings:
            custom_settings.writelines(updated_lines)  # write all updated lines at once

    def get_settings(self, saved_settings, current_settings, section):
        del saved_settings[:]
        del current_settings[:]
        custom_settings = open("settings.txt", "r")
        in_section = False
        for line in custom_settings:
            true_line = line.strip("\n")
            # Detect section start
            if true_line == section:
                in_section = True
                continue  # Skip the label itself

            # detect section end (another section or empty line)
            if in_section:
                if line.startswith("[") or line == "":  # New section or blank line
                    break
                option = ast.literal_eval((line.split("="))[1].strip("\n"))
                current_settings.append(option)
                saved_settings.append(option)

    def set_entry_button_message(self):
        self.entry_message = the_font.render("enter a key...", True, (255, 255, 255))
        self.entry_message_rect = self.entry_message.get_rect(center=(480, 360))

    def navigation(self, event):
        if self.location == len(self.buttons):  # if location == config section, use left and right to navigate
            if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
                self.column += 1

            if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                        [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
                self.column -= 1

        if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
            self.location += 1

        if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_UP], [1, -0.4], None):
            self.location -= 1

    def check_bounds(self):
        if self.location >= len(self.buttons) + 1:  # adding 1 to create space in the list for "config" buttons
            self.location = 0
        if self.location <= -1:
            self.location = len(self.buttons)  # self.location = len(self.buttons) +1 -1
        if self.column >= 4:
            self.column = 0
        if self.column <= -1:
            self.column = 3

    def check_location(self):
        for button in self.buttons:
            button.state(self.button_order[self.location])
        self.back_button.state(self.button_order[self.location])
        self.save_button.state(self.button_order[self.location])
        self.discard_button.state(self.button_order[self.location])
        self.restore_button.state(self.button_order[self.location])

    def scroll(self):
        try:
            self.current_row = self.rows.index(self.buttons[self.location])
            if self.current_row >= self.upper_bound:
                self.upper_bound += 1
                self.lower_bound += 1
            if self.current_row < self.lower_bound:
                self.upper_bound -= 1
                self.lower_bound -= 1
        except IndexError:
            pass

    def show(self, screen, current_time, menu_current_mode):
        self.scroll()
        if menu_current_mode == self.category:
            for row in range(self.lower_bound - 1,
                             self.upper_bound + 1):  # only buttons between the bounds display if list is too long
                try:
                    try:
                        self.rows[row].show(screen, None)
                    except TypeError:
                        self.rows[row].show(screen)
                except:
                    pass
                try:
                    if self.rows[row].category == "sound":
                        self.rows[row].visual(screen, current_sound_settings, sound_dictionary)
                    if self.rows[row].category == "input":
                        self.rows[row].visual(screen, current_input_settings, input_dictionary)
                    if self.rows[row].category == "display":
                        self.rows[row].visual(screen, current_display_settings, display_dictionary)
                    if self.rows[row].category == "gameplay":
                        self.rows[row].visual(screen, current_gameplay_settings, gameplay_dictionary)
                except:
                    pass
            self.back_button.show(screen, self.column)
            self.save_button.show(screen, self.column)
            self.discard_button.show(screen, self.column)
            self.restore_button.show(screen, self.column)
            self.save_button.blink(current_time)
            self.discard_button.blink(current_time)
            # for header in self.headers:
            #     header.show(screen)
        if menu_current_mode == "entry_button":
            screen.blit(self.entry_message, self.entry_message_rect)

    def button_functionality(self, event, PauseUI, menu_current_mode):  # put in play_events()

        # if self.pauseUI.current_menu == self.category:
        for button in self.buttons:
            try:
                if button.category == "sound":
                    button.functionality(event, PauseUI, menu_current_mode, current_sound_settings, sound_dictionary)
                if button.category == "input":
                    button.functionality(event, PauseUI, menu_current_mode, current_input_settings, input_dictionary)
                if button.category == "display":
                    button.functionality(event, PauseUI, menu_current_mode, current_display_settings,
                                         display_dictionary)
                if button.category == "gameplay":
                    button.functionality(event, PauseUI, menu_current_mode, current_gameplay_settings,
                                         gameplay_dictionary)
            except:
                try:
                    if button.category == "sound":
                        button.functionality(event, current_sound_settings, sound_dictionary)
                    if button.category == "input":
                        button.functionality(event, current_input_settings, input_dictionary)
                    if button.category == "display":
                        button.functionality(event, current_display_settings, display_dictionary)
                    if button.category == "gameplay":
                        button.functionality(event, current_gameplay_settings, gameplay_dictionary)
                except:
                    pass

    def config_functionality(self, saved_settings, current_settings, default_settings, pauseUI, section):
        if self.location == len(self.buttons):  # Go Back
            if self.column == 0:
                if current_settings != saved_settings:
                    self.saving_indicator()
                else:
                    self.location = len(
                        self.buttons) + 1  # if this was 0 when entering a list, the enter button would also
                    # activate a toggle button if location 0 were to be one, setting a location out of bounds means a button that
                    # doesn't exist is interacted with before returning back to an existing button
                    pauseUI.navigate_to("settings")
            elif self.column == 1:  # Save Settings
                self.save_settings(saved_settings, current_settings, section)
                settings.save(self.category)
            elif self.column == 2:  # Revert Changes
                self.discard_settings(saved_settings, current_settings)
            elif self.column == 3:  # Restore Default Settings
                self.restore_default(saved_settings, current_settings, default_settings, section)
                settings.save(self.category)

    def saving_indicator(self):
        self.save_button.duration = pygame.time.get_ticks()
        self.discard_button.duration = pygame.time.get_ticks()
        self.save_button.blink_duration = pygame.time.get_ticks()
        self.save_button.blink_duration = pygame.time.get_ticks()
        self.save_button.blinking = True
        self.discard_button.blinking = True

    def reset(self):
        self.location = len(self.buttons) + 1  # if this was 0 when entering a list, the enter button would also
        # activate a toggle button if location 0 were to be one, setting a location out of bounds means a button that
        # doesn't exist is interacted with before returning back to an existing button


class Settings:
    def __init__(self):
        pass

    def get_all(self, game_play, device_input, window):
        self.game_play = game_play
        self.device_input = device_input
        self.window = window

    def save(self, list):
        if list == "display":
            window = saved_display_settings[display_dictionary["Resolution"]].split(
                "x")  # "1280x960" --> ["1280", "960"]
            window_width = int(window[0])
            window_height = int(window[1])
            self.window = pygame.display.set_mode((window_width, window_height))
        if list == "input":
            self.device_input.p1_controls.save(saved_input_settings, input_dictionary)
            self.device_input.p2_controls.save(saved_input_settings, input_dictionary)


settings = Settings()
