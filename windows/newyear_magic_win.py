import os, sys, winreg, json, glob, time, math, random, datetime, threading, ctypes, subprocess
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageSequence
import pystray

try: ctypes.windll.user32.SetProcessDPIAware()
except Exception: pass

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
ES_CONTINUOUS = 0x80000000
ES_DISPLAY_REQUIRED = 0x00000002
ES_SYSTEM_REQUIRED = 0x00000001

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

def resource_path(rel_path):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)

CONFIG_PATH = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'newyear-magic.json')
DEFAULT_CONFIG = {
    'master': True, 'tree': True, 'garland': True, 'snow': True,
    'fireworks': True, 'christmas_star': True, 'fireworks_music': 'avariya',
    'tree_name': 'Ёлочка 1', 'tree_scale': 100, 'snow_count': 50,
    'garland_mode': 'top', 'garland_style': 'bulbs', 'garland_speed': 1,
    'tree_x': -1, 'tree_y': -1
}

def load_config():
    cfg = DEFAULT_CONFIG.copy()
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f: cfg.update(json.load(f))
        except Exception: pass
    return cfg

def save_config(cfg):
    try:
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f: json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception: pass

def list_trees():
    tdir = resource_path(os.path.join('assets', 'trees'))
    found = {}
    if os.path.isdir(tdir):
        for path in sorted(glob.glob(os.path.join(tdir, '*.*'))):
            found[os.path.splitext(os.path.basename(path))[0]] = path
    return found

def wake_windows_screen():
    try:
        kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED)
        user32.mouse_event(0x0001, 1, 1, 0, 0)
        user32.mouse_event(0x0001, -1, -1, 0, 0)
    except Exception: pass

def set_win_style(tk_win, click_through=True):
    tk_win.update_idletasks()
    hwnd = user32.GetParent(tk_win.winfo_id()) or tk_win.winfo_id()
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    flags = WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW
    if click_through: flags |= WS_EX_TRANSPARENT
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | flags)

RUN_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"

def get_autostart():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_READ) as k:
            winreg.QueryValueEx(k, "NewYearMagic")
            return True
    except Exception:
        lnk = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "Новогодняя магия.lnk")
        return os.path.exists(lnk)

def set_autostart(enable):
    exe_path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
            if enable:
                winreg.SetValueEx(k, "NewYearMagic", 0, winreg.REG_SZ, f'"{exe_path}"')
            else:
                try: winreg.DeleteValue(k, "NewYearMagic")
                except FileNotFoundError: pass
    except Exception: pass
    if not enable:
        lnk = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "Новогодняя магия.lnk")
        if os.path.exists(lnk):
            try: os.remove(lnk)
            except Exception: pass
