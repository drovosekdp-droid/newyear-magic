import os, json, glob

CONFIG_PATH = os.path.expanduser("~/.config/newyear-magic.json")
DEFAULT_CONFIG = {
    "master": True, "tree": True, "garland": True, "snow": True,
    "fireworks": True, "christmas_star": True, "fireworks_music": "avariya",
    "tree_file": "/usr/share/newyear-magic/trees/Ёлочка 1.gif",
    "tree_scale": 100, "snow_count": 50,
    "garland_mode": "top", "garland_style": "bulbs", "garland_speed": 1
}

ALLOWED_MUSIC = ("chimes", "avariya", "abba", "shchedryk_ua", "carol_en")

def load_config():
    cfg = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg.update(json.load(f))
        except Exception:
            pass
    if cfg.get("garland_mode") not in ("top", "perimeter"):
        cfg["garland_mode"] = "top"
    if cfg.get("fireworks_music") not in ALLOWED_MUSIC:
        cfg["fireworks_music"] = "avariya"
    return cfg

def save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def list_trees():
    dirs = [
        "/usr/share/newyear-magic/trees",
        os.path.expanduser("~/newyear-magic/trees"),
        os.path.expanduser("~/.local/share/newyear-magic/trees")
    ]
    found, seen = [], set()
    for d in dirs:
        if os.path.isdir(d):
            for ext in ("*.gif", "*.png", "*.webp", "*.GIF", "*.PNG"):
                for path in sorted(glob.glob(os.path.join(d, ext))):
                    name = os.path.splitext(os.path.basename(path))[0]
                    if name not in seen:
                        seen.add(name)
                        found.append((name, path))
    if not found and os.path.exists("/usr/share/newyear-magic/elka.gif"):
        found.append(("Ёлочка 1", "/usr/share/newyear-magic/elka.gif"))
    return found
