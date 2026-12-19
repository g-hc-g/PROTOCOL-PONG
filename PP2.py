


class Engine:  # class Engine ORGANISES METHODS AND FUNCTIONS FROM OTHER CLASSES, AND ALL EVENTS
    def __init__(self):
        self.gamestate = True
        self.state = -1
        sound_manager.splash.play()
        global window_width, window_height

    def setstate(self):  # program states
        if self.state == 1:
            self.play()
        elif self.state == 0:
            self.menu()
        elif self.state == -1:
            self.splash()

    def splash(self):  # runs animated splash screen, then switches to the game's menu state
        if splash.done == False:
            splash.splash(screen)
            if splash.avatar_toggle:
                splash_avatar.splash(screen, current_time)
        else:
            self.state = 0

    def menu(self):  # runs the main menu's visual UI and animation
        menu_city_back.drift(5, 0.5)
        menu_city.drift(10, 0.5)
        menu_balcony.drift(20, 0.5)
        if menu.menu_state != 2:
            menu_city_back.show(screen, current_time, 5, menu)
            menu_city.show(screen, current_time, 50, menu)
            menu_balcony.show(screen, current_time, 180, menu)
        menu.manage_modes(screen)
        if menu.menu_state != 0:
            if start_button.active == True:
                start_button.fade(screen, current_time)

            else:
                if menu.current_mode == "main":
                    menu_mode_wheel.show(screen, menu)
                menu_city_back.camera_left(start_button)
                menu_city.camera_left(start_button)
                menu_balcony.camera_left(start_button)
                if menu.current_mode == "arcade":
                    arcade_menu.display(screen, p1, p2, modifiers)
                if menu.current_mode == "account":
                    account_menu.display(screen)
                if menu.current_mode == "story":
                    story_menu.display(screen, p2)
                if menu.current_mode == "leaderboard":
                    leaderboard_menu.display(screen)


                self.settings(menu.current_mode)

        elif menu.menu_state == 0:
            start_button.show(screen)
            menu_city_back.camera_right()
            menu_city.camera_right()
            menu_balcony.camera_right()

    def play(self):

        match_maker.matchmaker.manage_gameplay(screen, current_time, event, self, menu)


    def settings(self, current_mode):  # runs the settings menu's full UI and animation
        if current_mode == "settings":
            settings_navigation.show_buttons(screen)
        if current_mode == "sound":
            sound_list.check_bounds()
            sound_list.show(screen, current_time, current_mode)
        if current_mode == "input":
            input_list.check_bounds()
            input_list.show(screen, current_time, current_mode)
        if current_mode == "entry_button":
            input_list.show(screen, current_time, current_mode)
        if current_mode == "display":
            display_list.check_bounds()
            display_list.show(screen, current_time, current_mode)
        if current_mode == "gameplay":
            gameplay_list.check_bounds()
            gameplay_list.show(screen, current_time, current_mode)
        sound_list.check_location()
        input_list.check_location()
        display_list.check_location()
        gameplay_list.check_location()

    def menu_events(self):  # runs the main menu's navigation function and handles its different states according to user input
        menu.state(event, engine, ball, p1, p2, p1_ability_system, p2_ability_system, device_input.p1_controls, device_input.p2_controls,
                   menu_balcony, menu_city, menu_city_back, settings_interface, sound_list, input_list, display_list,
                   gameplay_list, settings_navigation, start_button, menu_mode_wheel, match_maker.matchmaker, screen)
        if menu.menu_state != 0:
            self.settings_events(menu, menu.current_mode)
            if menu.current_mode == "arcade":
                arcade_menu.run(event, engine, ball, p1_ability_system, p2_ability_system, p1, p2, match_maker.matchmaker, modifiers)
            if menu.current_mode == "account":
                account_menu.run(event)
            if menu.current_mode == "story":
                story_menu.run(event)
            if menu.current_mode == "leaderboard":
                leaderboard_menu.run(event)


    def play_events(self):
        match_maker.matchmaker.manage_gameplay_events(event, self, current_time, menu)

    def settings_events(self, section, current_mode):   # runs the settings menu's navigation function and handles its different states according to user input
        if current_mode == "settings":
            settings_navigation.navigation(event)
        if current_mode == "sound":
            sound_list.navigation(event)
        if current_mode == "input":
            input_list.navigation(event)
        if current_mode == "display":
            display_list.navigation(event)
        if current_mode == "gameplay":
            gameplay_list.navigation(event)
        sound_list.button_functionality(event, section, current_mode)
        input_list.button_functionality(event, section, current_mode)
        display_list.button_functionality(event, section, current_mode)
        gameplay_list.button_functionality(event, section, current_mode)


    def set_up_match_intro(self):  # resets intro timer to 0 and visual screen opacity to 100% (for fading transition)
        match_maker.matchmaker.intro_ticks = pygame.time.get_ticks()
        match_maker.matchmaker.reset_shade_opacity()

    def set_up_randomizer_match(self, randomizer_values, p1_char, p2_char):  # refreshes/resets game variables and objects for next game to be played
        match_maker.matchmaker.game_active = False
        match_maker.matchmaker.pause_active = False
        match_maker.matchmaker.round_active = False
        match_maker.matchmaker.finished_active = False
        p1.max_score = int(int(randomizer_values[0].replace("%", "")) / 10)
        p1.reset_score()
        p2.max_score = int(int(randomizer_values[0].replace("%", "")) / 10)
        p2.reset_score()
        p1.set_char(p1_char)
        p2.set_char(p2_char)
        p1_bar_queue.set_char(p1_char)
        p2_bar_queue.set_char(p2_char)
        for l in p1_bar_letters:
            l.refresh()
        for l in p2_bar_letters:
            l.refresh()
        ball.scoring_damage = float(int(randomizer_values[1].replace("%", "")) / 10)

    def set_up_deck_match(self, deck_values, p1_char, p2_char):  # refreshes/resets game variables and objects for next game to be played
        match_maker.matchmaker.game_active = False
        match_maker.matchmaker.pause_active = False
        match_maker.matchmaker.round_active = False
        match_maker.matchmaker.finished_active = False
        p1.max_score = int(int(deck_values[0].replace("%", "")) / 10)
        p1.reset_score()
        p2.max_score = int(int(deck_values[0].replace("%", "")) / 10)
        p2.reset_score()
        p1.set_char(p1_char)
        p2.set_char(p2_char)
        p1_bar_queue.set_char(p1_char)
        p2_bar_queue.set_char(p2_char)
        for l in p1_bar_letters:
            l.refresh()
        for l in p2_bar_letters:
            l.refresh()
        ball.scoring_damage = float(int(deck_values[1].replace("%", "")) / 10)



