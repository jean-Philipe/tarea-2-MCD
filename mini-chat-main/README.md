# MiniChat

## Linux setup
```bash
cd minichat_mvc_obs
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install pytest
# runtime deps (choose what you need):
pip install jupyterlab ipywidgets transformers torch accelerate
```

## Run console app
```bash
python -m minichat.app
```

## Run in Jupyter
```python
import sys
sys.path.append("/content/mini-chat/src")

from minichat.ui.chat_app import ChatApp
from IPython.display import display
app = ChatApp("DialoGPT-medium")
display(app.view.root)
```

## Tests
```bash
...
```
