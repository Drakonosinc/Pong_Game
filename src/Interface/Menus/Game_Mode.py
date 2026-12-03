import os

import pygame
from pyforgeui import RetroVisualFX

from .Base_Menu import BaseMenu
from Utils.States import GameState


class GameMode(BaseMenu):
    def __init__(self, interface):
        super().__init__(interface)
        self.buttons = {}
        self.inputs = {}
        self.config_buttons = {}
        self.config_genetic_buttons = {}
        self.config_qlearning_buttons = {}
        self.training_genetic_elements = {}
        self.training_qlearning_elements = {}
        font_dir = getattr(self.interface, "font_path", None)
        font_ttf = os.path.join(font_dir, "8bitOperatorPlusSC-Bold.ttf") if isinstance(font_dir, (str, os.PathLike)) else ""
        self._font_modegame = (
            pygame.font.Font(font_ttf, 22)
            if font_ttf and os.path.exists(font_ttf)
            else pygame.font.Font(None, 22)
        )

    def setup_buttons(self):
        self._setup_navigation_buttons()
        self._setup_mode_buttons()
        self._setup_score_buttons()
        self._setup_input_fields()
        self._setup_type_training_buttons()
        self._setup_training_genetic_elements()
        self._setup_training_qlearning_elements()
        self._setup_scroll_bar()
        self._setup_config_game_buttons()
        self._update_mode_buttons()
        self._update_continue_button_state()

    def _setup_navigation_buttons(self):
        factory = self.interface.button_factory_f5
        self.buttons["back"] = factory.create_PolygonButton({
            "position": ((50, 350), (50, 380), (25, 365)),
            "position2": ((50, 340), (50, 390), (10, 365)),
            "command1": lambda: self.change_mains({"main": GameState.MENU}),
        })
        self.buttons["continue"] = factory.create_PolygonButton({
            "position": ((650, 350), (650, 380), (675, 365)),
            "position2": ((650, 340), (650, 390), (690, 365)),
            "command1": lambda: self.change_mains(
                {"main": GameState.PLAYING, "run": True, "command": self.interface.game_logic.init_entities}
            ),
        })
        self.interface.back_button = self.buttons["back"]
        self.interface.continue_button = self.buttons["continue"]

    def _setup_mode_buttons(self):
        factory = self.interface.button_factory_f5
        self.buttons["training_ai"] = factory.create_TextButton({
            "text": "Training AI",
            "position": (self.WIDTH / 2 - 70, self.HEIGHT / 2 - 136),
            "command1": lambda: self._set_game_mode(training_ai=True),
            "command2": self._update_mode_buttons,
        })
        self.buttons["player"] = factory.create_TextButton({
            "text": "One Vs One",
            "position": (self.WIDTH / 2 - 64, self.HEIGHT / 2 - 110),
            "command1": lambda: self._set_game_mode(player=True),
            "command2": self._update_mode_buttons,
        })
        self.buttons["ai"] = factory.create_TextButton({
            "text": "One Vs Ai",
            "position": (self.WIDTH / 2 - 58, self.HEIGHT / 2 - 84),
            "command1": lambda: self._set_game_mode(ai=True),
            "command2": self._update_mode_buttons,
        })
        self.interface.training_ai_button = self.buttons["training_ai"]
        self.interface.player_button = self.buttons["player"]
        self.interface.ai_button = self.buttons["ai"]

    def _set_game_mode(self, training_ai=False, player=False, ai=False):
        game = self.interface.game
        if training_ai and game and not game.can_use_training_ai():
            return
        if ai and game and not game.can_use_saved_model_ai():
            return
        self.interface.mode_game["Training AI"] = training_ai
        self.interface.mode_game["Player"] = player
        self.interface.mode_game["AI"] = ai
        self._update_continue_button_state()

    def _set_mode_button_state(self, button_key, mode_key, available):
        button = self.buttons[button_key]
        selected = self.interface.mode_game[mode_key]
        color = self.interface.SKYBLUE if selected and available else self.interface.WHITE if available else self.interface.GRAY
        button.change_item({"color": color, "pressed": available, "detect_mouse": available})

    def _update_mode_buttons(self):
        game = self.interface.game
        self._set_mode_button_state("training_ai", "Training AI", game.can_use_training_ai() if game else False)
        self._set_mode_button_state("player", "Player", True)
        self._set_mode_button_state("ai", "AI", game.can_use_saved_model_ai() if game else False)
        self._update_continue_button_state()

    def _setup_score_buttons(self):
        factory = self.interface.button_factory_f5
        self.buttons["decrease_score"] = factory.create_PolygonButton({
            "color": self.interface.BLACK,
            "position": ((320, 185), (320, 205), (300, 195)),
            "position2": ((320, 181), (320, 209), (294, 195)),
            "color2": self.interface.WHITE,
            "repeat_button": True,
            "command1": lambda: self.increase_decrease_variable(self.config.config_game, "max_score", 1, -1),
        })
        self.buttons["increase_score"] = factory.create_PolygonButton({
            "color": self.interface.BLACK,
            "position": ((380, 185), (380, 205), (400, 195)),
            "position2": ((380, 181), (380, 209), (406, 195)),
            "color2": self.interface.WHITE,
            "repeat_button": True,
            "command1": lambda: self.increase_decrease_variable(self.config.config_game, "max_score"),
        })
        self.interface.decrease_score_button = self.buttons["decrease_score"]
        self.interface.increase_score_button = self.buttons["increase_score"]

    def _setup_input_fields(self):
        factory = self.interface.button_factory_f5
        self.inputs["player1"] = factory.create_InputText({"text": "Player", "color": (0, 0, 0), "position": (8, 40, 271, 25)})
        self.inputs["player2"] = factory.create_InputText({"text": "PC", "color": (0, 0, 0), "position": (418, 40, 275, 25)})
        self.interface.input_player1 = self.inputs["player1"]
        self.interface.input_player2 = self.inputs["player2"]

    def _setup_training_genetic_elements(self):
        self._setup_training_genetic_buttons()
        self._setup_training_genetic_texts()

    def _setup_training_qlearning_elements(self):
        self._setup_training_qlearning_buttons()
        self._setup_training_qlearning_texts()

    def _setup_type_training_buttons(self):
        factory = self.interface.button_factory_f5
        self.buttons["text_S"] = factory.create_Text({"text": "Save model", "position": (5, self.HEIGHT / 2 - 136), "detect_mouse": False})
        self.buttons["save_model"] = factory.create_TextButton({
            "text": "OFF",
            "color": self.interface.SKYBLUE,
            "position": (145, self.HEIGHT / 2 - 136),
            "command1": lambda: self.on_off(self.config.config_AI, "model_save"),
            "command2": self.config.save_config,
        })
        self.buttons["box_type_training"] = factory.create_ComboBox({"text": "Training", "position": (5, self.HEIGHT / 2 - 106)})
        self.buttons["box_type_training"].charge_elements({
            "Genetic": lambda: (self._update_type_training("Genetic"), self._setup_scroll_bar()),
            "Q-learning": lambda: (self._update_type_training("Q-learning"), self._setup_scroll_bar()),
        })
        self.buttons["box_type_model"] = factory.create_ComboBox({"text": "Model", "position": (5, self.HEIGHT / 2 - 76)})
        self.buttons["box_type_model"].charge_elements({
            "Pytorch": lambda: self._update_model_ai("Pytorch"),
            "Tensorflow": lambda: self._update_model_ai("Tensorflow"),
        })
        self.buttons["config_model_ai"] = factory.create_TextButton({
            "text": "AI parameters",
            "position": (5, self.HEIGHT / 2 - 46),
            "command1": lambda: self.change_mains({"main": GameState.AI_MENU}),
        })
        self.interface.save_model_button = self.buttons["save_model"]
        self.interface.box_type_training = self.buttons["box_type_training"]
        self.interface.box_type_model = self.buttons["box_type_model"]
        self._apply_training_button_colors()
        self._apply_model_button_colors()

    def _apply_training_button_colors(self):
        training_buttons = {
            "Genetic": self.buttons["box_type_training"].return_buttons("Genetic"),
            "Q-learning": self.buttons["box_type_training"].return_buttons("Q-learning"),
        }
        self.check_item(self.config.config_AI["type_training"], self.interface.RED, self.interface.WHITE, "color", **training_buttons)

    def _apply_model_button_colors(self):
        model_buttons = {
            "Pytorch": self.buttons["box_type_model"].return_buttons("Pytorch"),
            "Tensorflow": self.buttons["box_type_model"].return_buttons("Tensorflow"),
        }
        self.check_item(self.config.config_AI["type_model"], self.interface.RED, self.interface.WHITE, "color", **model_buttons)

    def _request_ai_reload(self):
        if self.interface.game:
            self.interface.game.request_ai_preload(force=True)
        self._update_mode_buttons()

    def _update_type_training(self, button):
        for key in self.config.config_AI["type_training"]:
            self.config.config_AI["type_training"][key] = key == button
        self._apply_training_button_colors()
        self.config.save_config()
        self._request_ai_reload()

    def _update_model_ai(self, button):
        for key in self.config.config_AI["type_model"]:
            self.config.config_AI["type_model"][key] = key == button
        self._apply_model_button_colors()
        self.config.save_config()
        self._request_ai_reload()

    def _setup_training_genetic_buttons(self):
        factory = self.interface.button_factory_f5
        self.config_genetic_buttons["increase_generation"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "generation_value"),
            "command2": self._update_training_genetic_texts,
        })
        self.config_genetic_buttons["decrease_generation"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "generation_value", 1, -1),
            "command2": self._update_training_genetic_texts,
        })
        self.config_genetic_buttons["increase_population"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "population_value"),
            "command2": self._update_training_genetic_texts,
        })
        self.config_genetic_buttons["decrease_population"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "population_value", 1, -1),
            "command2": self._update_training_genetic_texts,
        })
        self.config_genetic_buttons["increase_try_for_ai"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 + 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "try_for_ai"),
            "command2": self._update_training_genetic_texts,
        })
        self.config_genetic_buttons["decrease_try_for_ai"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 + 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["genetic"], "try_for_ai", 1, -1),
            "command2": self._update_training_genetic_texts,
        })
        for key, button in self.config_genetic_buttons.items():
            setattr(self.interface, key, button)

    def _setup_training_genetic_texts(self):
        factory = self.interface.button_factory_f5
        genetic = self.config.config_AI["genetic"]
        self.training_genetic_elements["text_C"] = factory.create_Text({
            "text": "Config Training\n            AI            ",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 132),
            "detect_mouse": False,
            "highlight_second_line": False,
        })
        self.training_genetic_elements["text_G"] = factory.create_Text({
            "text": f"Generation Size\n{genetic['generation_value']:^26}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 81),
            "detect_mouse": False,
        })
        self.training_genetic_elements["text_P"] = factory.create_Text({
            "text": f"Population Size\n{genetic['population_value']:^26}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 26),
            "detect_mouse": False,
        })
        try_width = 28 if genetic["try_for_ai"] < 10 else 26
        self.training_genetic_elements["text_A"] = factory.create_Text({
            "text": f"Attempts By AI\n{genetic['try_for_ai']:^{try_width}}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 + 29),
            "detect_mouse": False,
        })
        self.interface.text_in_training_ai = list(self.training_genetic_elements.values())

    def _setup_training_qlearning_buttons(self):
        factory = self.interface.button_factory_f5
        self.config_qlearning_buttons["episodes_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "episodes"),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["episodes_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "episodes", True, -1),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["learning_rate_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "learning_rate", False, 0.001),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["learning_rate_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "learning_rate", 0.001, -0.001),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["gamma_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 + 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "gamma", False, 0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["gamma_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 + 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "gamma", 0.01, -0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_start_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 + 110),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_start", False, 0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_start_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 + 110),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_start", 0.01, -0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_end_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 + 165),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_end", False, 0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_end_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 + 165),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_end", 0.01, -0.01),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_decay_increase"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 + 220),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_decay", False, 0.001),
            "command2": self._update_training_qlearning_texts,
        })
        self.config_qlearning_buttons["epsilon_decay_decrease"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 + 220),
            "command1": lambda: self.increase_decrease_variable(self.config.config_AI["q_learning"], "epsilon_decay", 0.001, -0.001),
            "command2": self._update_training_qlearning_texts,
        })

    def _setup_training_qlearning_texts(self):
        factory = self.interface.button_factory_f5
        q_learning = self.config.config_AI["q_learning"]
        self.training_qlearning_elements["text_C"] = factory.create_Text({
            "text": "Config Training\n            AI            ",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 132),
            "detect_mouse": False,
            "highlight_second_line": False,
        })
        self.training_qlearning_elements["text_E"] = factory.create_Text({
            "text": f"Episodes Size\n{q_learning['episodes']:^26}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 81),
            "detect_mouse": False,
        })
        self.training_qlearning_elements["text_LR"] = factory.create_Text({
            "text": f"Learning Rate\n{q_learning['learning_rate']:^25.3f}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 26),
            "detect_mouse": False,
        })
        self.training_qlearning_elements["text_G"] = factory.create_Text({
            "text": f"Gamma Size\n{q_learning['gamma']:^25.2f}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 + 29),
            "detect_mouse": False,
        })
        self.training_qlearning_elements["text_ES"] = factory.create_Text({
            "text": f"Epsilon Start\n{q_learning['epsilon_start']:^25.3f}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 + 84),
            "detect_mouse": False,
        })
        self.training_qlearning_elements["text_EE"] = factory.create_Text({
            "text": f"Epsilon End\n{q_learning['epsilon_end']:^25.3f}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 + 139),
            "detect_mouse": False,
        })
        self.training_qlearning_elements["text_ED"] = factory.create_Text({
            "text": f"Epsilon Decay\n{q_learning['epsilon_decay']:^25.3f}",
            "position": (self.WIDTH / 2 + 120, self.HEIGHT / 2 + 194),
            "detect_mouse": False,
        })

    def _setup_scroll_bar(self):
        factory = self.interface.button_factory_f5
        self.config_buttons["scroll"] = factory.create_ScrollBar({
            "position": (self.WIDTH - 30, 100, 20, self.HEIGHT - 200),
            "thumb_height": 24,
            "scroll_area": pygame.Rect(0, 68, self.WIDTH, self.HEIGHT - 128),
        })
        buttons_list = list(
            self.config_genetic_buttons.values()
            if self.interface.config.config_AI["type_training"]["Genetic"]
            else self.config_qlearning_buttons.values()
        )
        text_list = list(
            self.training_genetic_elements.values()
            if self.interface.config.config_AI["type_training"]["Genetic"]
            else self.training_qlearning_elements.values()
        )
        self.config_buttons["scroll"].update_elements([*text_list, *buttons_list])
        self.interface.scroll = self.config_buttons["scroll"]

    def _setup_config_game_buttons(self):
        factory = self.interface.button_factory_f5
        self.config_buttons["increase_balls"] = factory.create_TextButton({
            "text": ">",
            "position": (self.WIDTH - 100, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_game, "number_balls"),
            "command2": self.interface.game_logic.init_entities,
        })
        self.config_buttons["decrease_balls"] = factory.create_TextButton({
            "text": "<",
            "position": (self.WIDTH - 178, self.HEIGHT / 2 - 55),
            "command1": lambda: self.increase_decrease_variable(self.config.config_game, "number_balls", True, -1),
            "command2": self.interface.game_logic.init_entities,
        })
        self.interface.increase_balls = self.config_buttons["increase_balls"]
        self.interface.decrease_balls = self.config_buttons["decrease_balls"]

    def _update_training_genetic_texts(self):
        genetic = self.config.config_AI["genetic"]
        if "text_G" in self.training_genetic_elements:
            self.training_genetic_elements["text_G"].change_item({"text": f"Generation Size\n{genetic['generation_value']:^26}"})
        if "text_P" in self.training_genetic_elements:
            self.training_genetic_elements["text_P"].change_item({"text": f"Population Size\n{genetic['population_value']:^26}"})
        if "text_A" in self.training_genetic_elements:
            try_width = 28 if genetic["try_for_ai"] < 10 else 26
            self.training_genetic_elements["text_A"].change_item({"text": f"Attempts By AI\n{genetic['try_for_ai']:^{try_width}}"})

    def _update_training_qlearning_texts(self):
        q_learning = self.config.config_AI["q_learning"]
        if "text_E" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_E"].change_item({"text": f"Episodes Size\n{q_learning['episodes']:^26}"})
        if "text_LR" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_LR"].change_item({"text": f"Learning Rate\n{q_learning['learning_rate']:^25.3f}"})
        if "text_G" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_G"].change_item({"text": f"Gamma Size\n{q_learning['gamma']:^25.2f}"})
        if "text_ES" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_ES"].change_item({"text": f"Epsilon Start\n{q_learning['epsilon_start']:^25.3f}"})
        if "text_EE" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_EE"].change_item({"text": f"Epsilon End\n{q_learning['epsilon_end']:^25.3f}"})
        if "text_ED" in self.training_qlearning_elements:
            self.training_qlearning_elements["text_ED"].change_item({"text": f"Epsilon Decay\n{q_learning['epsilon_decay']:^25.3f}"})

    def _update_score_button_state(self):
        can_decrease = self.config.config_game["max_score"] > 1
        self.buttons["decrease_score"].change_item({"pressed": can_decrease, "detect_mouse": can_decrease})

    def _update_continue_button_state(self):
        can_continue = self.interface.game.can_continue_selected_mode() if self.interface.game else False
        self.buttons["continue"].change_item({
            "color": self.interface.WHITE if can_continue else self.interface.GRAY,
            "pressed": can_continue,
            "detect_mouse": can_continue,
        })

    def update_training_ai_save_model(self):
        self.buttons["save_model"].change_item({
            "color": self.interface.SKYBLUE if self.config.config_AI["model_save"] else self.interface.RED,
            "text": "ON" if self.config.config_AI["model_save"] else "OFF",
        })

    def _draw_section_frames(self):
        # Left AI controls HUD frame (aligned at y=68 below player 1 input)
        if self.interface.mode_game["Training AI"]:
            self.draw_hud_frame(
                (3, int(self.HEIGHT / 2 - 132), 230, 120),
                accent_color=(56, 189, 248),
                bg_alpha=145,
                corner_size=10,
            )
        # Center Game Mode & Max Score HUD frame (aligned at y=68 below Game Mode title)
        self.draw_hud_frame(
            (int(self.WIDTH / 2 - 82), int(self.HEIGHT / 2 - 132), 164, 150),
            accent_color=(168, 85, 247),
            bg_alpha=145,
            corner_size=10,
        )
        # Right Configuration HUD frame (only when a mode is active, aligned at y=68 below player 2 input)
        if any(self.interface.mode_game.get(k, False) for k in ("Training AI", "Player", "AI")):
            right_x = int(self.WIDTH / 2 + 108)
            right_y = int(self.HEIGHT / 2 - 132)
            right_w = max(80, int(self.WIDTH - right_x - 6))
            right_h = max(80, int(self.HEIGHT - right_y - 60))
            self.draw_hud_frame(
                (right_x, right_y, right_w, right_h),
                accent_color=(56, 189, 248),
                bg_alpha=145,
                corner_size=10,
            )

    def render(self):
        self.draw_retro_backdrop(show_grid=True, show_particles=True)
        self._draw_section_frames()
        self._render_main_texts(self._font_modegame)
        if self.interface.mode_game["Training AI"]:
            if self.interface.config.config_AI["type_training"]["Genetic"]:
                self._render_training_genetic()
            elif self.interface.config.config_AI["type_training"]["Q-learning"]:
                self._render_training_qlearning()
        elif self.interface.mode_game["Player"] or self.interface.mode_game["AI"]:
            self._render_game_options()
        self.execute_buttons()
        self._update_score_button_state()
        self.draw_post_overlay()

    def _render_main_texts(self, font_modegame):
        self.draw_styled_label(font_modegame, "Game Mode", (self.WIDTH / 2 - 70, self.HEIGHT / 2 - 162), color=(255, 255, 255), glow_color=(168, 85, 247))
        self.draw_styled_label(self.interface.font5, "Enter Player Name One", (7, 10), color=(255, 255, 255), glow_color=(56, 189, 248))
        self.draw_styled_label(self.interface.font5, "Enter Player Name Two", (416, 10), color=(255, 255, 255), glow_color=(56, 189, 248))
        self.draw_styled_label(font_modegame, "Max Score", (self.WIDTH / 2 - 68, self.HEIGHT / 2 - 50), color=(255, 255, 255), glow_color=(56, 189, 248))
        self.draw_styled_label(font_modegame, f"{self.config.config_game['max_score']}", (self.WIDTH / 2 - 8, self.HEIGHT / 2 - 20), color=(255, 199, 51), glow_color=(255, 199, 51))
        status_text, status_color = self.interface.game.get_ai_status()
        RetroVisualFX.draw_status_badge(self.screen, self.interface.font5, status_text, (10, self.HEIGHT - 24), status_color=status_color)

    def _render_training_genetic(self):
        for text_element in self.training_genetic_elements.values():
            text_element.draw()
        self.update_training_ai_save_model()

    def _render_training_qlearning(self):
        for text_element in self.training_qlearning_elements.values():
            text_element.draw()
        self.update_training_ai_save_model()

    def _render_game_options(self):
        config_text = "Configuration of\n       Gameplay       "
        width = 28 if self.config.config_game["number_balls"] < 10 else 26
        balls_text = f"Number of Balls\n{self.config.config_game['number_balls']:^{width}}"
        self.draw_styled_label(self.interface.font5, config_text, (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 136), color=(255, 255, 255), glow_color=(56, 189, 248))
        self.draw_styled_label(self.interface.font5, balls_text, (self.WIDTH / 2 + 120, self.HEIGHT / 2 - 81), color=(255, 255, 255), glow_color=(56, 189, 248), highlight_second_line=True)

    def execute_buttons(self):
        self._update_mode_buttons()
        common_buttons = [
            self.buttons["back"],
            self.buttons["continue"],
            self.buttons["training_ai"],
            self.buttons["player"],
            self.buttons["ai"],
            self.buttons["decrease_score"],
            self.buttons["increase_score"],
            self.inputs["player1"],
            self.inputs["player2"],
        ]
        if self.interface.mode_game["Training AI"]:
            common_buttons.extend([
                self.buttons.get("text_S"),
                self.buttons.get("save_model"),
                self.buttons["config_model_ai"],
            ])
        for button in common_buttons:
            button.draw()
        if self.interface.mode_game["Training AI"]:
            if self.interface.config.config_AI["type_training"]["Genetic"]:
                self._execute_training_genetic_buttons()
            elif self.interface.config.config_AI["type_training"]["Q-learning"]:
                self._execute_training_qlearning_buttons()
            self.config_buttons["scroll"].draw()
            # Draw dropdown comboboxes last so open popup overlays render on top
            if self.buttons.get("box_type_model"):
                self.buttons["box_type_model"].draw()
            if self.buttons.get("box_type_training"):
                self.buttons["box_type_training"].draw()
        elif self.interface.mode_game["Player"] or self.interface.mode_game["AI"]:
            self._execute_game_config_buttons()

    def get_interactive_widgets(self) -> list:
        widgets = [
            self.buttons.get("back"),
            self.buttons.get("continue"),
            self.buttons.get("training_ai"),
            self.buttons.get("player"),
            self.buttons.get("ai"),
            self.buttons.get("decrease_score"),
            self.buttons.get("increase_score"),
            self.inputs.get("player1"),
            self.inputs.get("player2"),
        ]
        if self.interface.mode_game.get("Training AI"):
            widgets.extend([
                self.buttons.get("save_model"),
                self.buttons.get("config_model_ai"),
                self.buttons.get("box_type_training"),
                self.buttons.get("box_type_model"),
                self.config_buttons.get("scroll"),
            ])
            if self.interface.config.config_AI["type_training"].get("Genetic"):
                widgets.extend(self.config_genetic_buttons.values())
            elif self.interface.config.config_AI["type_training"].get("Q-learning"):
                widgets.extend(self.config_qlearning_buttons.values())
        elif self.interface.mode_game.get("Player") or self.interface.mode_game.get("AI"):
            widgets.extend([
                self.config_buttons.get("increase_balls"),
                self.config_buttons.get("decrease_balls"),
            ])
        return [w for w in widgets if w is not None]

    def _execute_training_genetic_buttons(self):
        for button in self.config_genetic_buttons.values():
            button.draw()

    def _execute_training_qlearning_buttons(self):
        for button in self.config_qlearning_buttons.values():
            button.draw()

    def _execute_game_config_buttons(self):
        config_buttons = [self.config_buttons["increase_balls"], self.config_buttons["decrease_balls"]]
        for button in config_buttons:
            button.draw()
