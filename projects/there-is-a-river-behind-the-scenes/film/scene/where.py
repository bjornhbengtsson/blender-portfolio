"""Where things are. RIVER_SCENE can name another copy of the film's scene folder, such as one that already holds drops/ and foam/."""
import os
SCENE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(SCENE)
RIVER = os.environ.get("RIVER_SCENE") or os.path.join(os.path.dirname(os.path.dirname(FILM)), "there-is-a-river", "film", "scene")
CACHE = os.environ.get("RIVER_CACHE") or os.path.join(FILM, "cache"); os.makedirs(CACHE, exist_ok=True)
OUT = os.path.join(FILM, "renders", "final"); FONT = os.path.join(FILM, "tools", "titles", "fonts", "EBGaramond-Latin.ttf"); ART = os.path.join(SCENE, "painting.jpg")
