# 🎄 Новорічна Магія / New Year Magic (`newyear-magic`)

![Version](https://img.shields.io/badge/version-1.6-brightgreen)
![Platform](https://img.shields.io/badge/platform-Linux%20(Debian%20%7C%20Ubuntu%20%7C%20Mint)-blue)
![Python](https://img.shields.io/badge/python-3.x-yellow)
![GTK](https://img.shields.io/badge/GTK-3.0-orange)

**Мова / Language / Язык:** [🇺🇦 Українська](#-українська) | [🇬🇧 English](#-english) | [🇷🇺 Русский](#-русский)

---

## 📸 Скріншоти / Screenshots / Скриншоты

| Робочий стіл / Desktop / Рабочий стол | Повноекранне відео / Fullscreen Video / Полноэкранное видео |
| :---: | :---: |
| <img width="2558" height="1360" alt="fullscreen" src="https://github.com/user-attachments/assets/3b859b60-c2ef-4a4e-ac15-445443d326b1" /> | <img width="2560" height="1440" alt="desktop" src="https://github.com/user-attachments/assets/7c8da1ce-d63b-410d-ab8a-83d9a57b4b9f" /> |

---

## 🇺🇦 Українська

Легкий десктопний застосунок-оверлей для Linux (Linux Mint / Ubuntu / Debian), оформлений у вигляді `.deb`-пакета. Програма накладає святкову анімацію поверх усіх відкритих вікон та повноекранного відео, не заважаючи повсякденній роботі.

### ✨ Можливості
* **Перетягувана ялинка (`newyear-tree`).** Анімована GIF-ялинка на прозорому фоні. Її можна вільно перетягувати мишею у будь-яке місце екрана — програма автоматично зберігає координати у файл `~/.newyear_tree_pos.json` та відновлює їх під час наступного запуску.
* **Ретро-гірлянда (`newyear-garland`).** Векторна гірлянда на базі бібліотеки Cairo вздовж верхнього краю екрана. Має провислий дріт, цоколі та 6 кольорів лампочок із м'яким радіальним світінням. Автоматично чергує 2 режими мерехтіння.
* **Легкий снігопад (`newyear-snow`).** 85 сніжинок різного розміру, прозорості та швидкості падіння з плавним синусоїдальним похитуванням.
* **Прозорість для кліків (Click-through).** Завдяки X11 (`libXfixes`) сніг та гірлянда не перехоплюють натискання миші — усі вікна, кнопки та ярлики під ними залишаються повністю клікабельними.
* **Робота поверх повноекранного відео.** Скрипт автоматично вимикає перенаправлення повноекранних вікон у віконному менеджері Muffin, щоб ефекти не зникали під час перегляду фільмів чи YouTube на весь екран.

### 🛠 Встановлення

#### Варіант 1: Встановлення готового `.deb`-пакета
Завантажте файл `newyear-magic_1.6_all.deb` зі сторінки [Releases](../../releases) та виконайте в терміналі (усі залежності `python3`, `python3-gi`, `gir1.2-gtk-3.0` підтягнуться автоматично):

```bash
sudo apt install ./newyear-magic_1.6_all.deb
```

#### Варіант 2: Збірка пакета з вихідного коду
```bash
git clone https://github.com/drovosekdp-droid/newyear-magic.git
cd newyear-magic
chmod +x build.sh
./build.sh
sudo apt install ./newyear-magic_1.6_all.deb
```

### 🚀 Використання та видалення
* **Увімкнути / Вимкнути:** знайдіть у головному меню системи ярлик **«Новорічна Магія»** (*Стандартні / Utilities*) або виконайте в терміналі `newyear-toggle`. Повторний запуск вимикає всі ефекти.
* **Видалення:**
  ```bash
  sudo apt remove newyear-magic
  ```

---

## 🇬🇧 English

A lightweight desktop overlay application for Linux (Linux Mint / Ubuntu / Debian), packaged as a `.deb` file. It renders festive holiday effects on top of all open windows and fullscreen videos without interfering with your workflow.

### ✨ Features
* **Draggable Christmas Tree (`newyear-tree`).** An animated transparent GIF tree that you can drag anywhere on your screen. Its position is automatically saved to `~/.newyear_tree_pos.json` and restored on the next launch.
* **Retro Garland (`newyear-garland`).** A vector string of lights drawn with Cairo along the top edge of the monitor. Features a sagging wire, bulb sockets, and 6 colors with a soft radial glow, automatically switching between 2 blinking modes.
* **Gentle Snowfall (`newyear-snow`).** Renders 85 snowflakes of varying sizes, opacity, and falling speeds with smooth sinusoidal swaying.
* **Click-Through Overlay.** Using X11 (`libXfixes`), the snow and garland windows ignore mouse input, allowing you to click desktop icons, browser tabs, and video player controls right through the animation.
* **Fullscreen Video Support.** Automatically disables fullscreen window unredirection in the Muffin window manager so the holiday effects stay visible while watching movies or YouTube in fullscreen.

### 🛠 Installation

#### Option 1: Install the pre-built `.deb` package
Download `newyear-magic_1.6_all.deb` from the [Releases](../../releases) page and run (all dependencies `python3`, `python3-gi`, and `gir1.2-gtk-3.0` will be installed automatically):

```bash
sudo apt install ./newyear-magic_1.6_all.deb
```

#### Option 2: Build from source
```bash
git clone https://github.com/drovosekdp-droid/newyear-magic.git
cd newyear-magic
chmod +x build.sh
./build.sh
sudo apt install ./newyear-magic_1.6_all.deb
```

### 🚀 Usage & Uninstallation
* **Toggle On / Off:** Launch **«Новорічна Магія»** from your Application Menu (*Utilities*) or run `newyear-toggle` in the terminal. Running it again turns all effects off.
* **Uninstall:**
  ```bash
  sudo apt remove newyear-magic
  ```

---

## 🇷🇺 Русский

Лёгкое десктопное приложение-оверлей для Linux (Linux Mint / Ubuntu / Debian), оформленное в виде `.deb`-пакета. Программа накладывает праздничную анимацию поверх всех открытых окон и полноэкранного видео, не мешая повседневной работе.

### ✨ Возможности
* **Перетаскиваемая ёлочка (`newyear-tree`).** Анимированная GIF-ёлка на прозрачном фоне. Её можно свободно перетаскивать мышью в любое место экрана — программа автоматически сохраняет координаты в файл `~/.newyear_tree_pos.json` и восстанавливает их при следующем запуске.
* **Ретро-гирлянда (`newyear-garland`).** Векторная гирлянда на базе библиотеки Cairo вдоль верхнего края экрана. Имеет провисающий провод, цоколи и 6 цветов лампочек с мягким радиальным свечением. Автоматически чередует 2 режима мерцания.
* **Лёгкий снегопад (`newyear-snow`).** Отрисовывает 85 снежинок разного размера, прозрачности и скорости падения с плавным синусоидальным покачиванием.
* **Прозрачность для кликов (Click-through).** Благодаря X11 (`libXfixes`) снег и гирлянда не перехватывают нажатия мыши — все окна, кнопки и ярлыки под ними остаются полностью кликабельными.
* **Работа поверх полноэкранного видео.** Скрипт автоматически отключает перенаправление полноэкранных окон в оконном менеджере Muffin, чтобы эффекты не пропадали при просмотре фильмов или YouTube на весь экран.

### 🛠 Установка

#### Вариант 1: Установка готового `.deb`-пакета
Скачайте файл `newyear-magic_1.6_all.deb` со страницы [Releases](../../releases) и выполните в терминале (все зависимости `python3`, `python3-gi`, `gir1.2-gtk-3.0` подтянутся автоматически):

```bash
sudo apt install ./newyear-magic_1.6_all.deb
```

#### Вариант 2: Сборка пакета из исходного кода
```bash
git clone https://github.com/drovosekdp-droid/newyear-magic.git
cd newyear-magic
chmod +x build.sh
./build.sh
sudo apt install ./newyear-magic_1.6_all.deb
```

### 🚀 Использование и удаление
* **Включить / Выключить:** найдите в главном меню системы ярлык **«Новорічна Магія»** (*Стандартные / Utilities*) или выполните в терминале `newyear-toggle`. Повторный запуск выключает все эффекты.
* **Удаление:**
  ```bash
  sudo apt remove newyear-magic
  ```
