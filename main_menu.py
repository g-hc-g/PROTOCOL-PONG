import pygame, random, math, sys, particle_entities, device_input
import arcade_menu, account_menu, story_menu, leaderboard_menu
from sound_manager import *

the_font = pygame.font.Font("fonts/ThirteenPixel.ttf", 90)
the_font2 = pygame.font.Font("fonts/SmallBoldPixel.ttf", 200)
the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 40)
the_font4 = pygame.font.Font("fonts/numbers.ttf", 60)


class Menu:
    def __init__(self, gamestate, start_button):
        self.menu_state = 0
        self.modes_order = 0
        self.press = True
        self.start_button = start_button
        self.modes_graph = {"main": ["settings", "account", "story", "arcade", "leaderboard", "login_prompt"],
                            "settings": ["main", "sound", "input", "display", "gameplay"],
                            "sound": ["settings"],
                            "input": ["settings", "entry_button"],
                            "entry_button": ["input"],
                            "gameplay": ["settings"],
                            "display": ["settings"],
                            "account": ["main"],
                            "story": ["main", "arcade", "login_prompt"],
                            "arcade": ["main", "story"],
                            "leaderboard":["main"],
                            "login_prompt":["main", "story"]
                            }
        self.current_mode = "main"

    def navigate_to(self, mode):  # searches if mode is an adjacent node to the current mode, and sets it to the new current mode if so
        if mode in self.modes_graph.get(self.current_mode, []):
            self.current_mode = mode

    def state(self, event, engine, ball, p1, p2, p1_ability_system, p2_ability_system, p1_controls, p2_controls,  # handles navigation function and changes states depending on user input
              balcony, city, city_back, settings_interface, sound_list, input_list, display_list, gameplay_list,
              settings_navigation, start_button, mode_wheel, matchmaker, screen):
        if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None, None):
            mode_wheel.flicker()
            if self.menu_state == 0:
                balcony.camera_sin = math.degrees(math.asin(math.sin(math.radians(
                    balcony.camera_sin)) + 1))  # sets to max degrees needed left to move to position in a sine motion
                city.camera_sin = math.degrees(math.asin(math.sin(math.radians(city.camera_sin)) + 1))
                city_back.camera_sin = math.degrees(math.asin(math.sin(math.radians(city_back.camera_sin)) + 1))
                self.menu_state = 1

                SFX_Channel.play(check)

            if self.menu_state != 0 and start_button.active == False:
                if self.current_mode == "main":
                    SFX_Channel.play(select)
                    self.menu_state = 2
                    if self.modes_order == -3:
                        self.navigate_to("settings")
                    if self.modes_order == -2:
                        self.navigate_to("account")
                    if self.modes_order == -1:
                        self.navigate_to("leaderboard")
                        leaderboard_menu.get_leaderboard_data()
                    if self.modes_order == 0:
                        if account_menu.logged_in:
                            self.navigate_to("story")
                        else:
                            self.menu_state = 1
                            self.navigate_to("login_prompt")
                    if self.modes_order == 1:
                        self.navigate_to("arcade")
                elif self.current_mode == "login_prompt":
                    self.menu_state = 2
                    self.navigate_to("story")
                elif self.current_mode == "arcade":
                    arcade_menu.enter(self)
                elif self.current_mode == "account":
                    account_menu.enter(self)
                elif self.current_mode == "story":
                    story_menu.enter(self)
                elif self.current_mode == "leaderboard":
                    leaderboard_menu.enter(self)

                elif self.current_mode == "settings":
                    settings_navigation.enter(self)
                elif self.current_mode == "sound" or self.current_mode == "input" or self.current_mode == "display" or self.current_mode == "gameplay":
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

        if device_input.device_manager.decide_input(event, [pygame.K_ESCAPE], [pygame.CONTROLLER_BUTTON_B], None, None):
            SFX_Channel.play(back)

            if self.menu_state != 0:

                if self.current_mode == "main":
                    if self.modes_order == 0 or self.modes_order == -1 or self.modes_order == -2 or self.modes_order == -3:
                        balcony.camera_sin = math.degrees(math.asin(math.sin(math.radians(
                            balcony.camera_sin)) - 1))  # sets to max degrees needed left to move to position in a sine motion
                        city.camera_sin = math.degrees(math.asin(math.sin(math.radians(city.camera_sin)) - 1))
                        city_back.camera_sin = math.degrees(math.asin(math.sin(math.radians(city_back.camera_sin)) - 1))
                    else:
                        balcony.camera_sin = -90
                        city.camera_sin = -90
                        city_back.camera_sin = -90
                    self.menu_state = 0
                    self.modes_order = 0
                    transition.position = "down"
                if self.current_mode == "settings":
                    self.navigate_to("main")
                    self.menu_state = 1
                if self.current_mode == "sound":
                    if settings_interface.current_sound_settings == settings_interface.saved_sound_settings:
                        sound_list.reset()
                        self.navigate_to("settings")
                    else:
                        sound_list.saving_indicator()
                if self.current_mode == "input":
                    if settings_interface.current_input_settings == settings_interface.saved_input_settings:
                        input_list.reset()
                        self.navigate_to("settings")
                    else:
                        input_list.saving_indicator()
                if self.current_mode == "display":
                    if settings_interface.current_display_settings == settings_interface.saved_display_settings:
                        display_list.reset()
                        self.navigate_to("settings")
                    else:
                        display_list.saving_indicator()
                if self.current_mode == "gameplay":
                    if settings_interface.current_gameplay_settings == settings_interface.saved_gameplay_settings:
                        gameplay_list.reset()
                        self.navigate_to("settings")
                    else:
                        gameplay_list.saving_indicator()
                if self.current_mode == "login_prompt":
                    self.navigate_to("main")
                if self.current_mode == "arcade":
                    arcade_menu.escape(self)
                if self.current_mode == "account":
                    account_menu.escape(self)
                if self.current_mode == "story":
                    story_menu.escape(self)
                    pass
                if self.current_mode == "leaderboard":
                    leaderboard_menu.escape(self)
                    pass

        if self.menu_state != 0 and start_button.active == False:
            if self.current_mode == "main":
                if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d], [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0,0.4], None):
                    mode_wheel.flicker()
                    self.modes_order += 1
                    if self.modes_order == 1:
                        transition.position = "up"
                    if self.modes_order > 1:
                        self.modes_order = 1
                    SFX_Channel.play(tick)
                if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a], [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0,-0.4], None):
                    mode_wheel.flicker()
                    self.modes_order -= 1
                    if self.modes_order == 0:
                        transition.position = "down"
                    if self.modes_order < -3:
                        self.modes_order = -3
                    SFX_Channel.play(tick)

    def manage_modes(self, surface):
        transition.move(surface)
        if self.current_mode == "login_prompt":
            shade = pygame.Surface((960, 720))
            shade.set_alpha(170)
            shade_rect = shade.get_rect(topleft = (0,0))
            surface.blit(shade, shade_rect)
            login_prompt_text1 = the_font4.render("NOT LOGGED IN", False, "white")
            login_prompt_rect1 = login_prompt_text1.get_rect(center = (480, 350))
            surface.blit(login_prompt_text1, login_prompt_rect1)
            login_prompt_text2 = the_font3.render("HIGHSCORES WILL NOT BE SAVED", False, "white")
            login_prompt_rect2 = login_prompt_text2.get_rect(center=(480, 400))
            surface.blit(login_prompt_text2, login_prompt_rect2)
            login_prompt_text3 = the_font3.render("PRESS ENTER TO CONTINUE", False, "white")
            login_prompt_rect3 = login_prompt_text3.get_rect(center=(480, 600))
            surface.blit(login_prompt_text3, login_prompt_rect3)


