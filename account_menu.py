import math

import pygame, device_input

import database_client

settings_interface = None


def get_settings_interface(s):
    global settings_interface
    settings_interface = s


graph = {"main": ["username", "password" "account"],
         "username": ["main", "password"],
         "password": ["username", "account", "main"],
         "account": ["password", "main"],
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

# Global Variables---------------------------------------------------------------------------------------

logged_in = False
current_account_id = None
main_screen_cursor = 0
username_screen_cursor = 0
password_screen_cursor = 0
username_incorrect_msg = False
password_incorrect_msg = False
account_already_exists_msg = False

username_input = ""
password_input = ""
keyboard_grid = [[],
                 [],
                 [],
                 [],
                 [],
                 ]
keyboard_grid_2 = [[],
                   [],
                   [],
                   [],
                   [],
                   ]

# Screen State Manager!!!---------------------------------------------------------------------------------------
def enter(menu):
    global main_screen_cursor, username_screen_cursor, password_screen_cursor, username_input, password_input, username_incorrect_msg, password_incorrect_msg, logged_in, current_account_id, account_already_exists_msg
    if current_mode == "main":
        if main_screen_cursor == -1:  # top-left exit button
            menu.navigate_to("main")
            menu.menu_state = 1
        if main_screen_cursor == 0 or main_screen_cursor == 1:
            navigate_to("username")
            if main_screen_cursor == 1:
                username_input = ""
            username_screen_cursor = 0
    elif current_mode == "username":
        if username_screen_cursor == -1:  # top-left exit button
            navigate_to("main")
            username_incorrect_msg = False
            account_already_exists_msg = False
            username_input = ""
        if username_screen_cursor == 1:
            if (main_screen_cursor == 0 and database_client.check_server_for_username(username_input) or main_screen_cursor == 1) and len(username_input) >= 3:
                if main_screen_cursor == 1 and database_client.check_server_for_username(username_input):
                    account_already_exists_msg = True
                else:
                    navigate_to("password")
                    password_input = ""
                    password_screen_cursor = 0
                    username_incorrect_msg = False
                    account_already_exists_msg = False
            else:
                username_incorrect_msg = True
    elif current_mode == "password":
        if password_screen_cursor == -1:  # top-left exit button
            menu.navigate_to("username")
            password_incorrect_msg = False
        if password_screen_cursor == 1:
            if main_screen_cursor == 0 and database_client.check_server_for_userdata("0", username_input, password_input) or main_screen_cursor == 1 and len(password_input) >= 5:
                password_incorrect_msg = False
                if main_screen_cursor == 0:
                    logged_in = True
                    current_account_id = database_client.get_user_id(username_input, password_input)
                    navigate_to("account")
                elif main_screen_cursor == 1:
                    database_client.check_server_for_userdata("1", username_input, password_input)
                    navigate_to("main")
            else:
                password_incorrect_msg = True
    # if main_screen_cursor == 1:
    #     navigate_to("sign up")
        # randomizer_current_row = -2     stick cursor out of bounds to avoid double-entering bug, this happens if the first button's function isn't in this main enter() function.



def escape(menu):
    global char_selection, username_screen_cursor, username_input, password_input, username_incorrect_msg, password_incorrect_msg, current_account_id, account_already_exists_msg
    if current_mode == "main":
        menu.navigate_to("main")
        menu.menu_state = 1
    if current_mode == "username":
        navigate_to("main")
        username_input = ""
        username_incorrect_msg = False
        account_already_exists_msg = False
    if current_mode == "password":
        navigate_to("username")
        password_input = ""
        username_screen_cursor = 0
        password_incorrect_msg = False
    if current_mode == "account":
        menu.navigate_to("main")
        menu.menu_state = 1




def navigate_to(section):    # searches if section is an adjacent node to the current mode, and sets it to the new current mode if so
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
    if current_mode == "username":
        username_screen(event)
    if current_mode == "password":
        password_screen(event)
    if current_mode == "account":
        account_screen(event)

    # if current_mode == "mod_select":        fixing the double enter bug
    #     mod_screen(event, modifiers)
    #     global mod_select_delay
    #     if mod_select_delay < 1:
    #         mod_select_delay += 1




def display(surface):  # run in PP2.py
    if current_mode == "main":
        display_main_screen(surface)
    if current_mode == "username":
        display_username_screen(surface)
        pass
    if current_mode == "password":
        display_password_screen(surface)
        pass
    if current_mode == "account":
        display_account_screen(surface)
    transition(surface)

# Main_Screen-------------------------------------------------------------------------------------------------

def main_screen(event):
    global main_screen_cursor
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN, pygame.K_s],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        if main_screen_cursor < 1:
            main_screen_cursor += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP, pygame.K_w], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        if main_screen_cursor > -1:
            main_screen_cursor -= 1


def display_main_screen(surface):
    if main_screen_cursor == 0:
        login_col = "white"
        signup_col = "grey30"
    elif main_screen_cursor == 1:
        login_col = "grey30"
        signup_col = "white"
    else:
        login_col = "grey30"
        signup_col = "grey30"
    login_surf = the_font7.render("LOG IN", True, login_col)
    login_rect = login_surf.get_rect(center=(480, 300))
    surface.blit(login_surf, login_rect)
    signup_surf = the_font7.render("SIGN UP", True, signup_col)
    signup_rect = signup_surf.get_rect(center=(480, 420))
    surface.blit(signup_surf, signup_rect)

    if main_screen_cursor == -1:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)

# Username_Screen-------------------------------------------------------------------------------------------------

