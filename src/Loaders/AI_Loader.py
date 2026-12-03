from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import torch
from pyforgeai import (
    build_model,
    from_canonical_weights,
    load_model,
    set_weights_np,
    to_canonical_weights,
)


@dataclass
class AIModelLoadResult:
    model: Any = None
    model_found: bool = False
    error_message: str | None = None
    model_path: str | None = None
    backend: str | None = None


class AILoader:
    """Loads Space Pong AI checkpoints using PyForgeAI 2.0 with legacy .pth fallback."""

    def __init__(self, config_or_context: Any) -> None:
        if hasattr(config_or_context, "config_AI"):
            self.config = config_or_context
        else:
            self.config = getattr(config_or_context, "config", config_or_context)

    def _get_selected_training(self) -> str:
        type_training = self.config.config_AI.get("type_training", {})
        for key, enabled in type_training.items():
            if enabled:
                return str(key)
        raise ValueError("No se seleccionó un tipo de entrenamiento válido.")

    def _get_selected_model(self) -> str:
        type_model = self.config.config_AI.get("type_model", {})
        for key, enabled in type_model.items():
            if enabled:
                return str(key)
        raise ValueError("No se seleccionó un tipo de modelo válido.")

    def _get_hidden_architecture(self) -> list[int]:
        nn_cfg = self.config.config_AI.get("nn", {})
        layers = max(1, int(nn_cfg.get("hidden_layers", 2)))
        neurons = max(1, int(nn_cfg.get("neurons_per_layer", 6)))
        return [neurons] * layers

    def get_default_model_path(self) -> str:
        return os.path.join(self.config.base_dir, "AI", "best_model.pyforge")

    def _resolve_existing_model_path(self) -> str | None:
        ai_dir = os.path.join(self.config.base_dir, "AI")
        for filename in ("best_model.pyforge", "best_model.pth", "best_model.npz"):
            candidate = os.path.join(ai_dir, filename)
            if os.path.isfile(candidate):
                return candidate
        return None

    @staticmethod
    def _strip_duplicate_fc_keys(state_dict: dict[str, Any]) -> dict[str, Any]:
        has_hidden = any(k.startswith("hidden_layers.") for k in state_dict)
        if not has_hidden:
            return state_dict
        return {
            k: v
            for k, v in state_dict.items()
            if not (k.startswith("fc") and "." in k and k.split(".")[0][2:].isdigit())
        }

    def _load_legacy_torch_pth(self, path: str, backend: str) -> Any:
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        if not isinstance(checkpoint, dict):
            raise ValueError(f"Unsupported .pth checkpoint structure in '{path}'.")

        raw_sd = checkpoint.get("model_state_dict", checkpoint)
        if not isinstance(raw_sd, dict) or not raw_sd:
            raise ValueError(f"Checkpoint '{path}' does not contain a valid state_dict.")

        state_dict = self._strip_duplicate_fc_keys(raw_sd)
        has_hidden = any(k.startswith("hidden_layers.") for k in state_dict)
        if not has_hidden and "output_layer.weight" not in state_dict:
            raise ValueError(f"Legacy .pth checkpoint '{path}' does not match PyForgeAI MLP layers.")

        indices = sorted(
            {
                int(k.split(".")[1])
                for k in state_dict
                if k.startswith("hidden_layers.") and k.endswith(".weight")
            }
        )
        inferred_hidden = [int(state_dict[f"hidden_layers.{idx}.weight"].shape[0]) for idx in indices]
        if indices:
            in_sz = int(state_dict[f"hidden_layers.{indices[0]}.weight"].shape[1])
        else:
            in_sz = int(state_dict["output_layer.weight"].shape[1])
        out_sz = int(state_dict["output_layer.weight"].shape[0])

        torch_model = build_model("Pytorch", in_sz, out_sz, hidden_sizes=inferred_hidden)
        torch_model.load_state_dict(state_dict, strict=True)

        if backend.lower().startswith("tensorflow"):
            tf_model = build_model("Tensorflow", in_sz, out_sz, hidden_sizes=inferred_hidden)
            canonical = to_canonical_weights(torch_model)
            set_weights_np(tf_model, from_canonical_weights(canonical, "Tensorflow"))
            return tf_model
        return torch_model

    def load_model_result(self) -> AIModelLoadResult:
        selected_model: str | None = None
        path: str | None = None
        try:
            self._get_selected_training()
            selected_model = self._get_selected_model()
            path = self._resolve_existing_model_path()
            if path is None:
                return AIModelLoadResult(
                    model=None,
                    model_found=False,
                    error_message=None,
                    model_path=self.get_default_model_path(),
                    backend=selected_model,
                )

            try:
                model = load_model(path, backend=selected_model)
            except ValueError:
                if path.lower().endswith(".pth"):
                    model = self._load_legacy_torch_pth(path, selected_model)
                else:
                    raise

            return AIModelLoadResult(
                model=model,
                model_found=True,
                error_message=None,
                model_path=path,
                backend=selected_model,
            )
        except Exception as exc:
            return AIModelLoadResult(
                model=None,
                model_found=bool(path),
                error_message=str(exc),
                model_path=path,
                backend=selected_model,
            )
