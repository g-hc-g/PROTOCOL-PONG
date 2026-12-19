import pygame

pygame.init()
the_font = pygame.font.Font("fonts/ThinPixel.ttf", 30)

class Device_Manager:
    def __init__(self):
        pygame.joystick.init()
        self.get_devices()
        self.joydown = False
        self.joyup = False
        self.joyright = False
        self.joyleft = False

    def get_devices(self):
        self.joysticks = [pygame.joystick.Joystick(n) for n in range(pygame.joystick.get_count())]  # condensed for loop to obtain each element from a list
        self.joystick_names = ["Keyboard"]
        self.joystick_names += [f"{joystick.get_instance_id()} {joystick.get_name()}" for joystick in self.joysticks]  # condensed for loop to obtain each element from a list

    def decide_input(self, event, key, button, joystick, id):  # returns True the instance a certain input is activated, returns False afterwards, even if input is held
        if event.type == pygame.KEYDOWN and (id == "K" or id is None):  # if a key is pressed, and the currently selected device is the keyboard:
            if event.key in key:
                return True
        elif event.type == pygame.JOYBUTTONDOWN and (str(event.instance_id) == id or id is None):  # if a button is pressed, and the currently selected device is a controller:
            if event.button in button:
                return True
        elif event.type == pygame.JOYAXISMOTION and (str(event.instance_id) == id or id is None):  # if a joystick is moved, and the currently selected device is a controller:
            if joystick != None:
                if joystick[0] == 0:  # HORIZONTAL Joystick movement
                    if joystick[1] > 0:
                        return self.get_joy_input(event, joystick, self.joyright)

                    if joystick[1] < 0:
                        return self.get_joy_input(event, joystick, self.joyleft)
                if joystick[0] == 1:  # VERTICAL Joystick movement
                    if joystick[1] > 0:
                        return self.get_joy_input(event, joystick, self.joyup)
                    if joystick[1] < 0:
                        return self.get_joy_input(event, joystick, self.joydown)
            else:
                pass
        else:
            return False

    def decide_holding_input(self, event, key, button, joystick, id):  # returns True as long as input is being held
        keys = pygame.key.get_pressed()
        if (id == "K" or id is None):
            for x in key:
                if keys[x]:
                    return True
        elif id != "K" or id is None:
            controller = pygame.joystick.Joystick(int(id))
            for x in button:
                if controller.get_button(x):
                    return True
                elif joystick != None:
                    if joystick[1] > 0:  # if joystick is being moved positively
                        if controller.get_axis(joystick[0]) >= joystick[1]:  # if joystick is beyond deadzone
                            return True
                    elif joystick[1] < 0:  # if joystick is being moved negatively
                        if controller.get_axis(joystick[0]) <= joystick[1]:  # if joystick is beyond deadzone
                            return True
        else:
            return False



    def get_joy_input(self, event, joystick, active):  # returns True the instance joystick is moved in a certain direction, returns False afterwards, and is not already in direction
        if joystick[1] > 0:  # positive joystick movement
            if event.axis == joystick[0] and event.value >= joystick[1] and not active:  # if joystick is moving in desired plane, and bigger than deadzone, and has just been moved:
                self.set_joy_state(joystick, True)
                return True
            elif event.axis == joystick[0] and event.value < joystick[1]:  # if action is already being held:
                self.set_joy_state(joystick, False)
                return False
        if joystick[1] < 0:  # negative joystick movement
            if event.axis == joystick[0] and event.value <= joystick[1] and not active:  # if joystick is moving in desired plane, and bigger than deadzone, and is not already in direction
                self.set_joy_state(joystick, True)
                return True
            elif event.axis == joystick[0] and event.value > joystick[1]:  # if action is already being held:
                self.set_joy_state(joystick, False)
                return False

    def set_joy_state(self, joystick, state):  # updates wether certain directions are being held or not
        if joystick[0] == 0:
            if joystick[1] > 0:
                self.joyright = state
            if joystick[1] < 0:
                self.joyleft = state
        if joystick[0] == 1:
            if joystick[1] > 0:
                self.joyup = state
            if joystick[1] < 0:
                self.joydown = state




