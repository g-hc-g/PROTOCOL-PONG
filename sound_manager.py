import pygame

pygame.mixer.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
SFX_Channel = pygame.mixer.Channel(0)
BGM_Channel = pygame.mixer.Channel(1)
P1_SFX_Channel = pygame.mixer.Channel(2)
P2_SFX_Channel = pygame.mixer.Channel(3)

SubZeroed = pygame.mixer.Sound("sounds/ost/Sub-zeroed.mp3")
BOOTLOADER = pygame.mixer.Sound("sounds/ost/BOOTLOADER.mp3")
WalkingVirus = pygame.mixer.Sound("sounds/ost/Walking_Virus.mp3")
Terrorizer = pygame.mixer.Sound("sounds/ost/Terrorizer.mp3")
TheExperiment = pygame.mixer.Sound("sounds/ost/BOOTLOADER2.mp3")  # placeholder mp3
DancingOni = pygame.mixer.Sound("sounds/ost/Dancing_Oni.mp3")
GuardianAngel = pygame.mixer.Sound("sounds/ost/GuardianAngel.mp3")

splash = pygame.mixer.Sound("sounds/sfx/splash_intro.wav")
select = pygame.mixer.Sound("sounds/sfx/select1.wav")
check = pygame.mixer.Sound("sounds/sfx/select2.wav")
tick = pygame.mixer.Sound("sounds/sfx/tick.wav")
back = pygame.mixer.Sound("sounds/sfx/back.wav")

fist_sfx = pygame.mixer.Sound("sounds/sfx/fist.wav")
cannon_charge_sfx = pygame.mixer.Sound("sounds/sfx/laser_charge.wav")
cannon_shoot_sfx = pygame.mixer.Sound("sounds/sfx/laser.wav")
trident_summon_sfx = pygame.mixer.Sound("sounds/sfx/trident_start.wav")
trident_shoot_sfx = pygame.mixer.Sound("sounds/sfx/trident_shoot.wav")
katana_sfx = pygame.mixer.Sound("sounds/sfx/Katana.wav")
petals_sfx = pygame.mixer.Sound("sounds/sfx/viper2.wav")
atom_sfx = pygame.mixer.Sound("sounds/sfx/atom2.wav")
viper_sfx = pygame.mixer.Sound("sounds/sfx/viper.wav")
relay_sfx = pygame.mixer.Sound("sounds/sfx/spawn1.wav")
hologram_hit_sfx = pygame.mixer.Sound("sounds/sfx/Randomize1214.wav")
mail_1_sfx = pygame.mixer.Sound("sounds/sfx/mail2.wav")
mail_2_sfx = [pygame.mixer.Sound("sounds/sfx/mail1.wav"), pygame.mixer.Sound("sounds/sfx/mail3.wav"), pygame.mixer.Sound("sounds/sfx/mail1.wav"), pygame.mixer.Sound("sounds/sfx/mail1.wav"), pygame.mixer.Sound("sounds/sfx/mail1.wav")]

paddle_hit = [pygame.mixer.Sound("sounds/sfx/paddle_hit.wav"), pygame.mixer.Sound("sounds/sfx/paddle_hit2.wav"), pygame.mixer.Sound("sounds/sfx/paddle_hit3.wav"), pygame.mixer.Sound("sounds/sfx/paddle_hit4.wav")]

def manage_music(engine, menu, matchmaker, game_play):
    if menu.current_mode not in ("arcade") and engine.state == 0:
        play_music(SubZeroed)
    elif menu.current_mode == "arcade" and engine.state == 0 and menu.menu_state == 2:
        play_music(BOOTLOADER)
    elif engine.state == 1 and (matchmaker.game_active or matchmaker.finished_active):
        if game_play.p2.char == "Max Terminus":
            play_battle_music(WalkingVirus, engine, matchmaker)
        elif game_play.p2.char == "Red Rupture":
            play_battle_music(Terrorizer, engine, matchmaker)
        elif game_play.p2.char == "Nolan":
            play_battle_music(TheExperiment, engine, matchmaker)
        elif game_play.p2.char == "G0blin":
            play_battle_music(DancingOni, engine, matchmaker)
        elif game_play.p2.char == "Aio":
            play_battle_music(GuardianAngel, engine, matchmaker)
        else:
            play_battle_music(WalkingVirus, engine, matchmaker)
    else:
        BGM_Channel.stop()  # stop music if boolean is False

def play_music(music):
    if not BGM_Channel.get_busy() or BGM_Channel.get_sound() != music:
        BGM_Channel.stop()
        BGM_Channel.play(music, loops=-1)

def play_battle_music(music, engine, matchmaker):
    if (not BGM_Channel.get_busy() or BGM_Channel.get_sound() != music) and engine.state == 1 and matchmaker.game_active:
        BGM_Channel.stop()
        BGM_Channel.play(music, loops=-1)