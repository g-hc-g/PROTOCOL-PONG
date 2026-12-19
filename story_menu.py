import math

import pygame, device_input, arcade_menu

settings_interface = None


def get_settings_interface(s):
    global settings_interface
    settings_interface = s
def get_chars(c):
    global chars
    chars = dict(c)
    chars.pop("GameBoy")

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


graph = {"main": ["section1", "section2", "section3"],
         "section1": ["main"],
         "section2": ["main"],
         "section3": ["main"],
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
current_boss = ""
chars = {}
arcade_menu_story_toggle = False

# Global Variables---------------------------------------------------------------------------------------

main_screen_cursor = 0
level_label_alpha = 255

# Screen State Manager!!!---------------------------------------------------------------------------------------
def enter(menu):
    if current_mode == "main":
        global arcade_menu_story_toggle
        arcade_menu_story_toggle = True
        if main_screen_cursor == 0:
            navigate_to("section1")
            # randomizer_current_row = -2     stick cursor out of bounds to avoid double-entering bug, this happens if the first button's function isn't in this main enter() function.
        if main_screen_cursor == 1:
            navigate_to("section2")
        if main_screen_cursor == 2:
            navigate_to("section3")
    else:
        global current_boss
        current_boss = levels[main_screen_cursor].bosses[levels[main_screen_cursor].cursor][0]
        if current_boss != "WIP":  # checks the currently selected stage/bossbattle
            arcade_menu.story_mode_boss_fight_setup(current_boss)
            menu.navigate_to("arcade")



def escape(menu):
    global char_selection
    if current_mode == "main":
        menu.navigate_to("main")
        menu.menu_state = 1
    if current_mode != "main":
        global arcade_menu_story_toggle
        arcade_menu_story_toggle = False
        navigate_to("main")



def navigate_to(section):    # searches if mode is an adjacent node to the current mode, and sets it to the new current mode if so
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


def run(event):  # run in PP2.py
    if current_mode == "main":
        main_screen(event)
    if current_mode == "section1":
        level1.screen(event)
    if current_mode == "section2":
        level2.screen(event)
    if current_mode == "section3":
        level3.screen(event)




def display(surface, p2):  # run in PP2.py
    if current_mode == "main":
        display_main_screen(surface)
    if current_mode == "section1":
        level1.display_screen(surface, p2)
    if current_mode == "section2":
        level2.display_screen(surface, p2)
    if current_mode == "section3":
        level3.display_screen(surface, p2)

# Main_Screen-------------------------------------------------------------------------------------------------

def main_screen(event):
    global main_screen_cursor
    if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0,0.4], None):
        main_screen_level_label_flicker()
        if main_screen_cursor < 3:
            main_screen_cursor += 1
    if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
        main_screen_level_label_flicker()
        if main_screen_cursor > 0:
            main_screen_cursor -= 1

# Levels-------------------------------------------------------------------------------------------------
def display_main_screen(surface):
    square = pygame.Surface((20,20))
    square.fill("red")
    square_rect = square.get_rect(center=(480, 360))
    surface.blit(square, square_rect)

    mode_list = {0: ["  CITY SECTOR >", "LEVEL 1"],
                      1: ["< METAMIND >", "LEVEL 2"],
                      2: ["< PRISM >", "LEVEL 3"],
                      3: ["< HORIZON  ", "LEVEL 4"],
                      }
    visible = True

    global level_label_alpha
    level_label = the_font4.render(mode_list[main_screen_cursor][0], False, "white")
    level_label_rect = level_label.get_rect(center=(480, 600))
    desc = the_font6.render(mode_list[main_screen_cursor][1], True, "white")
    desc_rect = desc.get_rect(center=(480, 650))
    level_label.set_alpha(level_label_alpha)
    desc.set_alpha(level_label_alpha)
    if level_label_alpha < 255:
        level_label_alpha += 13
    if level_label_alpha > 255:
        level_label_alpha = 255
    if level_label_alpha % 2 != 0:
        surface.blit(level_label, level_label_rect)
        surface.blit(desc, desc_rect)


def main_screen_level_label_flicker():
    global level_label_alpha
    level_label_alpha = 0