class Mode_Wheel:
    def __init__(self):
        self.mode_list = {-3: ["  SETTINGS >", "set your preferences"],
                          -2: ["< ACCOUNT >", "be known"],
                          -1: ["< LEADERBOARD >", "only the best"],
                          0: ["< PROTOCOL >", "story mode"],
                          1: ["< ARCADE  ", "casual play"],
                          }
        self.visible = True
        self.alpha = 255

    def show(self, surface, menu):
        self.text = the_font4.render(self.mode_list[menu.modes_order][0], False, "white")
        self.text_rect = self.text.get_rect(center=(480, 600))
        self.desc = the_font3.render(self.mode_list[menu.modes_order][1], True, "white")
        self.desc_rect = self.desc.get_rect(center=(480, 650))
        self.text.set_alpha(self.alpha)
        self.desc.set_alpha(self.alpha)
        if self.alpha < 255:
            self.alpha += 13
        if self.alpha > 255:
            self.alpha = 255
        if self.alpha % 2 != 0:
            surface.blit(self.text, self.text_rect)
            surface.blit(self.desc, self.desc_rect)

    def flicker(self):
        self.alpha = 0


class Transition:
    def __init__(self):
        self.image = pygame.Surface((970, 820))
        self.rect = self.image.get_rect(midtop=(480, 720))
        self.position = "down"

    def move(self, surface):
        if self.position == "down":
            self.down(surface)
        if self.position == "up":
            self.up(surface)

    def down(self, surface):
        if self.rect.top < 720:
            self.rect.y += 90
            surface.blit(self.image, self.rect)

    def up(self, surface):
        if self.rect.bottom > 0:
            self.rect.y -= 90
            surface.blit(self.image, self.rect)


