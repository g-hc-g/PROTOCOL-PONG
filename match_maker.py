import pygame

import account_menu
import arcade_menu
import game_play
import sound_manager
from game_play import *

AI_training = False  # this boolean tweaks gameplay visuals and rules to create an easier and less intensive running
                    # environment for training the AI - This will ALWAYS be FALSE when running the
                    #  actual/intended program

class MatchMaker:

    def __init__(self):
        self.game_active = True
        self.pause_active = False
        self.round_active = True
        self.finished_active = False
        self.inactive_round_timer = pygame.time.get_ticks()
        self.intro_ticks = pygame.time.get_ticks()
        self.shade_opacity = 400

    def manage_gameplay(self, screen, current_time, event, engine, menu):  # runs gameplay visuals depending on the current state during the game

        if self.game_active:

            self.run_game(screen, current_time, menu)
            self.show_ball(screen)
            self.show_paddles(screen)
            p1_ability_system.run_ability_visuals(modifiers.p1_abilities, p1, p2, current_time)
            p2_ability_system.run_ability_visuals(modifiers.p2_abilities, p2, p1, current_time)

            if not self.pause_active:
                if self.round_active:
                    self.run_round(screen, current_time, event)
                ball.state(current_time)
                self.run_score_screen(screen, current_time)

                if not self.round_active:  # do conclude_round(), inside will be a timer that waits until it should make "round_active" True again
                    self.conclude_round(screen, current_time, menu)

            if self.pause_active and not AI_training:
                self.run_pausescreen(screen, engine)

            if p1.score == 0 or p2.score == 0:
                self.game_active = False
                self.finished_active = True
                sound_manager.BGM_Channel.fadeout(4000)

        if not self.game_active:
            self.show_paddles(screen)
            p1_avatar.display(screen, current_time, p1)
            p2_avatar.display(screen, current_time, p2)
            ball_trail.trail(screen)
            gameUI.net()
            ball.state(current_time)
            p1.state(current_time, modifiers.p1_abilities)
            p2.state(current_time, modifiers.p2_abilities)
            score_screen.background_sin_height = 180

            if not self.finished_active:
                self.run_intro(screen)

        if not self.game_active and self.finished_active:
            self.conclude_round_before_results(screen, current_time)
            self.run_score_screen(screen, current_time)
            pass

    def manage_gameplay_events(self, event, engine, current_time, menu): # handles the gameplay's events and executes functions depending on current state during gameplay
        if self.game_active:
            pauseUI.escape(event, self)  # pausing functionality via pressing Esc/controller menu button
        if self.round_active and self.game_active and not self.pause_active:  # PROGRAM DURING PLAYING PHASE
            if current_time - ball.ball_timer > 2400 or AI_training:
                if event.type == particle_entities.TRAIL_EVENT:
                    if modifiers.ball_trail:
                        ball_trail.circle(ball.rect.centerx, ball.rect.centery, ball.size / 2, None, None, None, None)
                        if p1_ability_system.decoy_state and modifiers.p1_abilities.do_decoy_trail:
                            modifiers.p1_abilities.decoy_trail.circle(modifiers.p1_abilities.decoy_rect.centerx,
                                                                      modifiers.p1_abilities.decoy_rect.centery, ball.size / 2,
                                                                      None, None, None, None)
                        if p2_ability_system.decoy_state and modifiers.p2_abilities.do_decoy_trail:
                            modifiers.p2_abilities.decoy_trail.circle(modifiers.p2_abilities.decoy_rect.centerx,
                                                                      modifiers.p2_abilities.decoy_rect.centery, ball.size / 2,
                                                                      None, None, None, None)
                p1_ability_system.navigation(event, p1, modifiers.p1_abilities, p2_ability_system, p2,
                                             modifiers.p2_abilities, device_input.p1_controls, "RIGHT", "LEFT")
                p2_ability_system.check_bounds()
                p2_ability_system.navigation(event, p2, modifiers.p2_abilities, p1_ability_system, p1,
                                             modifiers.p1_abilities, device_input.p2_controls, "LEFT", "RIGHT")
                p1_ability_system.check_bounds()
        if not self.game_active and not self.finished_active:
            if device_input.device_manager.decide_input(event, [pygame.K_RETURN], [pygame.CONTROLLER_BUTTON_A], None, None) and self.shade_opacity <= 0:
                self.game_active = True
                self.round_active = True
                ball.reset()
                p1.reset(p1_ability_system)
                p2.reset(p2_ability_system)
        if not self.game_active and self.finished_active and not AI_training:
            self.conclude_round_before_results_events(event, current_time, menu, engine, pauseUI)

        if self.pause_active and not AI_training:  # PROGRAM DURING PAUSE STATE
            pauseUI.navigation(event, menu)
            if pauseUI.current_menu == "main":
                pass
            engine.settings_events(pauseUI, pauseUI.current_menu)

    def run_intro(self, screen):  # runs intro's visual animation

        shade = pygame.Surface((960, 720))
        if self.shade_opacity > 0:
            self.shade_opacity -= 4
        shade.set_alpha(self.shade_opacity)
        screen.blit(shade, (0,0))

        the_font4 = pygame.font.Font("fonts/numbers.ttf", 60)
        title = the_font4.render("PONG 2", False, "white")
        title_rect = title.get_rect(center = (480, 360))
        screen.blit(title, title_rect)

        if self.shade_opacity <= 0:
            the_font3 = pygame.font.Font("fonts/ThinPixel.ttf", 40)
            prompt = the_font3.render("PRESS ENTER TO START", False, "white")
            prompt_rect = prompt.get_rect(center = (480, 450))
            screen.blit(prompt, prompt_rect)

    def reset_shade_opacity(self):
        self.shade_opacity = 400

    def versus_screen(self):  # before game start
        pass

    def run_score_screen(self, screen, current_time):  # displays the score screen and player stats depeonding on the game played
        if (not self.round_active and current_time - self.inactive_round_timer >= 500 or self.round_active and current_time - ball.ball_timer <= 2400) and not AI_training:
            score_screen.run_blit(screen, current_time, self.round_active)

    def show_paddles(self, screen):
        p1.show(screen)
        p2.show(screen)

    def show_ball(self, screen):
        if self.round_active:
            ball.show(screen)

    def run_pausescreen(self, screen, engine):
        pauseUI.pausescreen(screen)
        pauseUI.buttons()
        ball.ball_timer = pygame.time.get_ticks()
        engine.settings(pauseUI.current_menu)
    def run_game(self, screen, current_time, menu):
        pauseUI.update_menu(self, menu)
        modifiers.p1_abilities.remove_used_from_deck(p1_ability_system.deck, p1, ball, -1)
        modifiers.p2_abilities.remove_used_from_deck(p2_ability_system.deck, p2, ball, 1)
        gameUI.show_score(p1, p2)
        if arcade_menu.mode_screen_current == 0:
            p1_cards = game_play.p1_CACHE_cards
            p2_cards = game_play.p2_CACHE_cards
        else:
            p1_cards = game_play.p1_STORAGE_cards
            p2_cards = game_play.p2_STORAGE_cards
        if not AI_training:
            gameUI.net()

            gameUI.countdown(current_time)
            # p2_ability_system.p2_navigation()
            # p1_ability_system.p1_navigation()
            for card in p1_cards:
                card.show(screen, p1_ability_system, p1, p2, modifiers.p1_abilities)
                card.highlight(p1_ability_system.order, screen)
                card.show_label(p1_ability_system, screen)
            for card in p2_cards:
                card.show(screen, p2_ability_system, p2, p1, modifiers.p2_abilities)
                card.highlight(p2_ability_system.order, screen)
                card.show_label(p2_ability_system, screen)
        for card in p1_cards:
            card.show_label(p1_ability_system, screen)
        for card in p2_cards:
            card.show_label(p2_ability_system, screen)

        if not AI_training:
            p1_ram_display.update(p1_ability_system.ram_capacity, p1_ability_system.ram_allocated, p1_ability_system.ram_corrupted, screen)
            p2_ram_display.update(p2_ability_system.ram_capacity, p2_ability_system.ram_allocated, p2_ability_system.ram_corrupted, screen)
            p1_bar.track_health(p1.score, screen, current_time)
            p2_bar.track_health(p2.score, screen, current_time)
            p1_bar.shift()
            p2_bar.shift()
            p1_strip.track_pos(p1.score, p1.col)
            p1_strip.deduct(screen)
            p2_strip.track_pos(p2.score, p2.col)
            p2_strip.deduct(screen)
            for l in p1_bar_letters:
                l.show(screen, p1_bar)
            for l in p2_bar_letters:
                l.show(screen, p2_bar)
            p1_avatar.display(screen, current_time, p1)
            p2_avatar.display(screen, current_time, p2)
            if not self.pause_active:
                if current_time - ball.ball_timer > 2400 or AI_training:
                    ball_trail.trail(screen)  # sort because ugly
                    modifiers.p1_abilities.decoy_trail.trail(screen)  # sort because ugly
                    modifiers.p2_abilities.decoy_trail.trail(screen)
                    # sort because ugly
            ball_trail.show_trail(screen)


    def run_round(self, screen, current_time, event):  # round

        if current_time - ball.ball_timer > 2400 or AI_training:
            if not AI_training:
                modifiers.p1_abilities.run_particles(current_time, screen, p1)
                modifiers.p2_abilities.run_particles(current_time, screen, p2)
            ball.run_particles()
            # ball_trail.trail(screen)
            # modifiers.p1_abilities.decoy_trail.trail(screen)
            # modifiers.p2_abilities.decoy_trail.trail(screen)

            ball.move(p1, p2)
            ball.move_event(event, p1, p2, False)
            modifiers.p1_abilities.track_initial_bounces(p1, ball)
            modifiers.p2_abilities.track_initial_bounces(p2, ball)
            p1.run_ai(neural_network)
            p2.run_ai(neural_network)
            p1.movement(modifiers.p1_abilities, p1.AI_decision, False)
            p2.movement(modifiers.p2_abilities, p2.AI_decision, False)
            ball.bounce()
        p1.state(current_time, modifiers.p1_abilities)
        p2.state(current_time, modifiers.p2_abilities)
        # p1.show(screen)
        # p2.show(screen)
        if not AI_training:
            p1.run_particles(current_time)
            p2.run_particles(current_time)
        # p1_ability_system.run_abilities(p2_ability_system, modifiers.p1_abilities, modifiers.p2_abilities, current_time,
        #                                 p1_controls, event)
        # p2_ability_system.run_abilities(p1_ability_system, modifiers.p2_abilities, modifiers.p1_abilities, current_time,
        #                                 p2_controls, event)
        # ball.score(current_time, self)
        pauseUI.clear()


        ability_splash.manage_queue()
        if current_time - ball.ball_timer > 2400 or AI_training:
            ball.score(current_time, self, AI_training, p1, p2)
            p1_ability_system.run_abilities(p2_ability_system, modifiers.p1_abilities, modifiers.p2_abilities,
                                            current_time,
                                            device_input.p1_controls, device_input.p2_controls, event)
            p2_ability_system.run_abilities(p1_ability_system, modifiers.p2_abilities, modifiers.p1_abilities,
                                            current_time,
                                            device_input.p2_controls, device_input.p1_controls, event)
        ability_splash.splash(screen)
        if current_time - ball.ball_timer <= 2400:
            score_screen.hide(screen, current_time)


    def score(self, winner):  # pauses the gameplay after a round ends
        if not AI_training:
            score_screen.show_init(winner)
            self.round_active = False
            self.inactive_round_timer = pygame.time.get_ticks()
            if p2.score == 0 and account_menu.logged_in and arcade_menu.story_toggle:
                generate_score()


    def conclude_round(self, screen, current_time, menu):  # plays animation showing the winner of a round in a game, and current score
                                                    # resets game variables and objects for next round
        if current_time - self.inactive_round_timer >= 3000 or AI_training:
            ball.reset()
            p1_ability_system.manage_abilities_for_next_round(arcade_menu.p1_deck)
            if arcade_menu.story_toggle:
                p2_ability_system.manage_abilities_for_next_round(arcade_menu.boss_deck)
            else:
                p2_ability_system.manage_abilities_for_next_round(arcade_menu.p2_deck)
            p1_ability_system.reset_for_next_round()
            p2_ability_system.reset_for_next_round()
            self.round_active = True
        if current_time - self.inactive_round_timer >= 500 and not AI_training:
            score_screen.show(screen, current_time)

    def conclude_round_before_results(self, screen, current_time): # plays alternate animation showing the winner of the last round, before transitioning to the results screen
        if current_time - self.inactive_round_timer >= 3000:
            end_screen.show(p1, p2, screen)
            self.round_active = True  # to disable score_screen displaying
        elif current_time - self.inactive_round_timer >= 500:
            score_screen.show(screen, current_time)

        if current_time - self.inactive_round_timer >= 4000:
            end_screen.results()

        if current_time - self.inactive_round_timer >= 4500:
            end_screen.show_stats(screen, p1, p2)

    def conclude_round_before_results_events(self, event, current_time, menu, engine, pauseUI):  # runs the quitting function from results screen back to main menu
        if current_time - self.inactive_round_timer >= 5000:
            end_screen.navigation(event, menu, engine, pauseUI)
            if end_screen.end_signal:
                if end_screen.end_counter == 2:
                    engine.state = 0
                    menu.current_mode = "main"
                    menu.menu_state = 1
                    pauseUI.navigate_to("main")
                    end_screen.reset()
                end_screen.end_counter += 1


    def results_screen(self):  # when game finishes
        pass

matchmaker = MatchMaker()