import os
import sys
from pathlib import Path
SRC_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_ROOT.parent
for path in (PROJECT_ROOT, SRC_ROOT):
    path_str = str(path)
    if path_str not in sys.path: sys.path.insert(0, path_str)
from src.Loaders.Config_Loader import Config
from src.Events.EventManager import EventManager
from src.Game.GameLogic import GameLogic
from src.AI.AI_Controller import AIHandler
from src.Core.Interfaces.ISoundService import IAudioService
from src.Infrastructure.Container import Container
class MockAudioService(IAudioService):
    def play(self, sound_id: str, loop: bool = False) -> None: pass
    def stop(self, sound_id: str) -> None: pass
class HeadlessEnvironment:
    def __init__(self):
        self.config_loader = Config()
        self.config_loader.load_config()
        self.config = self.config_loader
        self.WIDTH = self.config.config_visuals["WIDTH"]
        self.HEIGHT = self.config.config_visuals["HEIGHT"]
        self.mode_game = {"Training AI": True, "Player": False, "AI": False}
        self.event_manager = EventManager()
        self.audio_service = MockAudioService()
        self.game_logic = GameLogic(
            self.WIDTH, 
            self.HEIGHT, 
            self.config.config_game, 
            self.mode_game, 
            self.audio_service, 
            self.event_manager)
        self.ai_handler = AIHandler(self)
        self.model_path = self.config.config_AI.get(
            "model_path",
            os.path.join(self.config.base_dir, "AI", "best_model.pyforge"),
        )
        self.model = None
        self.generation = 0
        self.exit = False
        self.running = False
    @property
    def player_one(self): return self.game_logic.player_one
    @property
    def player_two(self): return self.game_logic.player_two
    def reset(self, running=True, **kwargs):
        self.game_logic.reset_game()
        self.game_logic.player_one.reward = 0
        self.game_logic.player_two.reward = 0
        if hasattr(self, '_qlearning_state'): self.ai_handler.reset_qlearning_state()
        self.running = running
    def run(self):
        self.running = True
        while self.running:
            if self.mode_game["Training AI"]: self.game_logic.auto_play_player1()
            self.game_logic.update()
            max_score = self.config.config_game["max_score"]
            if (self.game_logic.player_one.score >= max_score or 
                self.game_logic.player_two.score >= max_score):
                self.running = False
    def run_with_model(self):
        self.ai_handler.set_runtime_model(self.model)
        self.reset(running=True)
        self.run()
        return self.game_logic.player_two.reward
def main():
    print("==================================================")
    print(" INICIANDO SIMULADOR HEADLESS (MODO ALTO RENDIMIENTO)")
    print("==================================================")
    env = HeadlessEnvironment()
    container = Container()
    container.game = env 
    trainer = container.get_trainer()
    if not trainer:
        print("[ERROR] Estrategia de entrenamiento no encontrada.")
        sys.exit(1)
    print(f"[*] Estrategia seleccionada: {trainer.__class__.__name__}")
    print("[*] Ejecutando generaciones matemáticas (Sin Frame Limits)...")
    best_model = trainer.train(env)
    print("\n[+] Entrenamiento Finalizado. Modelo listo para producción.")
    sys.exit(0)
if __name__ == "__main__": main()