transition = Transition()


class Splash:
    # display my logo for splash screen before entering main menu
    def __init__(self):
        self.smile = pygame.image.load("assets/splash_art/splash_smile.png").convert_alpha()
        self.name = the_font4.render("GG", False, "white")
        self.smile_rect = self.smile.get_rect(topleft=(420, 300))
        self.name_rect = self.name.get_rect(center=(480, 450))
        self.frame = -5
        self.avatar_toggle = False
        self.duration = 0

        self.done = False

    def splash(self, screen):
        screen.blit(self.smile, self.smile_rect, (
        (self.smile_rect.width / 22) * int(self.frame), 0, self.smile_rect.width / 22, self.smile_rect.height))
        if self.frame < 22:
            self.frame += 0.3
        else:
            if self.duration < 1:
                screen.blit(self.name, self.name_rect)
                self.avatar_toggle = True
            if self.duration > 1:
                self.avatar_toggle = False
            if self.duration > 1.6:
                self.done = True
            self.duration += 0.011

    def click(self):
        #  when fall() ends and logo_rect.centery == 280, trigger click()
        pass


class Menu_logo(pygame.sprite.Sprite):  # PING PONG 2 Title Screen Text
    def __init__(self, text, col, x_pos, y_pos, font, delay):
        pygame.sprite.Sprite.__init__(self)
        self.image = font.render(text, True, col)
        self.rect = self.image.get_rect(center=(x_pos, y_pos))
        self.sin_shift = delay
        self.y_pos = y_pos

    def shift(self):  # text shifts up and down
        if self.sin_shift > 360:
            self.sin_shift = 0
        else:
            self.sin_shift += 1
        self.y_pos += math.sin(math.radians(self.sin_shift)) * 0.3  # smooth sin wave movement
        self.rect.centery = self.y_pos