def username_screen(event):
    global username_screen_cursor
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        if username_screen_cursor < 1:
            username_screen_cursor += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        if username_screen_cursor > -1:
            username_screen_cursor -= 1

    global username_input
    if event.type == pygame.KEYDOWN and username_screen_cursor == 0:
        if event.key == pygame.K_BACKSPACE:
            username_input = username_input[:-1]
        elif event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
            pass
        elif len(username_input) < 12:
            username_input += event.unicode


def display_username_screen(surface):
    if main_screen_cursor == 0:
        prompt_str = "ENTER USERNAME"
    else:
        prompt_str = "CREATE USERNAME"
    prompt = the_font7.render(prompt_str, True, "white")
    prompt_rect = prompt.get_rect(center=(480, 150))
    surface.blit(prompt, prompt_rect)

    if username_screen_cursor == -1:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)

    global username_input
    username_surface = the_font2.render(username_input, True, "white")
    username_rect = username_surface.get_rect(center=(480, 300))
    surface.blit(username_surface, username_rect)

    cursor = the_font2.render("|", True, "white")
    cursor_rect = cursor.get_rect(topleft = (username_rect.left + 12 * len(username_input), username_rect.top))
    surface.blit(cursor, cursor_rect)

    if len(username_input) < 3:
        criteria_1_col = (255,62,62)
    else:
        criteria_1_col = "grey30"
    criteria_1 = the_font6.render("3-12 characters", True, criteria_1_col)
    criteria_1_rect = criteria_1.get_rect(center = (480,450))
    if main_screen_cursor == 1:
        surface.blit(criteria_1, criteria_1_rect)

    if username_screen_cursor == 1:
        confirm_button_col = "white"
    else:
        confirm_button_col = "grey30"
    confirm_button_surface = the_font2.render("CONFIRM", False, confirm_button_col)
    confirm_button_rect = confirm_button_surface.get_rect(center=(480, 640))
    surface.blit(confirm_button_surface, confirm_button_rect)

    if main_screen_cursor == 0 and username_incorrect_msg:
        incorrect_msg_surf = the_font6.render("player not found.", True, (255,62,62))
        incorrect_msg_rect = incorrect_msg_surf.get_rect(center=(480, 450))
        surface.blit(incorrect_msg_surf, incorrect_msg_rect)

    elif main_screen_cursor == 1 and account_already_exists_msg:
        incorrect_msg_surf = the_font6.render("username already exists.", True, (255,62,62))
        incorrect_msg_rect = incorrect_msg_surf.get_rect(center=(480, 480))
        surface.blit(incorrect_msg_surf, incorrect_msg_rect)
# Password_Screen-------------------------------------------------------------------------------------------------

def password_screen(event):
    global password_screen_cursor
    if device_input.device_manager.decide_input(event, [pygame.K_DOWN],
                                                [pygame.CONTROLLER_BUTTON_DPAD_DOWN], [1, 0.4], None):
        if password_screen_cursor < 1:
            password_screen_cursor += 1
    if device_input.device_manager.decide_input(event, [pygame.K_UP], [pygame.CONTROLLER_BUTTON_DPAD_UP],
                                                [1, -0.4], None):
        if password_screen_cursor > -1:
            password_screen_cursor -= 1

    global password_input
    if event.type == pygame.KEYDOWN and password_screen_cursor == 0:
        if event.key == pygame.K_BACKSPACE:
            password_input = password_input[:-1]
        elif event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
            pass
        elif len(password_input) < 12:
            password_input += event.unicode

def display_password_screen(surface):
    if main_screen_cursor == 0:
        prompt_str = "ENTER PASSWORD"
    else:
        prompt_str = "CREATE PASSWORD"
    prompt = the_font7.render(prompt_str, True, "white")
    prompt_rect = prompt.get_rect(center=(480, 150))
    surface.blit(prompt, prompt_rect)

    if password_screen_cursor == -1:
        exit_button_col = "white"
    else:
        exit_button_col = "grey30"
    exit_button_surface = the_font2.render("X", False, exit_button_col)
    exit_button_rect = exit_button_surface.get_rect(center=(40, 40))
    surface.blit(exit_button_surface, exit_button_rect)

    global password_input
    password_surface = the_font2.render(password_input, True, "white")
    password_rect = password_surface.get_rect(center=(480, 300))
    surface.blit(password_surface, password_rect)

    cursor = the_font2.render("|", True, "white")
    cursor_rect = cursor.get_rect(topleft=(password_rect.left + 12 * len(password_input), password_rect.top))
    surface.blit(cursor, cursor_rect)

    if len(password_input) < 5:
        criteria_1_col = (255, 62, 62)
    else:
        criteria_1_col = "grey30"
    criteria_1 = the_font6.render("5 or more characters", True, criteria_1_col)
    criteria_1_rect = criteria_1.get_rect(center=(480, 450))
    if main_screen_cursor == 1:
        surface.blit(criteria_1, criteria_1_rect)

    if password_screen_cursor == 1:
        confirm_button_col = "white"
    else:
        confirm_button_col = "grey30"
    confirm_button_surface = the_font2.render("CONFIRM", False, confirm_button_col)
    confirm_button_rect = confirm_button_surface.get_rect(center=(480, 640))
    surface.blit(confirm_button_surface, confirm_button_rect)

    if main_screen_cursor == 0 and password_incorrect_msg:
        incorrect_msg_surf = the_font6.render("incorrect password.", True, (255,62,62))
        incorrect_msg_rect = incorrect_msg_surf.get_rect(center=(480, 450))
        surface.blit(incorrect_msg_surf, incorrect_msg_rect)


# Account_Screen-------------------------------------------------------------------------------------------------


def account_screen(event):
    pass


def display_account_screen(surface):
    greeting_text = the_font7.render(f"Welcome {username_input}.", False, "white")
    greeting_rect = greeting_text.get_rect(center = (480, 300))
    surface.blit(greeting_text, greeting_rect)