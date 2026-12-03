import numpy as np
from pyforgeai import (
    IAIModel,
    MockAdapter,
    PyTorchAdapter,
    TensorFlowAdapter,
    wrap_model,
)
from src.Events.GameEvents import GameStateChangedEvent, ActionDecidedEvent


class AIHandler:
    def __init__(self, game):
        self.game = game
        self.prev_state = None
        self.prev_action = None
        self.prev_reward = 0
        self.model_adapter: IAIModel = None
        self.game.event_manager.subscribe(GameStateChangedEvent, self.handle_game_state_changed)

    def set_model(self, model_adapter: IAIModel):
        self.model_adapter = model_adapter

    def clear_model(self):
        self.model_adapter = None

    def set_runtime_model(self, model):
        if model is None:
            return
        if isinstance(model, IAIModel):
            self.model_adapter = model
            return
        current_model = self.model_adapter.get_internal_model() if self.model_adapter else None
        if current_model is model:
            return
        self.model_adapter = wrap_model(model)

    def get_state(self):
        game_logic = getattr(self.game, "game_logic", None)
        if game_logic is None:
            if self.prev_state is not None:
                return self.prev_state.copy()
            raise RuntimeError("No hay un GameLogic disponible para construir el estado actual.")
        return np.array([
            game_logic.player_one.rect.x, game_logic.player_one.rect.y,
            game_logic.player_two.rect.x, game_logic.player_two.rect.y,
            game_logic.balls[0].rect.x, game_logic.balls[0].rect.y
        ], dtype=np.float32)

    def handle_game_state_changed(self, event: GameStateChangedEvent):
        state_array = event.state_dto.to_array()
        if (
            self.game.mode_game.get("Training AI", False)
            and self.game.config.config_AI["type_training"].get("Q-learning", False)
            and getattr(self.game, "qlearning_trainer", None) is not None
        ):
            self._qlearning_actions(state_array, event.reward, event.p1_score, event.p2_score)
        else:
            if not self.model_adapter:
                return
            action = self.model_adapter.predict(state_array)
            self.game.event_manager.post(ActionDecidedEvent(action))

    def _qlearning_actions(self, current_state, current_reward, p1_score, p2_score):
        trainer = getattr(self.game, "qlearning_trainer", None)
        if trainer is None:
            return
        if self.prev_state is not None and self.prev_action is not None:
            reward = current_reward - self.prev_reward
            max_score = self.game.config.config_game["max_score"]
            done = (p1_score >= max_score or p2_score >= max_score)
            trainer.store_experience(self.prev_state, self.prev_action, reward, current_state, done)
        action = trainer.get_action(current_state)
        self.game.event_manager.post(ActionDecidedEvent(action))
        self.prev_state = current_state.copy()
        self.prev_action = action
        self.prev_reward = current_reward

    def reset_qlearning_state(self):
        self.prev_state = None
        self.prev_action = None
        self.prev_reward = 0

    def manual_save_model(self):
        model_path = getattr(self.game, "model_path", None)
        if self.model_adapter and model_path:
            self.model_adapter.save(model_path)
