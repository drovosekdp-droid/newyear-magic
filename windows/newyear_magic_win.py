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
    'fireworks': True, 'fireworks_music': 'avariya',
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
        self.root.geometry(f'365x545+{sw - 365}+12')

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

        self._chk('Вкл / Выкл всё', self.var_master, bold=True)
        tk.Frame(self.root, height=1, bg='#4c566a').pack(fill='x', padx=18, pady=5)
        self._chk('Ёлочка (можно двигать мышкой)', self.var_tree)
        self._chk('Гирлянда', self.var_garland)
        self._chk('Снег', self.var_snow)
        self._chk('Салют в 00:00 (01.01)', self.var_fw)

        bf = tk.Frame(self.root, bg='#26292e'); bf.pack(fill='x', padx=18, pady=5)
        tk.Button(bf, text='Запустить салют', bg='#3b4252', fg='#ffd166', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.start_fireworks).pack(side='left', fill='x', expand=True, padx=(0, 4))
        tk.Button(bf, text='Стоп', bg='#3b4252', fg='#ff6b6b', font=('Segoe UI', 10, 'bold'), relief='flat', pady=5, command=self.stop_fireworks).pack(side='right', padx=(4, 0))

        tk.Button(self.root, text='Ярлык в меню Пуск и на Рабочий стол', bg='#2e3440', fg='#88c0d0', font=('Segoe UI', 9, 'bold'), relief='flat', pady=4, command=lambda: self.create_shortcuts(True)).pack(fill='x', padx=18, pady=(0, 4))

        tk.Frame(self.root, height=1, bg='#4c566a').pack(fill='x', padx=18, pady=4)
        tk.Label(self.root, text='Настройки', bg='#26292e', fg='#eceff4', font=('Segoe UI', 11, 'bold'), anchor='w').pack(fill='x', padx=18, pady=2)
        self.var_autostart = tk.BooleanVar(value=get_autostart())
        self._chk('Запускать вместе с Windows', self.var_autostart)

        self.music_map = {'Дискотека Авария - Новогодняя': 'avariya', 'ABBA - Happy New Year': 'abba', 'Бой курантов': 'chimes'}
        mf = tk.Frame(self.root, bg='#26292e'); mf.pack(fill='x', padx=14); mf.columnconfigure(0, weight=1)
        self.var_music = self._opt_grid(mf, 0, 0, 'Мелодия салюта', list(self.music_map.keys()), {v:k for k,v in self.music_map.items()}.get(self.cfg['fireworks_music'], 'Дискотека Авария - Новогодняя'))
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
        tk.Checkbutton(self.root, text=text, variable=var, bg='#26292e', fg='#eceff4', selectcolor='#3b4252', activebackground='#26292e', activeforeground='#eceff4', font=('Segoe UI', 11 if bold else 10, 'bold' if bold else 'normal'), anchor='w', command=self.on_ui_change).pack(fill='x', padx=18, pady=2)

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
        self.music_map = {'Дискотека Авария - Новогодняя': 'avariya', 'ABBA - Happy New Year': 'abba', 'Бой курантов': 'chimes'}
        mf = tk.Frame(self.root, bg='#26292e'); mf.pack(fill='x', padx=14); mf.columnconfigure(0, weight=1)
        self.var_music = self._opt_grid(mf, 0, 0, 'Мелодия салюта', list(self.music_map.keys()), {v:k for k,v in self.music_map.items()}.get(self.cfg['fireworks_music'], 'Дискотека Авария - Новогодняя'))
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