import sys, pygame, random, math, time, arcade_menu, account_menu, story_menu, leaderboard_menu, sound_manager

if __name__ == "__main__":

    pygame.init()
    window_width = 960
    window_height = 720
    window = pygame.display.set_mode((window_width, window_height))
    screen = pygame.Surface((960, 720))  # Set Pygame Window
    pygame.display.set_caption("PP2")
    clock = pygame.time.Clock()

    import game_play, particle_entities, main_menu, game_interface, settings_interface, match_maker
    from game_play import *

    game_play.get_surface(screen)

    engine = Engine()
    game_play.get_engine(engine)
    menu = main_menu.Menu(engine.gamestate, start_button)

    settings_interface.settings.get_all(game_play, device_input,
                                        window)  # passing all game properties for settings to manipulate
    # settings_interface.settings.save()
    sound_list.save_settings(settings_interface.saved_sound_settings, settings_interface.current_sound_settings, "[sound]")
    input_list.save_settings(settings_interface.saved_input_settings, settings_interface.current_input_settings, "[input]")
    display_list.save_settings(settings_interface.saved_display_settings, settings_interface.current_display_settings, "[display]")
    gameplay_list.save_settings(settings_interface.saved_gameplay_settings, settings_interface.current_gameplay_settings, "[gameplay]")
    settings_interface.settings.save("sound")
    settings_interface.settings.save("input")
    settings_interface.settings.save("display")
    settings_interface.settings.save("gameplay")

    while True:  # RUNNING ENVIRONMENT
        # window ratio scaling
        clock.tick(60)
        scaled_screen = pygame.transform.scale(screen, (window.get_height() * 4 / 3, window.get_height()))
        window.blit(scaled_screen, (window.get_rect().centerx - (scaled_screen.get_width() / 2), 0))
        pygame.display.flip()

        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if engine.state == 1:
                engine.play_events()
            if engine.state == 0:
                engine.menu_events()

            game_play.get_event(event)

            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        pygame.display.update()

        screen.fill(("grey3"))
        window.fill(("grey3"))

        engine.setstate()

        sound_manager.manage_music(engine, menu, match_maker.matchmaker, game_play)
        # if clock.get_fps():
        #      print(clock.get_fps())

