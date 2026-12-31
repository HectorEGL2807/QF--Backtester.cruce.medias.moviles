from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

# Parametros del cruce de medias moviles
SHORT_WINDOW = 20
LONG_WINDOW = 50
WHIPSAW_DAYS = 10
COST_PER_TRADE = 0.001