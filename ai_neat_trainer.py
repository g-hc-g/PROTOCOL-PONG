

class GameInfo:
    def __init__(self, hits, score):
        self.hits = hits
        self.score = score

class Pong_2:

    def __init__(self, screen, window):
        from game_play import Paddle, Ball
        self.p1 = Paddle(120, 360, (255, 51, 180), 720, 1, 1, "Max Terminus")
        self.p2 = Paddle(840, 360, (0, 255, 100), 60, 2, -1, "Nolan")
        self.ball = Ball(480, 360, 20)

        # self.p1 has its own "self.hits" attribute
        # self.p2 has its own "self.hits" attribute
        self.screen = screen
        self.window = window

        import match_maker
        match_maker.AI_training = True

    def run_game_events(self, event, game_play):
        # ability system stuff to help it run
        # p2_ability_system.check_bounds()
        # p2_ability_system.navigation(event, self.p2, modifiers.p2_abilities, p1_ability_system, self.p1,
        #                              modifiers.p1_abilities, device_input.p2_controls, "LEFT", "RIGHT")
        #passing events to gameplay module/file
        game_play.get_event(event)


    def run_game(self, current_time, AI_decision):
        # modifiers.p2_abilities.remove_used_from_deck(p2_ability_system.deck, self.p2, self.ball, 1)

        self.ball.move_event(None, self.p1, self.p2, True) # My problem here is that event is no longer defined when the first game instance ends
        self.ball.move(self.p1, self.p2)
        # modifiers.p2_abilities.track_initial_bounces(self.p2, self.ball)
        import modifiers
        self.p2.movement(modifiers.p2_abilities, AI_decision, True)
        self.ball.bounce()
        self.p1.state(current_time, modifiers.p1_abilities)
        self.p2.state(current_time, modifiers.p2_abilities)

        # ability_splash.manage_queue()
        from match_maker import matchmaker
        self.ball.score(current_time, matchmaker, True, self.p1, self.p2)

        # p2_ability_system.run_abilities(p1_ability_system, modifiers.p2_abilities, modifiers.p1_abilities,
        #                                 current_time,
        #                                 device_input.p2_controls, device_input.p1_controls, event)

        self.ball.state(current_time)

        game_info = GameInfo(self.p2.hits, self.p2.score)
        return game_info

    def full_game_reset(self):
        pass  # maybe I don"t need this, I could just call reset functions for each thing when i need it.


    def blit_game(self):
        self.screen.fill(("grey3"))
        self.window.fill(("grey3"))
        from game_play import gameUI
        gameUI.show_score(self.p1, self.p2)
        gameUI.show_hits(self.screen, self.p1, self.p2)
        # for c in p1_cards:
        #     c.show_label(p1_ability_system, screen)
        # for c in p2_cards:
        #     c.show_label(p2_ability_system, self.screen)
        self.ball.show(self.screen)
        self.p1.show(self.screen)
        self.p2.show(self.screen)
        # p1_ability_system.run_ability_visuals(modifiers.p1_abilities, p1, p2, current_time)
        # p2_ability_system.run_ability_visuals(modifiers.p2_abilities, p2, p1, current_time)



import pygame, os, neat, pickle
from PP2 import *