class P1_Controls:
    def __init__(self, saved_input, input_dict):
        self.save(saved_input, input_dict)

    def save(self, saved_input, input_dict):
        self.keys = {"UP": saved_input[input_dict["P1 - Up"]],
                     "DOWN": saved_input[input_dict["P1 - Down"]],
                     "RIGHT": saved_input[input_dict["P1 - Right"]],
                     "LEFT": saved_input[input_dict["P1 - Left"]],
                     "SELECT": saved_input[input_dict["P1 - Select"]],
                     "CANCEL": saved_input[input_dict["P1 - Cancel"]],
                     }
        self.buttons = {"UP": saved_input[input_dict["P1 - GamePad - Up"]],
                        "DOWN": saved_input[input_dict["P1 - GamePad - Down"]],
                        "RIGHT": saved_input[input_dict["P1 - GamePad - Right"]],
                        "LEFT": saved_input[input_dict["P1 - GamePad - Left"]],
                        "SELECT": saved_input[input_dict["P1 - GamePad - Select"]],
                        "CANCEL": saved_input[input_dict["P1 - GamePad - Cancel"]],
                        }
        self.controller_id = saved_input[input_dict["P1 - Input Device"]][0]
        self.deadzone = (saved_input[input_dict["P1 Stick Deadzone"]] + 1) * 0.1

    def save_controller_id(self, controller_id):
        self.controller_id = controller_id


class P2_Controls:
    def __init__(self, saved_input, input_dict):
        self.save(saved_input, input_dict)

    def save(self, saved_input, input_dict):
        self.keys = {"UP": saved_input[input_dict["P2 - Up"]],
                     "DOWN": saved_input[input_dict["P2 - Down"]],
                     "RIGHT": saved_input[input_dict["P2 - Right"]],
                     "LEFT": saved_input[input_dict["P2 - Left"]],
                     "SELECT": saved_input[input_dict["P2 - Select"]],
                     "CANCEL": saved_input[input_dict["P2 - Cancel"]],
                     }
        self.buttons = {"UP": saved_input[input_dict["P2 - GamePad - Up"]],
                        "DOWN": saved_input[input_dict["P2 - GamePad - Down"]],
                        "RIGHT": saved_input[input_dict["P2 - GamePad - Right"]],
                        "LEFT": saved_input[input_dict["P2 - GamePad - Left"]],
                        "SELECT": saved_input[input_dict["P2 - GamePad - Select"]],
                        "CANCEL": saved_input[input_dict["P2 - GamePad - Cancel"]],
                        }
        self.controller_id = saved_input[input_dict["P2 - Input Device"]][0]
        self.deadzone = (saved_input[input_dict["P2 Stick Deadzone"]] + 1) * 0.1

    def save_controller_id(self, controller_id):
        self.controller_id = controller_id

device_manager = Device_Manager()

p1_controls = None
p2_controls = None
def create_player_controls(settings_interface):
    global p1_controls, p2_controls
    p1_controls = P1_Controls(settings_interface.saved_input_settings, settings_interface.input_dictionary)
    p2_controls = P2_Controls(settings_interface.saved_input_settings, settings_interface.input_dictionary)

def controls_prompt(prompts, screen):
    text_list = []  # List of Lists containing Font Objects and their Rects
    for prompt in prompts:
        text_list.append([the_font.render(f"{prompt[0]}-{prompt[1]}", False, "grey30")])  # appends Each Font Object to
                                                                                          # a list, inside text_list
    for i in range(len(text_list)):
        text_list[i].append(text_list[i][0].get_rect(bottomright = ((get_prompt_rect(i, text_list, 955), 715))))
        # adds Rect of Font Object to the list its inside

    for text in text_list:
        screen.blit(text[0], text[1])  # Pygame displays Font Objects via their Rect


def get_prompt_rect(i, text_list, sw_corner_pos): # RECURSION EXAMPLE, goes through each text and decides where the
                                                  # last one's position lands
    if i < len(text_list)-1:  # checks if element isn't the last element of text_list
        return get_prompt_rect(i+1, text_list, sw_corner_pos-(text_list[i][0].get_width() + 10))
        # Use of Recursion to calculate the width of the Font Objects in front of the current Font Object
        # (+10 creates gap between texts)
    else:
        return sw_corner_pos  # last Font Object is positioned in the bottom-right corner

#  This Recursion is necessary, displaying control prompts has to be dynamic because the player is able the change the
#  controls, meaning the labels will be different in text and length.


