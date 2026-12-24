"""Говорит голосом персонажа. Установка: Python 3.11, pip install chatterbox-tts
Пример: python say.py ru joy "Там ка́ждое у́тро начина́лось с пе́сни!" out.wav
Для русского ставьте ударение значком ́ после ударной гласной: так меньше ошибок."""
import copy, json, os, sys
import torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS, Conditionals

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "settings.json"), encoding="utf-8"))
pick = lambda d, lang: d.get(lang, d["default"])
_conds = {}

def cond(model, name):
    if name not in _conds:
        model.prepare_conditionals(os.path.join(HERE, name), exaggeration=0.5)
        _conds[name] = model.conds
    return _conds[name]

def say(model, text, lang="ru", emotion="neutral", seed=None):
    timbre, accent = cond(model, S["timbre_reference"]), cond(model, pick(S["accent_reference"], lang))
    model.conds = Conditionals(copy.deepcopy(accent.t3), timbre.gen)   # манера речи отдельно, тембр отдельно
    torch.manual_seed(S["seed"] if seed is None else seed)
    return model.generate(text, lang, exaggeration=S["emotions_exaggeration"][emotion], cfg_weight=pick(S["cfg_weight"], lang),
                          temperature=S["temperature"], repetition_penalty=S["repetition_penalty"], min_p=S["min_p"])

if __name__ == "__main__":
    lang, emotion, text, out = sys.argv[1:5]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)
    torchaudio.save(out, say(model, text, lang, emotion).cpu(), model.sr)
