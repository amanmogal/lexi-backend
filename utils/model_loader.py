import os
from pathlib import Path
from typing import Optional, Any, Dict, Callable
from functools import wraps
import time

from config import settings


class ModelStatus:
    NOT_LOADED = "not_loaded"
    LOADING = "loading"
    READY = "ready"
    ERROR = "error"


class ModelLoader:
    _instance: Optional['ModelLoader'] = None
    _models: Dict[str, Any] = {}
    _tokenizers: Dict[str, Any] = {}
    _status: Dict[str, str] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def _model_path_exists(self, path: str) -> bool:
        model_dir = Path(path)
        if not model_dir.exists():
            return False
        config_file = model_dir / "config.json"
        pytorch_file = model_dir / "pytorch_model.bin"
        safetensors_file = model_dir / "model.safetensors"
        return config_file.exists() and (pytorch_file.exists() or safetensors_file.exists())
    
    def get_status(self) -> Dict[str, str]:
        return {
            "classifier": self._get_model_status("classifier"),
            "ner": self._get_model_status("ner"),
            "generator": self._get_model_status("generator"),
            "recommender": self._get_model_status("recommender"),
        }
    
    def _get_model_status(self, model_name: str) -> str:
        if model_name in self._status:
            return self._status[model_name]
        path_key = f"{model_name.upper()}_MODEL_PATH"
        path = getattr(settings, path_key, f"models/{model_name}")
        if self._model_path_exists(path):
            return ModelStatus.NOT_LOADED
        return "not_available"
    
    def load_classifier(self) -> tuple:
        if "classifier" in self._models:
            return self._models["classifier"], self._tokenizers.get("classifier")
        
        self._status["classifier"] = ModelStatus.LOADING
        path = settings.CLASSIFIER_MODEL_PATH
        
        if not self._model_path_exists(path):
            self._status["classifier"] = "not_available"
            return None, None
        
        try:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForSequenceClassification.from_pretrained(path)
            model.to(settings.MODEL_DEVICE)
            model.eval()
            
            self._models["classifier"] = model
            self._tokenizers["classifier"] = tokenizer
            self._status["classifier"] = ModelStatus.READY
            return model, tokenizer
        except Exception as e:
            self._status["classifier"] = ModelStatus.ERROR
            print(f"Error loading classifier: {e}")
            return None, None
    
    def load_ner(self) -> tuple:
        if "ner" in self._models:
            return self._models["ner"], self._tokenizers.get("ner")
        
        self._status["ner"] = ModelStatus.LOADING
        path = settings.NER_MODEL_PATH
        
        if not self._model_path_exists(path):
            self._status["ner"] = "not_available"
            return None, None
        
        try:
            from transformers import AutoModelForTokenClassification, AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForTokenClassification.from_pretrained(path)
            model.to(settings.MODEL_DEVICE)
            model.eval()
            
            self._models["ner"] = model
            self._tokenizers["ner"] = tokenizer
            self._status["ner"] = ModelStatus.READY
            return model, tokenizer
        except Exception as e:
            self._status["ner"] = ModelStatus.ERROR
            print(f"Error loading NER: {e}")
            return None, None
    
    def load_generator(self) -> tuple:
        if "generator" in self._models:
            return self._models["generator"], self._tokenizers.get("generator")
        
        self._status["generator"] = ModelStatus.LOADING
        path = settings.GENERATOR_MODEL_PATH
        
        if not self._model_path_exists(path):
            self._status["generator"] = "not_available"
            return None, None
        
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForCausalLM.from_pretrained(path)
            model.to(settings.MODEL_DEVICE)
            model.eval()
            
            self._models["generator"] = model
            self._tokenizers["generator"] = tokenizer
            self._status["generator"] = ModelStatus.READY
            return model, tokenizer
        except Exception as e:
            self._status["generator"] = ModelStatus.ERROR
            print(f"Error loading generator: {e}")
            return None, None
    
    def load_recommender(self) -> tuple:
        if "recommender" in self._models:
            return self._models["recommender"], self._tokenizers.get("recommender")
        
        self._status["recommender"] = ModelStatus.LOADING
        path = settings.RECOMMENDER_MODEL_PATH
        
        if not self._model_path_exists(path):
            self._status["recommender"] = "not_available"
            return None, None
        
        try:
            from transformers import AutoModel, AutoTokenizer
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModel.from_pretrained(path)
            model.to(settings.MODEL_DEVICE)
            model.eval()
            
            self._models["recommender"] = model
            self._tokenizers["recommender"] = tokenizer
            self._status["recommender"] = ModelStatus.READY
            return model, tokenizer
        except Exception as e:
            self._status["recommender"] = ModelStatus.ERROR
            print(f"Error loading recommender: {e}")
            return None, None
    
    def is_model_ready(self, model_name: str) -> bool:
        return self._status.get(model_name) == ModelStatus.READY


model_loader = ModelLoader()
