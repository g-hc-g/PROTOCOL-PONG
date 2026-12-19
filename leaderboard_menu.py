import math

import pygame, device_input, database_client

settings_interface = None


def get_settings_interface(s):
    global settings_interface
    settings_interface = s


graph = {"main": [],
         }

pygame.init()
transition_live = False
the_font2 = pygame.font.Font("fonts/ThinPixel.ttf", 48)
the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 55)
the_font4 = pygame.font.Font("fonts/numbers.ttf", 48)
the_font5 = pygame.font.Font("fonts/numbers.ttf", 55)
the_font6 = pygame.font.Font("fonts/ThinPixel.ttf", 35)
the_font7 = pygame.font.Font("fonts/numbers.ttf", 30)
the_font8 = pygame.font.Font("fonts/numbers.ttf", 25)
the_font9 = pygame.font.Font("fonts/numbers.ttf", 20)
current_mode = "main"

# Global Variables---------------------------------------------------------------------------------------

level_cursor = 0
highscore_data = []
ability_data = []
level_data = []
scores = []

def get_leaderboard_data():
    global highscore_data, ability_data, level_data, scores
    highscore_data, ability_data, level_data = database_client.get_leaderboard_data()
    highscore_data.sort(key=lambda x: x[3], reverse=True)  # sort by 3rd index (highscore value), highest to lowest
    scores = []
    for s in highscore_data:
        scores.append(score(s, ability_data))

class score:
    def __init__(self, highscore_data, ability_data):
        self.highscore = highscore_data[3]
        self.account = database_client.get_username(str(highscore_data[1]))
        self.level = highscore_data[2]
        self.date = highscore_data[4]
        self.abilities = []
        ability_order = 0
        for ability in ability_data:
            if ability[1] == highscore_data[0]:
                ability_surf = pygame.image.load(f"assets/game_ui/card_art/{ability[0]}.png").convert_alpha()
                self.abilities.append([ability_surf, ability_order])
                ability_order += 1

    def show(self, surface, order):
        score_text = the_font9.render(f"{self.highscore}", False, "white")
        score_text_rect = score_text.get_rect(midright=(880, 285+order*50))
        surface.blit(score_text, score_text_rect)
        player_text = the_font9.render(f"{self.account}", False, "white")
        player_text_rect = player_text.get_rect(midleft=(80, 285 + order * 50))
        surface.blit(player_text, player_text_rect)
        date_text = the_font9.render(f"{self.date}", False, "white")
        date_text_rect = date_text.get_rect(midleft=(300, 285 + order * 50))
        surface.blit(date_text, date_text_rect)
        for ability in self.abilities:
            ability_rect = ability[0].get_rect(midleft = (500 + ability[1] * 30, 285 + order * 50))
            surface.blit(ability[0], ability_rect)


# Screen State Manager!!!---------------------------------------------------------------------------------------
def enter(menu):
    # global player_management_current_row, randomizer_current_row, deck_current_row
    # global p1_char_selected, p2_char_selected, char_select_delay, char_selection
    pass


def escape(menu):
    global char_selection
    if current_mode == "main":
        menu.navigate_to("main")
        menu.menu_state = 1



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
        # section1_screen(event)
        pass
    if current_mode == "section2":
        # section2_screen(event)
        pass
    # if current_mode == "mod_select":        fixing the double enter bug
    #     mod_screen(event, modifiers)
    #     global mod_select_delay
    #     if mod_select_delay < 1:
    #         mod_select_delay += 1




def display(surface):  # run in PP2.py
    if current_mode == "main":
        display_main_screen(surface)
    if current_mode == "section1":
#         display_section1_screen(surface)
        pass
    if current_mode == "section2":
#         display_section2_screen(surface)
        pass

# Main_Screen-------------------------------------------------------------------------------------------------

def main_screen(event):
    global level_cursor
    if device_input.device_manager.decide_input(event, [pygame.K_RIGHT, pygame.K_d],
                                                [pygame.CONTROLLER_BUTTON_DPAD_RIGHT], [0, 0.4], None):
        if level_cursor < len(level_data)-1:
            level_cursor += 1
    if device_input.device_manager.decide_input(event, [pygame.K_LEFT, pygame.K_a],
                                                [pygame.CONTROLLER_BUTTON_DPAD_LEFT], [0, -0.4], None):
        if level_cursor > 0:
            level_cursor -= 1


def display_main_screen(surface):
    divider = pygame.Surface((960,2))
    divider.fill("white")
    divider_rect = divider.get_rect(topleft=(0, 140))
    surface.blit(divider, divider_rect)
    divider2 = pygame.Surface((960, 1))
    divider2.fill("grey30")
    divider2_rect = divider2.get_rect(topleft=(0, 210))
    surface.blit(divider2, divider2_rect)

    leaderboard_label = the_font4.render("LEADERBOARD", False, "white")
    leaderboard_label_rect = leaderboard_label.get_rect(center=(480, 70))
    surface.blit(leaderboard_label, leaderboard_label_rect)

    level_label = the_font8.render(f"<  OPPONENT {level_data[level_cursor][0]}: {level_data[level_cursor][1]}  >", False, "white")
    level_label_rect = level_label.get_rect(midtop=(480, 160))
    surface.blit(level_label, level_label_rect)

    score_text = the_font9.render("SCORE", False, "grey30")
    score_text_rect = score_text.get_rect(midright=(880, 235))
    surface.blit(score_text, score_text_rect)
    player_text = the_font9.render("PLAYER", False, "grey30")
    player_text_rect = player_text.get_rect(midleft=(80, 235))
    surface.blit(player_text, player_text_rect)
    date_text = the_font9.render("DATE", False, "grey30")
    date_text_rect = date_text.get_rect(midleft=(300, 235))
    surface.blit(date_text, date_text_rect)
    loadout_text = the_font9.render("DISK", False, "grey30")
    loadout_text_rect = loadout_text.get_rect(midleft=(500, 235))
    surface.blit(loadout_text, loadout_text_rect)

    order = 0
    for s in scores:
        if s.level == level_data[level_cursor][0]:  # if the score is for the current level
            s.show(surface, order)
            order += 1
    if order == 0:
        no_score_label = the_font8.render("NO SCORES YET",
                                       False, "white")
        no_score_label_rect = no_score_label.get_rect(center=(480, 465))
        surface.blit(no_score_label, no_score_label_rect)