class NewYearApp:
    def __init__(self):
        self.cfg = load_config()
        self.trees = list_trees()
        if self.cfg['tree_name'] not in self.trees and self.trees:
            self.cfg['tree_name'] = list(self.trees.keys())[0]

        self.mci = ctypes.windll.winmm.mciSendStringW
        self.root = tk.Tk()
        self.root.title('Новогодняя магия')
        self.root.resizable(False, False)
        self.root.configure(bg='#26292e')
        self.root.attributes('-topmost', True)
        icon_p = resource_path(os.path.join('assets', 'icon.png'))
        if os.path.exists(icon_p):
            self.tk_icon = ImageTk.PhotoImage(Image.open(icon_p))
            self.root.iconphoto(True, self.tk_icon)

        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.W, self.H = sw, sh
        self.root.geometry(f'365x615+{sw - 365}+12')

        self.TRANSP_COLOR = '#010203'
        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        self.overlay.geometry(f'{sw}x{sh}+0+0')
        self.overlay.attributes('-topmost', True)
        self.overlay.configure(bg=self.TRANSP_COLOR)
        self.overlay.attributes('-transparentcolor', self.TRANSP_COLOR)
        self.canvas = tk.Canvas(self.overlay, width=sw, height=sh, bg=self.TRANSP_COLOR, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        set_win_style(self.overlay, click_through=True)

        self.tree_win = tk.Toplevel(self.root)
        self.tree_win.overrideredirect(True)
        self.tree_win.attributes('-topmost', True)
        self.tree_win.configure(bg=self.TRANSP_COLOR)
        self.tree_win.attributes('-transparentcolor', self.TRANSP_COLOR)
        self.tree_lbl = tk.Label(self.tree_win, bg=self.TRANSP_COLOR, bd=0, cursor='fleur')
        self.tree_lbl.pack()
        set_win_style(self.tree_win, click_through=False)
        self.tree_lbl.bind('<Button-1>', self.on_tree_drag_start)
        self.tree_lbl.bind('<B1-Motion>', self.on_tree_drag_move)
        self.tree_lbl.bind('<ButtonRelease-1>', self.on_tree_drag_end)
        self._drag_x = self._drag_y = 0

        self.tree_frames, self.tree_delays, self.tree_idx, self.last_tree_time = [], [], 0, 0.0
        self.flakes, self.bulbs, self.garland_phase, self.last_garland_time = [], [], 0, 0.0
        self.fw_active, self.fw_start, self.rockets, self.particles, self.triggered_year = False, 0.0, [], [], None

        self.star_test_active = False
        self.star_sparkles = []
        self.xmas_period_id = None
        self.xmas_hourly_mode = False
        self.xmas_period_start = 0.0
        self.xmas_last_play = 0.0
        self.xmas_play_idx = 0

        self.build_ui()
        self.reload_assets()
        self.setup_tray()
        self.create_shortcuts(False)
        self.root.protocol('WM_DELETE_WINDOW', self.hide_window)
        self.animate()

    def on_tree_drag_start(self, e): self._drag_x, self._drag_y = e.x, e.y
    def on_tree_drag_move(self, e):
        self.tree_win.geometry(f'+{self.tree_win.winfo_x() + e.x - self._drag_x}+{self.tree_win.winfo_y() + e.y - self._drag_y}')
    def on_tree_drag_end(self, e):
        self.cfg['tree_x'], self.cfg['tree_y'] = self.tree_win.winfo_x(), self.tree_win.winfo_y()
        save_config(self.cfg)
        set_autostart(self.var_autostart.get())

    def build_ui(self):
        self.var_master = tk.BooleanVar(value=self.cfg['master'])
        self.var_tree = tk.BooleanVar(value=self.cfg['tree'])
        self.var_garland = tk.BooleanVar(value=self.cfg['garland'])
        self.var_snow = tk.BooleanVar(value=self.cfg['snow'])
        self.var_fw = tk.BooleanVar(value=self.cfg['fireworks'])
        self.var_star = tk.BooleanVar(value=self.cfg.get('christmas_star', True))

        self._chk('Вкл / Выкл всё', self.var_master, bold=True)
        tk.Frame(self.root, height=1, bg='#4c566a').pack(fill='x', padx=18, pady=4)
        self._chk('Ёлочка (можно двигать мышкой)', self.var_tree)
        self._chk('Гирлянда', self.var_garland)
        self._chk('Снег', self.var_snow)
        self._chk('Салют в 00:00 (01.01)', self.var_fw)
        self._chk('Вифлеемская звезда (25.12 / 06-07.01)', self.var_star)

        bf = tk.Frame(self.root, bg='#26292e'); bf.pack(fill='x', padx=18, pady=4)
        tk.Button(bf, text='🎆 Запустить салют', bg='#3b4252', fg='#ffd166', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.start_fireworks).pack(side='left', fill='x', expand=True, padx=(0, 4))
        tk.Button(bf, text='⏹ Стоп', bg='#3b4252', fg='#ff6b6b', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.stop_all_shows).pack(side='right', padx=(4, 0))

        sf = tk.Frame(self.root, bg='#26292e'); sf.pack(fill='x', padx=18, pady=(0, 4))
        tk.Button(sf, text='🌟 Запустить Вифлеемскую звезду', bg='#3b4252', fg='#ffe082', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.start_star_test).pack(side='left', fill='x', expand=True, padx=(0, 4))
        tk.Button(sf, text='⏹ Стоп', bg='#3b4252', fg='#ff6b6b', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.stop_star_test).pack(side='right', padx=(4, 0))

        tk.Button(self.root, text='Ярлык в меню Пуск и на Рабочий стол', bg='#2e3440', fg='#88c0d0', font=('Segoe UI', 9, 'bold'), relief='flat', pady=4, command=lambda: self.create_shortcuts(True)).pack(fill='x', padx=18, pady=(0, 4))

        tk.Frame(self.root, height=1, bg='#4c566a').pack(fill='x', padx=18, pady=4)
        tk.Label(self.root, text='Настройки', bg='#26292e', fg='#eceff4', font=('Segoe UI', 11, 'bold'), anchor='w').pack(fill='x', padx=18, pady=2)
        self.var_autostart = tk.BooleanVar(value=get_autostart())
        self._chk('Запускать вместе с Windows', self.var_autostart)

        self.music_map = {
            'Дискотека Авария - Новогодняя': 'avariya',
            'ABBA - Happy New Year': 'abba',
            'Бой курантов': 'chimes',
            'Щедрик (Українська)': 'shchedryk_ua',
            'Carol of the Bells (English)': 'carol_en'
        }
        mf = tk.Frame(self.root, bg='#26292e'); mf.pack(fill='x', padx=14); mf.columnconfigure(0, weight=1)
        self.var_music = self._opt_grid(mf, 0, 0, 'Мелодия праздника', list(self.music_map.keys()), {v:k for k,v in self.music_map.items()}.get(self.cfg['fireworks_music'], 'Дискотека Авария - Новогодняя'))
        gf = tk.Frame(self.root, bg='#26292e'); gf.pack(fill='x', padx=14, pady=2)
        gf.columnconfigure(0, weight=1, uniform='c'); gf.columnconfigure(1, weight=1, uniform='c')
        self.var_tree_name = self._opt_grid(gf, 0, 0, 'Выбор ёлочки', list(self.trees.keys()) or ['Ёлочка 1'], self.cfg['tree_name'])
        self.scale_map = {'Мини (25%)': 25, 'Маленькая (50%)': 50, 'Компактная (75%)': 75, 'Стандартная (100%)': 100, 'Крупная (125%)': 125, 'Огромная (150%)': 150}
        self.var_scale = self._opt_grid(gf, 0, 1, 'Размер ёлочки', list(self.scale_map.keys()), {v:k for k,v in self.scale_map.items()}.get(self.cfg['tree_scale'], 'Стандартная (100%)'))
        self.snow_map = {'Лёгкий (20)': 20, 'Средний (50)': 50, 'Снегопад (85)': 85, 'Метель (160)': 160}
        self.var_snow_cnt = self._opt_grid(gf, 1, 0, 'Снег', list(self.snow_map.keys()), {v:k for k,v in self.snow_map.items()}.get(self.cfg['snow_count'], 'Средний (50)'))
        self.gspeed_map = {'X1 (Обычная)': 1, 'X2 (Быстрая)': 2, 'X3 (Быстрая+)': 3}
        self.var_gspeed = self._opt_grid(gf, 1, 1, 'Скорость мигания', list(self.gspeed_map.keys()), {v:k for k,v in self.gspeed_map.items()}.get(self.cfg['garland_speed'], 'X1 (Обычная)'))
        self.gmode_map = {'Сверху экрана': 'top', 'По периметру': 'perimeter'}
        self.var_gmode = self._opt_grid(gf, 2, 0, 'Гирлянда (место)', list(self.gmode_map.keys()), {v:k for k,v in self.gmode_map.items()}.get(self.cfg['garland_mode'], 'Сверху экрана'))
        self.gstyle_map = {'Шишки / лампы': 'bulbs', 'Шарики': 'balls'}
        self.var_gstyle = self._opt_grid(gf, 2, 1, 'Гирлянда (вид)', list(self.gstyle_map.keys()), {v:k for k,v in self.gstyle_map.items()}.get(self.cfg['garland_style'], 'Шишки / лампы'))
    def _chk(self, text, var, bold=False):
        tk.Checkbutton(self.root, text=text, variable=var, bg='#26292e', fg='#eceff4', selectcolor='#3b4252', activebackground='#26292e', activeforeground='#eceff4', font=('Segoe UI', 11 if bold else 10, 'bold' if bold else 'normal'), anchor='w', command=self.on_ui_change).pack(fill='x', padx=18, pady=1)

    def _opt_grid(self, parent, row, col, lbl, vals, cur):
        cell = tk.Frame(parent, bg='#26292e')
        cell.grid(row=row, column=col, sticky='ew', padx=4, pady=2)
        tk.Label(cell, text=lbl, bg='#26292e', fg='#b0b7c3', font=('Segoe UI', 9), anchor='w').pack(fill='x')
        var = tk.StringVar(value=cur if cur in vals else (vals[0] if vals else ''))
        om = tk.OptionMenu(cell, var, *vals, command=lambda _: self.on_ui_change())
        om.config(bg='#3b4252', fg='#ffffff', activebackground='#4c566a', activeforeground='#ffffff', highlightthickness=0, relief='flat', anchor='w', font=('Segoe UI', 9))
        om['menu'].config(bg='#2e3238', fg='#ffffff', activebackground='#5e81ac', activeforeground='#ffffff', font=('Segoe UI', 9))
        om.pack(fill='x')
        return var

    def create_shortcuts(self, notify=False):
        try:
            exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
            work_dir = os.path.dirname(exe_path)
            start_menu = os.path.join(os.environ.get('APPDATA', ''), 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Новогодняя магия.lnk')
            desktop = os.path.join(os.environ.get('USERPROFILE', os.path.expanduser('~')), 'Desktop', 'Новогодняя магия.lnk')
            targets = [start_menu, desktop] if notify else [start_menu]
            vbs_path = os.path.join(os.environ.get('TEMP', '.'), 'nym_shortcut.vbs')
            lines = ['Set ws = CreateObject("WScript.Shell")']
            for p in targets:
                lines.append(f'Set s = ws.CreateShortcut("{p}")')
                lines.append(f's.TargetPath = "{exe_path}"')
                lines.append(f's.WorkingDirectory = "{work_dir}"')
                lines.append(f's.IconLocation = "{exe_path},0"')
                lines.append('s.Save')
            with open(vbs_path, 'w', encoding='cp1251', errors='replace') as vf:
                vf.write(chr(10).join(lines))
            subprocess.run(['wscript.exe', '//nologo', vbs_path], check=False)
            if notify:
                messagebox.showinfo('Новогодняя магия', 'Ярлык добавлен в меню Пуск и на Рабочий стол!')
        except Exception as e:
            if notify:
                messagebox.showerror('Ошибка', str(e))

    def on_ui_change(self):
        self.cfg.update({
            'master': self.var_master.get(),
            'tree': self.var_tree.get(),
            'garland': self.var_garland.get(),
            'snow': self.var_snow.get(),
            'fireworks': self.var_fw.get(),
            'christmas_star': self.var_star.get(),
            'fireworks_music': self.music_map.get(self.var_music.get(), 'avariya'),
            'tree_name': self.var_tree_name.get(),
            'tree_scale': self.scale_map.get(self.var_scale.get(), 100),
            'snow_count': self.snow_map.get(self.var_snow_cnt.get(), 50),
            'garland_mode': self.gmode_map.get(self.var_gmode.get(), 'top'),
            'garland_style': self.gstyle_map.get(self.var_gstyle.get(), 'bulbs'),
            'garland_speed': self.gspeed_map.get(self.var_gspeed.get(), 1)
        })
        save_config(self.cfg)
        set_autostart(self.var_autostart.get())
        if not self.cfg['master']:
            self.stop_all_shows()
        self.reload_assets()

    def reload_assets(self):
        self.tree_frames, self.tree_delays = [], []
        tpath = self.trees.get(self.cfg['tree_name'])
        if tpath and os.path.exists(tpath):
            im = Image.open(tpath)
            sc = self.cfg['tree_scale'] / 100.0
            for frame in ImageSequence.Iterator(im):
                fr = frame.convert('RGBA')
                nw, nh = max(20, int(fr.width * sc)), max(20, int(fr.height * sc))
                fr = fr.resize((nw, nh), Image.Resampling.LANCZOS)
                self.tree_frames.append(ImageTk.PhotoImage(fr))
                self.tree_delays.append(max(0.04, frame.info.get('duration', 100) / 1000.0))
        self.tree_idx = 0
        if self.tree_frames:
            w0, h0 = self.tree_frames[0].width(), self.tree_frames[0].height()
            tx = self.cfg['tree_x'] if self.cfg.get('tree_x', -1) >= 0 else (self.W - w0 - 20)
            ty = self.cfg['tree_y'] if self.cfg.get('tree_y', -1) >= 0 else (self.H - h0 - 55)
            self.tree_win.geometry(f'{w0}x{h0}+{tx}+{ty}')
            self.tree_lbl.config(image=self.tree_frames[0])

        self.flakes = [{'x': random.uniform(0, self.W), 'y': random.uniform(0, self.H), 'r': random.uniform(2, 4), 'vy': random.uniform(1.5, 3.5), 'phase': random.uniform(0, 6.28), 'amp': random.uniform(0.5, 1.5)} for _ in range(self.cfg['snow_count'])]

        self.bulbs = []
        step = 38
        for i, x in enumerate(range(18, self.W - 18, step)):
            sag = 12 if i % 2 == 1 else 4
            self.bulbs.append((x, 14 + sag, 'top'))
        if self.cfg['garland_mode'] == 'perimeter':
            for i, y in enumerate(range(48, self.H - 48, step)):
                sag = 10 if i % 2 == 1 else 3
                self.bulbs.append((14 + sag, y, 'left'))
                self.bulbs.append((self.W - 14 - sag, y, 'right'))

    def play_shchedryk_next(self):
        mdir = resource_path(os.path.join('assets', 'music'))
        tracks = [t for t in (os.path.join(mdir, 'shchedryk_ua.mp3'), os.path.join(mdir, 'carol_of_the_bells.mp3')) if os.path.exists(t)]
        if not tracks:
            return
        tfile = tracks[self.xmas_play_idx % len(tracks)]
        self.xmas_play_idx += 1
        wake_windows_screen()
        self.mci('stop nym_xmas', None, 0, 0)
        self.mci('close nym_xmas', None, 0, 0)
        self.mci(f'open "{tfile}" alias nym_xmas', None, 0, 0)
        self.mci('play nym_xmas', None, 0, 0)

    def start_star_test(self):
        self.star_test_active = True
        self.play_shchedryk_next()

    def stop_star_test(self):
        self.star_test_active = False
        self.xmas_hourly_mode = False
        self.mci('stop nym_xmas', None, 0, 0)
        self.mci('close nym_xmas', None, 0, 0)

    def start_fireworks(self):
        self.stop_fireworks()
        wake_windows_screen()
        self.fw_active, self.fw_start, self.rockets, self.particles = True, time.time(), [], []
        choice = self.cfg.get('fireworks_music', 'avariya')
        mdir = resource_path(os.path.join('assets', 'music'))
        tmap = {
            'avariya': 'avariya.mp3',
            'abba': 'abba.mp3',
            'chimes': 'kuranty.m4a',
            'shchedryk_ua': 'shchedryk_ua.mp3',
            'carol_en': 'carol_of_the_bells.mp3'
        }
        tfile = os.path.join(mdir, tmap.get(choice, 'avariya.mp3'))
        sfile = os.path.join(mdir, 'fireworks_sfx.mp3')
        if os.path.exists(tfile):
            self.mci(f'open "{tfile}" alias nym_music', None, 0, 0); self.mci('play nym_music', None, 0, 0)
        if os.path.exists(sfile):
            self.mci(f'open "{sfile}" alias nym_sfx', None, 0, 0); self.mci('setaudio nym_sfx volume to 550', None, 0, 0); self.mci('play nym_sfx repeat', None, 0, 0)

    def stop_fireworks(self):
        self.fw_active, self.rockets, self.particles = False, [], []
        for al in ('nym_music', 'nym_sfx'):
            self.mci(f'stop {al}', None, 0, 0)
            self.mci(f'close {al}', None, 0, 0)

    def stop_all_shows(self):
        self.stop_fireworks()
        self.stop_star_test()

    def spawn_rocket(self):
        pal = random.choice([['#00e5ff', '#2979ff', '#80d8ff'], ['#ff1744', '#ff9100', '#ffd740'], ['#d500f9', '#ff4081', '#ea80fc'], ['#00e676', '#ffea00', '#1de9b6']])
        self.rockets.append({'x': random.uniform(self.W * 0.12, self.W * 0.88), 'y': self.H + 10, 'vx': random.uniform(-2.0, 2.0), 'vy': random.uniform(-19.5, -14.5) * (self.H / 768.0), 'target_y': random.uniform(self.H * 0.14, self.H * 0.48), 'pal': pal})

    def explode(self, x, y, pal):
        for i in range(48):
            ang = 2 * math.pi * i / 48 + random.uniform(-0.04, 0.04)
            spd = random.uniform(3.0, 10.5) * (self.H / 768.0)
            self.particles.append({'x': x, 'y': y, 'hist': [(x, y)], 'vx': math.cos(ang) * spd, 'vy': math.sin(ang) * spd, 'color': random.choice(pal), 'life': random.randint(26, 40)})
    def get_christmas_period(self, now_dt):
        if now_dt.month == 12 and now_dt.day == 25:
            return f'{now_dt.year}-12-25'
        if now_dt.month == 1 and now_dt.day in (6, 7):
            return f'{now_dt.year}-01-06_07'
        return None

    def draw_bethlehem_star(self, now):
        sx = self.W * 0.84
        sy = max(145.0, self.H * 0.17)
        base_r = max(55.0, min(self.W, self.H) * 0.065)
        pulse = 0.88 + 0.12 * math.sin(now * 2.2)
        shimmer = 0.85 + 0.15 * math.cos(now * 3.8)

        for mult, col in [(2.1 * pulse, '#3d2c08'), (1.55 * pulse, '#6e5010'), (1.15 * pulse, '#b5891c')]:
            r_h = base_r * mult
            self.canvas.create_oval(sx - r_h, sy - r_h, sx + r_h, sy + r_h, fill=col, outline='')

        r_right = base_r * 1.65 * shimmer
        r_left = base_r * 1.65 * shimmer
        r_up = base_r * 1.55 * pulse
        r_down = base_r * 2.35 * pulse
        w_ray = base_r * 0.11
        self.canvas.create_polygon(sx, sy - w_ray, sx + r_right, sy, sx, sy + w_ray, sx - r_left, sy, fill='#ffe57f', outline='')
        self.canvas.create_polygon(sx - w_ray, sy, sx, sy - r_up, sx + w_ray, sy, sx, sy + r_down, fill='#fff1a8', outline='')

        diag_pts = []
        for i in range(8):
            r = (base_r * 1.05 * shimmer) if i % 2 == 0 else (base_r * 0.16)
            ang = math.pi / 4 + (math.pi * i / 4)
            diag_pts.extend([sx + math.cos(ang) * r, sy + math.sin(ang) * r])
        self.canvas.create_polygon(*diag_pts, fill='#ffd54f', outline='')

        star_pts = []
        for i in range(16):
            r = (base_r * pulse) if i % 2 == 0 else (base_r * 0.28)
            ang = math.pi * i / 8
            star_pts.extend([sx + math.cos(ang) * r, sy + math.sin(ang) * r])
        self.canvas.create_polygon(*star_pts, fill='#ffeb85', outline='#fff9c4', width=1)

        r_core = base_r * 0.26
        self.canvas.create_oval(sx - r_core, sy - r_core, sx + r_core, sy + r_core, fill='#ffffff', outline='')

        if random.random() < 0.25 and len(self.star_sparkles) < 16:
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(12, base_r * 1.4)
            self.star_sparkles.append({
                'x': sx + math.cos(ang) * dist,
                'y': sy + math.sin(ang) * dist,
                'vx': math.cos(ang) * random.uniform(0.2, 0.6),
                'vy': math.sin(ang) * random.uniform(0.2, 0.6) + 0.15,
                'life': random.randint(18, 32)
            })
        for sp in self.star_sparkles[:]:
            sp['x'] += sp['vx']
            sp['y'] += sp['vy']
            sp['life'] -= 1
            col = '#ffffff' if sp['life'] > 16 else '#ffd54f'
            self.canvas.create_oval(sp['x'] - 2, sp['y'] - 2, sp['x'] + 2, sp['y'] + 2, fill=col, outline='')
            if sp['life'] <= 0:
                self.star_sparkles.remove(sp)
    def animate(self):
        now_dt = datetime.datetime.now()
        now = time.time()

        if self.cfg['master'] and self.cfg['fireworks'] and now_dt.month == 1 and now_dt.day == 1 and now_dt.hour == 0 and now_dt.minute == 0 and now_dt.second < 10:
            if self.triggered_year != now_dt.year:
                self.triggered_year = now_dt.year
                self.start_fireworks()

        star_sched_active = False
        if self.cfg['master'] and self.cfg.get('christmas_star', True):
            period = self.get_christmas_period(now_dt)
            if period is not None:
                star_sched_active = True
                if self.xmas_period_id != period:
                    self.xmas_period_id = period
                    is_midnight = (
                        (now_dt.month == 12 and now_dt.day == 25 and now_dt.hour == 0 and now_dt.minute == 0 and now_dt.second < 15) or
                        (now_dt.month == 1 and now_dt.day == 6 and now_dt.hour == 0 and now_dt.minute == 0 and now_dt.second < 15)
                    )
                    self.xmas_hourly_mode = is_midnight
                    self.xmas_period_start = now
                    self.xmas_last_play = now
                    self.play_shchedryk_next()
                if self.xmas_hourly_mode:
                    if now - self.xmas_period_start <= 3600.0:
                        if now - self.xmas_last_play >= 600.0:
                            self.xmas_last_play = now
                            self.play_shchedryk_next()
                    else:
                        self.xmas_hourly_mode = False
            else:
                self.xmas_period_id = None
                self.xmas_hourly_mode = False
        else:
            self.xmas_period_id = None
            self.xmas_hourly_mode = False

        self.canvas.delete('all')

        if self.cfg['master'] and self.cfg['tree'] and self.tree_frames:
            self.tree_win.deiconify()
            if now - self.last_tree_time >= self.tree_delays[self.tree_idx]:
                self.tree_idx = (self.tree_idx + 1) % len(self.tree_frames); self.last_tree_time = now
                self.tree_lbl.config(image=self.tree_frames[self.tree_idx])
        else:
            self.tree_win.withdraw()

        if self.cfg['master']:
            if self.cfg['garland'] and self.bulbs:
                spd_delay = {1: 0.45, 2: 0.22, 3: 0.11}.get(self.cfg['garland_speed'], 0.45)
                if now - self.last_garland_time >= spd_delay: self.garland_phase = (self.garland_phase + 1) % 4; self.last_garland_time = now
                colors = ['#ff2a2a', '#ffbe0b', '#00e676', '#00b4d8', '#b5179e', '#ff6d00']
                is_balls = (self.cfg['garland_style'] == 'balls')
                for idx, (bx, by, side) in enumerate(self.bulbs):
                    if idx > 0 and self.bulbs[idx-1][2] == side:
                        px, py, _ = self.bulbs[idx-1]
                        self.canvas.create_line(px, py - 6, bx, by - 6, fill='#1b4332', width=2, smooth=True)
                    c = colors[(idx + self.garland_phase) % len(colors)]
                    if is_balls:
                        self.canvas.create_rectangle(bx - 3, by - 12, bx + 3, by - 8, fill='#d4af37', outline='')
                        self.canvas.create_oval(bx - 10, by - 8, bx + 10, by + 12, fill=c, outline='#ffffff', width=1)
                        self.canvas.create_oval(bx - 6, by - 5, bx - 2, by - 1, fill='#ffffff', outline='')
                    else:
                        self.canvas.create_rectangle(bx - 3, by - 12, bx + 3, by - 7, fill='#2b2d42', outline='')
                        self.canvas.create_oval(bx - 7, by - 7, bx + 7, by + 1, fill=c, outline='#111111', width=1)
                        self.canvas.create_oval(bx - 8, by - 1, bx + 8, by + 8, fill=c, outline='#111111', width=1)
                        self.canvas.create_oval(bx - 6, by + 6, bx + 6, by + 15, fill=c, outline='#111111', width=1)

            if star_sched_active or self.star_test_active:
                self.draw_bethlehem_star(now)

            if self.cfg['snow']:
                for fl in self.flakes:
                    fl['y'] += fl['vy']; fl['phase'] += 0.04; fl['x'] += math.sin(fl['phase']) * fl['amp']
                    if fl['y'] > self.H: fl['y'], fl['x'] = -5, random.uniform(0, self.W)
                    rr = fl['r']; self.canvas.create_oval(fl['x'] - rr, fl['y'] - rr, fl['x'] + rr, fl['y'] + rr, fill='#ffffff', outline='')

            if self.fw_active:
                buf = ctypes.create_unicode_buffer(64); self.mci('status nym_music mode', buf, 64, 0); music_playing = (buf.value == 'playing')
                if not music_playing and (now - self.fw_start) > 45.0 and not self.rockets and not self.particles:
                    self.stop_fireworks()
                else:
                    gyear = now_dt.year + 1 if now_dt.month == 12 else now_dt.year
                    gtext = f'С Новым {gyear} Годом!'
                    self.canvas.create_text(self.W // 2 + 3, int(self.H * 0.19) + 3, text=gtext, font=('Segoe UI', max(32, int(self.W * 0.036)), 'bold'), fill='#111111')
                    self.canvas.create_text(self.W // 2, int(self.H * 0.19), text=gtext, font=('Segoe UI', max(32, int(self.W * 0.036)), 'bold'), fill='#ffeb8c')
                    if (music_playing or (now - self.fw_start) <= 42.0) and random.random() < 0.12 and len(self.rockets) < 5: self.spawn_rocket()
                    for r in self.rockets[:]:
                        r['x'] += r['vx']; r['y'] += r['vy']; r['vy'] += 0.28
                        self.canvas.create_oval(r['x'] - 3, r['y'] - 3, r['x'] + 3, r['y'] + 3, fill=r['pal'][0], outline='')
                        if r['y'] <= r['target_y'] or r['vy'] >= -1.0: self.explode(r['x'], r['y'], r['pal']); self.rockets.remove(r)
                    for p in self.particles[:]:
                        p['hist'].append((p['x'], p['y']))
                        if len(p['hist']) > 6: p['hist'].pop(0)
                        p['x'] += p['vx']; p['y'] += p['vy']; p['vx'] *= 0.95; p['vy'] = p['vy'] * 0.95 + 0.15; p['life'] -= 1
                        if len(p['hist']) >= 2:
                            coords = [c for pt in p['hist'] for c in pt]
                            self.canvas.create_line(*coords, fill=p['color'], width=3, smooth=True)
                        self.canvas.create_oval(p['x'] - 2, p['y'] - 2, p['x'] + 2, p['y'] + 2, fill=p['color'], outline='')
                        if p['life'] <= 0: self.particles.remove(p)

        self.root.after(40, self.animate)

    def hide_window(self): self.root.withdraw()
    def show_window(self): self.root.deiconify(); self.root.lift()
    def quit_app(self):
        self.stop_all_shows()
        if hasattr(self, 'tray'): self.tray.stop()
        self.root.quit()

    def setup_tray(self):
        try:
            from pystray._win32 import Icon as WinIcon
            icon_cls = WinIcon
        except Exception:
            icon_cls = pystray.Icon
        icon_p = resource_path(os.path.join('assets', 'icon.png'))
        img = Image.open(icon_p).convert('RGBA').resize((64, 64)) if os.path.exists(icon_p) else Image.new('RGBA', (64, 64), (46, 125, 50, 255))
        menu = pystray.Menu(
            pystray.MenuItem('Открыть настройки', lambda: self.root.after(0, self.show_window), default=True),
            pystray.MenuItem('🎆 Запустить салют', lambda: self.root.after(0, self.start_fireworks)),
            pystray.MenuItem('🌟 Запустить Вифлеемскую звезду', lambda: self.root.after(0, self.start_star_test)),
            pystray.MenuItem('⏹ Остановить салют / звезду', lambda: self.root.after(0, self.stop_all_shows)),
            pystray.MenuItem('Выход', lambda: self.root.after(0, self.quit_app))
        )
        self.tray = icon_cls('NewYearMagic', img, 'Новогодняя магия', menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

if __name__ == '__main__':
    app = NewYearApp()
    app.root.mainloop()