class Game:

    def __init__(self, screen, window):
        self.game = Pong_2(screen, window)
        self.screen = screen
        self.window = window
        self.ball = self.game.ball
        self.p1 = self.game.p1
        self.p2 = self.game.p2


    def test_ai(self, best_neural_network):
        clock = pygame.time.Clock()
        import game_play

        while True:  # RUNNING ENVIRONMENT
            clock.tick(60)  # FPS FPS FPS
            # displaying Window-------------------------------------------------

            screen_center = self.screen.get_rect().center
            scaled_screen = pygame.transform.scale(self.screen,
                                                   (self.window.get_height() * 4 / 3, self.window.get_height()))
            self.window.blit(scaled_screen, (self.window.get_rect().centerx - (scaled_screen.get_width() / 2), 0))
            pygame.display.flip()
            # -------------------------------------------------------------------

            # Events-----------------------------------------------------------
            current_time = pygame.time.get_ticks()

            for event in pygame.event.get():
                self.game.run_game_events(event, game_play)

                if event.type == pygame.QUIT:
                    quit()
            # -------------------------------------------------------------------

            # Game Run + Blit----------------------------------------------------
            output = best_neural_network.activate(
                (self.p2.y, self.ball.y, abs(self.p2.x - self.ball.x), self.ball.angle))  # pass neural network inputs here
            decision = output.index(max(output))

            pygame.display.update()

            self.game.run_game(current_time, decision)
            self.game.blit_game()
            # --------------------------------------------------------------

    def train_ai(self, genome, config):

        clock = pygame.time.Clock()
        import game_play
        neural_network = neat.nn.FeedForwardNetwork.create(genome, config)

        while True:  # RUNNING ENVIRONMENT
            clock.tick()  # FPS FPS FPS
            # displaying Window-------------------------------------------------

            screen_center = self.screen.get_rect().center
            scaled_screen = pygame.transform.scale(self.screen,
                                                   (self.window.get_height() * 4 / 3, self.window.get_height()))
            self.window.blit(scaled_screen, (self.window.get_rect().centerx - (scaled_screen.get_width() / 2), 0))
            pygame.display.flip()
            # -------------------------------------------------------------------

            # Events-----------------------------------------------------------
            current_time = pygame.time.get_ticks()

            for event in pygame.event.get():
                self.game.run_game_events(event, game_play)

                if event.type == pygame.QUIT:
                    quit()
            # -------------------------------------------------------------------

            # Game Run + Blit----------------------------------------------------
            output = neural_network.activate((self.p2.y, self.ball.y, abs(self.p2.x - self.ball.x), self.ball.angle))  # pass neural network inputs here
            decision = output.index(max(output))

            pygame.display.update()

            game_info = self.game.run_game(current_time, decision)
            self.game.blit_game()
            # -------------------------------------------------------------------

            # if clock.get_fps():
            #     print(clock.get_fps())

            if game_info.score != 10 or game_info.hits >= 40:  # Game Break as soon as AI misses
                self.calculate_fitness(genome, game_info)
                break

    def calculate_fitness(self, genome, game_info):
        genome.fitness += game_info.hits
        print(genome.fitness)

def eval_genomes(genomes, config):  # evaluate genomes(mutated neural networks) and take the best one
    window_width = 720
    window_height = 540
    window = pygame.display.set_mode((window_width, window_height))
    screen = pygame.Surface((960, 720))  # Set Pygame Window  # self attribute?
    pygame.display.set_caption("AI TRAINING IN PROGRESS")
    import game_play
    game_play.get_surface(screen)

    for i, (genome_id, genome) in enumerate(genomes):  # enumrate puts each genome into a tuple where the first element is a label of what order it is - "genomeID"
        genome.fitness = 0
        game = Game(screen, window)
        game.train_ai(genome, config)



def run_neat(config):
    p = neat.Checkpointer.restore_checkpoint("neat-checkpoint-44") #  p = neat.Population(config)
    p.add_reporter(neat.StdOutReporter(True))  # adds reporter that prints out neat results after mutating a population of genomes
    stats = neat.StatisticsReporter()
    p.add_reporter(stats)
    p.add_reporter(neat.Checkpointer(1))

    best_neural_network = p.run(eval_genomes, 100)  # evaluate genomes(mutated neural networks) and take the best one
    with open("best.pickle", "wb") as f:
        pickle.dump(best_neural_network, f)  # stores the best neural network in a .pickle file called "best"

def run_best_neural_network(config):
    window_width = 720
    window_height = 540
    window = pygame.display.set_mode((window_width, window_height))
    screen = pygame.Surface((960, 720))  # Set Pygame Window  # self attriute?
    pygame.display.set_caption("AI TRAINING IN PROGRESS")
    import game_play
    game_play.get_surface(screen)

    with open("best.pickle", "rb") as f:
        best_neural_network = pickle.load(f)
    neural_network = neat.nn.FeedForwardNetwork.create(best_neural_network, config)

    game = Game(screen, window)
    game.test_ai(neural_network)

if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config.txt") # retrieves config.txt, stores into config_path

    config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,  # retrieves information from config_path to build neural networks
                             neat.DefaultSpeciesSet, neat.DefaultStagnation,
                             config_path)

    run_neat(config)  # train ai
    #run_best_neural_network(config)   # test best ai


    from match_maker import *


    AI_training = True




