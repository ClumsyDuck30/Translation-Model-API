import torch
from omegaconf import OmegaConf
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from pydantic import BaseModel, Field


class TranslationModel:
    def __init__(self, config_path):
        self.config = OmegaConf.load(config_path)
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_path)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.config.model_path)

    def __call__(self, message: str):
        inputs = self.tokenizer(message, return_tensors="pt", padding=True)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs, max_length=512, num_beams=4, early_stopping=True
            )

        translated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return translated_text


# Data type of input must be str
class TranslationRequest(BaseModel):
    text: str = Field(
        ..., min_length=1, max_length=1500, description="Text need to be translated"
    )