class Level:
    def __init__(self, bosses, level):
        self.bosses = bosses
        self.level = level
        self.refresh()

        self.pathway = pygame.Surface((600, 2))
        self.pathway.fill("white")
        self.pathway_rect = self.pathway.get_rect(center=(480, 380))
        self.squares = []
        for i in range(len(self.bosses)):
            square = pygame.Surface((10, 10))
            square.fill("white")
            rect = square.get_rect(center = (180+600*(i/(len(bosses)-1)),380))
            self.squares.append([square,rect])

        self.cursor_arrow = the_font7.render("V", 0, "white")
        self.cursor_arrow_rect = self.cursor_arrow.get_rect(center = (180, 350))
        self.cursor_arrow_centerx_dest = self.squares[self.cursor][1].centerx
        self.cursor_arrow_displacement = 90
        self.cursor_arrow_initial_pos = 180

        self.boss_portrait_fps = 0
        self.current_boss_portrait_frame = 0

    def screen(self, event):
        if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
            if self.cursor < len(self.bosses)-1:
                self.cursor += 1
                self.set_cursor_dest()
        if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                    [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
            if self.cursor > 0:
                self.cursor -= 1
                self.set_cursor_dest()

    def display_screen(self, surface, p2):
        surface.blit(self.pathway, self.pathway_rect)
        for s in self.squares:
            surface.blit(s[0], s[1])

        self.cursor_arrow_centerx_dest = self.squares[self.cursor][1].centerx
        if self.cursor_arrow_displacement < 90:
            self.cursor_arrow_displacement += 5
        self.cursor_arrow_rect.centerx = math.sin(math.radians(self.cursor_arrow_displacement))*(self.cursor_arrow_centerx_dest-self.cursor_arrow_initial_pos)+self.cursor_arrow_initial_pos
        surface.blit(self.cursor_arrow, self.cursor_arrow_rect)
        self.boss_portrait_fps += 1
        if self.boss_portrait_fps >= 9:
            self.boss_portrait_fps = 0
            self.current_boss_portrait_frame += 1
            if self.current_boss_portrait_frame > 3:
                self.current_boss_portrait_frame = 0
        if self.bosses[self.cursor][0] != "WIP" and self.cursor_arrow_displacement == 90:
            for i in range(len(chars[self.bosses[self.cursor][0]][2])):
                ability_surf = pygame.image.load(f"assets/game_ui/card_art/{chars[self.bosses[self.cursor][0]][2][i]}.png").convert_alpha()
                centerx_offset = (i+1)-((len(chars[self.bosses[self.cursor][0]][2]))/2+0.5)
                ability_rect = ability_surf.get_rect(center = (480+centerx_offset*50,620))
                surface.blit(ability_surf, ability_rect)
            display_player_portrait(chars[self.bosses[self.cursor][0]][0], self.cursor_arrow_rect.centerx - (93/2)*1.6, 180, 1.6, surface,
                                    p2.col,
                                    self.current_boss_portrait_frame, False)
        else:
            display_player_portrait(chars["Test Char"][0], self.cursor_arrow_rect.centerx - (93 / 2) * 1.6,
                                    180, 1.6, surface,
                                    (0,0,0,0),
                                    self.current_boss_portrait_frame, False)

        stage_label = the_font7.render(self.bosses[self.cursor][0], False, "white")
        stage_label_rect = stage_label.get_rect(center=(480, 570))
        surface.blit(stage_label, stage_label_rect)
        stage_label2 = the_font4.render(self.bosses[self.cursor][1], False, "white")
        stage_label2_rect = stage_label2.get_rect(center=(480, 70))
        surface.blit(stage_label2, stage_label2_rect)

    def set_cursor_dest(self):
        self.cursor_arrow_displacement = 0
        self.cursor_arrow_initial_pos = self.cursor_arrow_rect.centerx



    def refresh(self):
        self.cursor = 0

level1 = Level([["Max Terminus", "OPPONENT 1"], ["WIP", "OPPONENT 2"], ["Red Rupture", "OPPONENT 3"]], 1)
level2 = Level([["Nolan", "OPPONENT 4"], ["WIP", "OPPONENT 5"], ["G0blin", "OPPONENT 6"]], 2)
level3 = Level([["Aio", "OPPONENT 7"], ["WIP", "OPPONENT 8"], ["WIP", "OPPONENT 9"]], 3)
levels = [level1, level2, level3]