class Start_button:  # "Press Enter to Start" button
    def __init__(self):
        self.image = the_font3.render("PRESS ENTER TO START", True, "white")
        self.rect = self.image.get_rect(center=(480, 620))
        self.box = pygame.Surface((960, 20))
        self.box_rect = self.box.get_rect(topleft=(0, 620))
        self.arrow_r = the_font3.render(">", True, "white")
        self.arrow_l = the_font3.render("<", True, "white")
        self.arrow_r_x = 680
        self.arrow_l_x = 280
        self.arrow_r_rect = self.arrow_r.get_rect(center=(self.arrow_r_x, 620))
        self.arrow_l_rect = self.arrow_l.get_rect(center=(self.arrow_l_x, 620))
        # self.fx_1 = particle_entities.Particle()
        # self.fx_2 = particle_entities.Particle()
        # self.fx_1.rectangle(480,550,255,255,255, 255,40,960,1)
        # self.fx_2.rectangle(480, 550, 255,255,255,255, 40, 960, -1)
        self.sin_shift = 90
        self.opacity = 255
        self.active = False
        self.duration = pygame.time.get_ticks()

    def show(self, surface):
        self.active = True
        self.opacity = 255
        self.box.fill("grey5")
        self.image.set_alpha(self.opacity)
        self.box.set_alpha(200)
        surface.blit(self.box, self.box_rect)
        surface.blit(self.image, self.rect)
        surface.blit(self.arrow_r, self.arrow_r_rect)
        surface.blit(self.arrow_l, self.arrow_l_rect)
        if self.sin_shift > 360:
            self.sin_shift = 0
        else:
            self.sin_shift += 7
        self.arrow_r_x += math.sin(math.radians(self.sin_shift)) * -1  # smooth sin wave movement
        self.arrow_l_x += math.sin(math.radians(self.sin_shift)) * 1
        self.arrow_r_rect.centerx = self.arrow_r_x
        self.arrow_l_rect.centerx = self.arrow_l_x

    def fade(self, surface, current_time):
        self.image.set_alpha(self.opacity)
        if self.active:
            if self.opacity > 0:
                if current_time - self.duration >= 60:
                    surface.blit(self.image, self.rect)
                if current_time - self.duration >= 120:
                    self.duration = current_time
                self.opacity -= 10
            else:
                self.active = False


class Background:
    # Menu arcade themed background - backdrop, arcade machine, people walking, players on machine
    # parallax effect
    def __init__(self, max_frames, x_pos, y_pos, sprite_sheet, transition_location, mode):
        self.image = pygame.image.load(sprite_sheet).convert_alpha()
        self.rect = self.image.get_rect(topleft=(x_pos, y_pos))
        self.frame = 0
        self.max_frames = max_frames
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.duration = pygame.time.get_ticks()
        self.sin = 0
        self.camera_shift = 0
        self.camera_sin = -90
        self.transition_location = transition_location
        self.mode = mode

    def show(self, surface, current_time, depth, menu):
        if self.transition_location == "down":
            if transition.rect.centery > 360 and transition.position != self.transition_location or menu.modes_order == self.mode and transition.rect.centery > 360:
                surface.blit(self.image, (self.rect.x + (self.camera_shift * depth), self.rect.y), (
                    (self.rect.width / self.max_frames) * self.frame, self.y_pos, self.rect.width / self.max_frames,
                    self.rect.height))
        if self.transition_location == "up":
            if transition.rect.centery < 360 and transition.position != self.transition_location or menu.modes_order == self.mode and transition.rect.centery < 360:
                surface.blit(self.image, (self.rect.x + (self.camera_shift * depth), self.rect.y), (
                    (self.rect.width / self.max_frames) * self.frame, self.y_pos, self.rect.width / self.max_frames,
                    self.rect.height))
        if current_time - self.duration >= 150:
            self.frame += 1
            if self.frame > self.max_frames - 1:
                self.frame = 0
            self.duration = current_time

    def drift(self, amount, speed):
        self.rect.y = (self.y_pos + amount) + amount * math.cos(math.radians(self.sin))
        self.sin += speed
        if self.sin > 360:
            self.sin_shift = 0

    def camera_left(self, start_button):
        self.camera_shift = math.sin(math.radians(self.camera_sin))
        if self.camera_sin < 90 and start_button.active == False:
            self.camera_sin += 2.5

    def camera_right(self):
        self.camera_shift = math.sin(math.radians(self.camera_sin)) + 1
        if self.camera_sin > -90:
            self.camera_sin -= 2.5

# menu buttons will be executed in PP2.py when engine.state == 0




