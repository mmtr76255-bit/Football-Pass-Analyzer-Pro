# -*- coding: utf-8 -*-
import os, sys, subprocess, sqlite3, tkinter as tk, tkinter.font as tkfont, base64, csv, re, json, ctypes, platform, time, shutil, threading
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime, date
from math import cos, sin, pi
APP_DIR=os.path.join(os.path.expanduser("~"),"FootballPassAnalyzer")
os.makedirs(APP_DIR,exist_ok=True)

# Bundled YOLOv8n weights. Works both from a .py folder and a PyInstaller bundle.
# The model is copied once into the user's app-data folder, so it is not necessary
# to browse for a weights file on every run.
BUNDLE_DIR=getattr(sys,"_MEIPASS",os.path.dirname(os.path.abspath(__file__)))
BUNDLED_MODEL_PATH=os.path.join(BUNDLE_DIR,"yolov8n.pt")
MODEL_DIR=os.path.join(APP_DIR,"models")
os.makedirs(MODEL_DIR,exist_ok=True)
DEFAULT_MODEL_PATH=os.path.join(MODEL_DIR,"yolov8n.pt")
if not os.path.isfile(DEFAULT_MODEL_PATH) and os.path.isfile(BUNDLED_MODEL_PATH):
    try:
        shutil.copy2(BUNDLED_MODEL_PATH,DEFAULT_MODEL_PATH)
    except Exception:
        DEFAULT_MODEL_PATH=BUNDLED_MODEL_PATH
if not os.path.isfile(DEFAULT_MODEL_PATH) and os.path.isfile(BUNDLED_MODEL_PATH):
    DEFAULT_MODEL_PATH=BUNDLED_MODEL_PATH

DB=os.path.join(APP_DIR,"football_pass_analyzer.db")
PREFS=os.path.join(APP_DIR,"preferences.json")
USER_FONT="Tahoma"; USER_FONT_SIZE=10; USER_THEME="Dark"; USER_FONT_FOLDER=""; LOADED_FONT_FILES=[]
BG="#101820"; PANEL="#192630"; PANEL2="#263B49"; GOLD="#E5B84B"; FG="#F4F6F8"; MUTED="#AAB7C2"; GREEN="#35B47A"; RED="#E06464"; BLUE="#5FA8D3"
LOGO_PNG_B64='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'

def normalize_digits(value):
    return value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))

def jalali_to_gregorian(jy, jm, jd):
    """Convert a valid Jalali date to Gregorian without normalizing invalid input."""
    if not 1 <= jm <= 12:
        raise ValueError("ماه شمسی باید بین ۱ تا ۱۲ باشد.")
    max_day = 31 if jm <= 6 else 30
    if not 1 <= jd <= max_day:
        raise ValueError("روز شمسی برای این ماه معتبر نیست.")
    original = (jy, jm, jd)
    jy += 1595
    days = -355668 + 365 * jy + (jy // 33) * 8 + ((jy % 33 + 3) // 4) + jd
    if jm < 7:
        days += (jm - 1) * 31
    else:
        days += (jm - 7) * 30 + 186
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        gy += 100 * ((days - 1) // 36524)
        days = (days - 1) % 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    month_days = [31, 29 if (gy % 4 == 0 and (gy % 100 != 0 or gy % 400 == 0)) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gm = 1
    while gm <= 12 and gd > month_days[gm - 1]:
        gd -= month_days[gm - 1]
        gm += 1
    result = date(gy, gm, gd)
    # Month 12 has 29 or 30 days depending on the Jalali leap year.
    if gregorian_to_jalali(result) != original:
        raise ValueError("روز واردشده در تقویم شمسی معتبر نیست.")
    return result

def parse_match_date(value):
    """Accept Gregorian YYYY-MM-DD or Jalali YYYY-MM-DD, with slash or Persian digits."""
    if not isinstance(value, str):
        value = str(value)
    value = normalize_digits(value.strip()).replace('/', '-').replace('.', '-')
    parts = value.split('-')
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise ValueError("فرمت تاریخ باید YYYY-MM-DD یا YYYY/MM/DD باشد.")
    y, m, d = map(int, parts)
    if y >= 1300 and y <= 1500:
        result = jalali_to_gregorian(y, m, d)
    else:
        result = date(y, m, d)
    return result.isoformat()

def gregorian_to_jalali(gdate):
    """Convert datetime.date to Jalali (year, month, day)."""
    gy, gm, gd = gdate.year, gdate.month, gdate.day
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
            + (gy2 + 399) // 400 + gd + g_d_m[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd

def format_dual_date(value):
    """Show stored Gregorian date together with its Jalali equivalent."""
    try:
        g = date.fromisoformat(str(value)[:10])
        jy, jm, jd = gregorian_to_jalali(g)
        return f"{g.isoformat()} | {jy:04d}/{jm:02d}/{jd:02d}"
    except (ValueError, TypeError):
        return str(value or "")

UNDO_DIR=os.path.join(APP_DIR,"undo_snapshots")
os.makedirs(UNDO_DIR,exist_ok=True)
UNDO_LIMIT=40
_UNDO_STACK=[]
_REDO_STACK=[]
_UNDO_INIT_MODE=False

def _load_history():
    """Restore valid undo/redo snapshot paths from a small local manifest."""
    global _UNDO_STACK, _REDO_STACK
    manifest=os.path.join(UNDO_DIR,"history.json")
    try:
        with open(manifest,"r",encoding="utf-8") as f: data=json.load(f)
        _UNDO_STACK=[p for p in data.get("undo",[]) if isinstance(p,str) and os.path.isfile(p)]
        _REDO_STACK=[p for p in data.get("redo",[]) if isinstance(p,str) and os.path.isfile(p)]
        _UNDO_STACK=_UNDO_STACK[-UNDO_LIMIT:]
    except (OSError,ValueError,TypeError):
        _UNDO_STACK=[]; _REDO_STACK=[]

def _save_history():
    manifest=os.path.join(UNDO_DIR,"history.json")
    temp=manifest+".tmp"
    try:
        with open(temp,"w",encoding="utf-8") as f:
            json.dump({"undo":_UNDO_STACK[-UNDO_LIMIT:],"redo":_REDO_STACK},f,ensure_ascii=False)
        os.replace(temp,manifest)
    except OSError:
        try: os.remove(temp)
        except OSError: pass

class SnapshotConnection(sqlite3.Connection):
    """One pre-transaction database snapshot per committed write transaction."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self._snapshot_path=None; self._has_write=False
    def _snapshot_before_write(self, sql):
        if not _UNDO_INIT_MODE and isinstance(sql,str) and re.match(r"\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE|ALTER|DROP)\b",sql,re.I) and self._snapshot_path is None:
            stamp=f"{time.time_ns()}_{os.getpid()}.db"
            path=os.path.join(UNDO_DIR,stamp)
            try:
                src=sqlite3.connect(DB)
                dst=sqlite3.connect(path)
                src.backup(dst)
                dst.close(); src.close()
                self._snapshot_path=path
            except Exception:
                try: os.remove(path)
                except Exception: pass
            self._has_write=True
    def execute(self, sql, parameters=()):
        self._snapshot_before_write(sql)
        return super().execute(sql,parameters)
    def executemany(self, sql, seq_of_parameters):
        self._snapshot_before_write(sql)
        return super().executemany(sql,seq_of_parameters)
    def __exit__(self, exc_type, exc, tb):
        result=super().__exit__(exc_type,exc,tb)
        if self._snapshot_path:
            if exc_type is None and self._has_write:
                _UNDO_STACK.append(self._snapshot_path)
                # A new edit after undo invalidates the redo branch.
                for redo_path in list(_REDO_STACK):
                    try: os.remove(redo_path)
                    except Exception: pass
                _REDO_STACK.clear()
                while len(_UNDO_STACK)>UNDO_LIMIT:
                    old=_UNDO_STACK.pop(0)
                    try: os.remove(old)
                    except Exception: pass
                _save_history()
            else:
                try: os.remove(self._snapshot_path)
                except Exception: pass
            self._snapshot_path=None
        return result

def connect():
    c=sqlite3.connect(DB, factory=SnapshotConnection); c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
def init():
    global _UNDO_INIT_MODE
    _UNDO_INIT_MODE=True
    with connect() as c:
        c.execute("PRAGMA foreign_keys=ON")
        c.execute("""CREATE TABLE IF NOT EXISTS matches(id INTEGER PRIMARY KEY, title TEXT NOT NULL, match_date TEXT NOT NULL, opponent TEXT DEFAULT '', notes TEXT DEFAULT '')""")
        c.execute("""CREATE TABLE IF NOT EXISTS players(id INTEGER PRIMARY KEY, name TEXT NOT NULL, number TEXT DEFAULT '', position TEXT NOT NULL DEFAULT 'تعیین نشده', UNIQUE(name,number))""")
        c.execute("""CREATE TABLE IF NOT EXISTS match_players(match_id INTEGER,player_id INTEGER,PRIMARY KEY(match_id,player_id),FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS player_list_order(player_id INTEGER PRIMARY KEY, sort_order INTEGER NOT NULL, FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS matrix_player_order(
            match_id INTEGER NOT NULL, player_id INTEGER NOT NULL, sort_order INTEGER NOT NULL,
            PRIMARY KEY(match_id,player_id),
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS passes(id INTEGER PRIMARY KEY,match_id INTEGER NOT NULL,passer_id INTEGER NOT NULL,receiver_id INTEGER NOT NULL,outcome TEXT NOT NULL,length TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,FOREIGN KEY(passer_id) REFERENCES players(id),FOREIGN KEY(receiver_id) REFERENCES players(id))""")
        c.execute("""CREATE TABLE IF NOT EXISTS player_positions(
            match_id INTEGER NOT NULL, player_id INTEGER NOT NULL, x REAL NOT NULL, y REAL NOT NULL,
            PRIMARY KEY(match_id,player_id),
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE)""")
        # Safe migration for databases created by older versions.
        player_cols={r[1] for r in c.execute("PRAGMA table_info(players)").fetchall()}
        if "position" not in player_cols:
            c.execute("ALTER TABLE players ADD COLUMN position TEXT NOT NULL DEFAULT 'تعیین نشده'")
        cols={r[1] for r in c.execute("PRAGMA table_info(matches)").fetchall()}
        if "watched" not in cols:
            c.execute("ALTER TABLE matches ADD COLUMN watched INTEGER NOT NULL DEFAULT 0")
        pass_cols={r[1] for r in c.execute("PRAGMA table_info(passes)").fetchall()}
        for name,decl in [("start_x","REAL"),("start_y","REAL"),("end_x","REAL"),("end_y","REAL"),("pass_type","TEXT NOT NULL DEFAULT 'رو به جلو'"),("minute","INTEGER"),("video_time","TEXT"),("video_path","TEXT"),("quantity","INTEGER NOT NULL DEFAULT 1"),("auto_event_id","INTEGER")]:
            if name not in pass_cols:
                c.execute(f"ALTER TABLE passes ADD COLUMN {name} {decl}")
        c.execute("""CREATE TABLE IF NOT EXISTS match_events(
            id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL, minute INTEGER NOT NULL DEFAULT 0,
            title TEXT NOT NULL, description TEXT DEFAULT '', video_time TEXT DEFAULT '', video_path TEXT DEFAULT '',
            created_at TEXT NOT NULL, FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS auto_analysis_settings(
            match_id INTEGER PRIMARY KEY, video_path TEXT DEFAULT '', team_a_name TEXT DEFAULT 'تیم خودی',
            team_b_name TEXT DEFAULT 'تیم حریف', team_a_color TEXT DEFAULT 'روشن', team_b_color TEXT DEFAULT 'تیره',
            target_team TEXT DEFAULT 'A', model_path TEXT DEFAULT '', status TEXT DEFAULT 'setup',
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS auto_analysis_roster(
            id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL, team_key TEXT NOT NULL,
            player_id INTEGER NOT NULL, UNIQUE(match_id,team_key,player_id),
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE CASCADE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS auto_analysis_events(
            id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL, event_type TEXT NOT NULL,
            team_key TEXT DEFAULT '', player_id INTEGER, video_seconds REAL NOT NULL DEFAULT 0,
            confidence REAL DEFAULT 0, description TEXT DEFAULT '', review_status TEXT DEFAULT 'pending',
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY(player_id) REFERENCES players(id) ON DELETE SET NULL)""")
        auto_event_cols={r[1] for r in c.execute("PRAGMA table_info(auto_analysis_events)").fetchall()}
        if "passer_id" not in auto_event_cols:
            c.execute("ALTER TABLE auto_analysis_events ADD COLUMN passer_id INTEGER")
        event_cols={r[1] for r in c.execute("PRAGMA table_info(match_events)").fetchall()}
        if "auto_event_id" not in event_cols:
            c.execute("ALTER TABLE match_events ADD COLUMN auto_event_id INTEGER")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_passes_auto_event ON passes(auto_event_id) WHERE auto_event_id IS NOT NULL")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_match_events_auto_event ON match_events(auto_event_id) WHERE auto_event_id IS NOT NULL")
        c.execute("""CREATE TABLE IF NOT EXISTS auto_detections(
            id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL, video_seconds REAL NOT NULL,
            frame_number INTEGER NOT NULL, class_id INTEGER NOT NULL, class_name TEXT NOT NULL,
            track_id INTEGER, confidence REAL NOT NULL, x1 REAL NOT NULL, y1 REAL NOT NULL,
            x2 REAL NOT NULL, y2 REAL NOT NULL,
            FOREIGN KEY(match_id) REFERENCES matches(id) ON DELETE CASCADE)""")
        if not c.execute("SELECT id FROM matches LIMIT 1").fetchone():
            c.execute("INSERT INTO matches(title,match_date,opponent,notes) VALUES(?,?,?,?)",("مسابقه اول",date.today().isoformat(),"","مسابقه پیش‌فرض"))
    _UNDO_INIT_MODE=False

def rows(sql,args=()):
    with connect() as c: return c.execute(sql,args).fetchall()
class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Football Pass Analyzer Pro v26.9 | Coach Evolution"); self.geometry("1320x820"); self.minsize(1080,700); self.configure(bg=BG)
        init(); _load_history(); self.style=ttk.Style(self); self.style.theme_use("clam")
        # Embedded Coach Evolution logo: the app remains portable as a single Python file.
        self.logo_image=tk.PhotoImage(data=LOGO_PNG_B64)
        self.iconphoto(True,self.logo_image)
        self.style.configure(".",font=(USER_FONT,10)); self.style.configure("TNotebook",background=BG,borderwidth=0); self.style.configure("TFrame",background=BG); self.style.configure("TLabel",background=BG,foreground=FG,font=(USER_FONT,10)); self.style.configure("TButton",font=(USER_FONT,10),padding=(8,5)); self.style.configure("TSeparator",background="#354957")
        self.style.configure("TNotebook.Tab",background=PANEL2,foreground=FG,padding=(18,10),font=(USER_FONT,10,"bold")); self.style.map("TNotebook.Tab",background=[("selected",GOLD)],foreground=[("selected",BG)])
        self.style.configure("Treeview",background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=29); self.style.configure("Treeview.Heading",background=PANEL2,foreground=FG,relief="flat")
        self.style.map("Treeview",background=[("selected","#3B596C")])
        self.active_match=None; self.load_preferences(); self.load_font_folder(USER_FONT_FOLDER, quiet=True); self.build(); self.install_clipboard_shortcuts(); self.install_app_shortcuts(); self.load_matches()
        self.schedule_auto_backup()
    def load_preferences(self):
        global USER_FONT, USER_FONT_SIZE, USER_THEME, USER_FONT_FOLDER
        try:
            with open(PREFS,"r",encoding="utf-8") as f: data=json.load(f)
            USER_FONT=data.get("font",USER_FONT); USER_FONT_SIZE=int(data.get("font_size",USER_FONT_SIZE)); USER_THEME=data.get("theme",USER_THEME); USER_FONT_FOLDER=data.get("font_folder","")
            global BG, PANEL, PANEL2, GOLD, FG, MUTED
            themes={"Dark":("#101820","#192630","#263B49","#E5B84B","#F4F6F8","#AAB7C2"),"Blue":("#101B2B","#172B43","#24415F","#69B7FF","#F4F8FF","#AFC2D8"),"Forest":("#101D19","#192D25","#29483A","#83C995","#F2FFF5","#B0C8B8"),"Light":("#EEF2F5","#FFFFFF","#DCE5EC","#1769AA","#17212B","#52616D"),"Hybrid":("#EEF2F5","#FFFFFF","#DCE5EC","#18845B","#17212B","#52616D")}
            BG,PANEL,PANEL2,GOLD,FG,MUTED=themes.get(USER_THEME,themes["Dark"])
            if USER_THEME=="Hybrid": BG="#EEF2F5"
        except Exception: pass

    def save_preferences(self):
        with open(PREFS,"w",encoding="utf-8") as f:
            json.dump({"font":USER_FONT,"font_size":USER_FONT_SIZE,"theme":USER_THEME,"font_folder":USER_FONT_FOLDER},f,ensure_ascii=False,indent=2)

    def load_font_folder(self, folder, quiet=False):
        """Register .ttf/.otf fonts privately on Windows; other platforms use installed fonts."""
        global USER_FONT_FOLDER, LOADED_FONT_FILES
        if not folder or not os.path.isdir(folder):
            if not quiet: messagebox.showwarning("پوشه فونت", "پوشه معتبر انتخاب نشده است.", parent=self)
            return
        USER_FONT_FOLDER=folder
        files=[]
        for root, _, names in os.walk(folder):
            for name in names:
                if name.lower().endswith((".ttf", ".otf", ".ttc")):
                    files.append(os.path.join(root,name))
        registered=0
        if platform.system()=="Windows":
            try:
                add=ctypes.windll.gdi32.AddFontResourceExW
                add.argtypes=[ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p]
                add.restype=ctypes.c_int
                for path in files:
                    try:
                        if add(path,0x10,None): registered+=1
                    except Exception: pass
            except Exception: pass
        LOADED_FONT_FILES=files
        if not quiet:
            self.save_preferences()
            if platform.system()=="Windows":
                messagebox.showinfo("پوشه فونت",f"{len(files)} فایل فونت پیدا شد؛ {registered} فایل برای همین برنامه ثبت شد. اگر فونت‌ها در فهرست نیامدند، برنامه را دوباره باز کن.",parent=self)
            else:
                messagebox.showinfo("پوشه فونت",f"{len(files)} فایل فونت پیدا شد. در این سیستم باید فونت‌ها را در سیستم‌عامل نصب کنی تا Tkinter آن‌ها را نمایش دهد.",parent=self)

    def choose_font_folder(self):
        folder=filedialog.askdirectory(title="انتخاب پوشه فونت‌ها",parent=self)
        if folder:
            self.load_font_folder(folder)
            messagebox.showinfo("فونت‌ها", "پوشه ذخیره شد. پنجره تنظیمات را ببند و دوباره باز کن تا فهرست فونت‌ها تازه شود.", parent=self)

    def active_tab_key(self):
        try:
            frame=self.nb.nametowidget(self.nb.select())
            for key, candidate in self.tabs.items():
                if candidate==frame:return key
            for key, attr in (("compare","v3_compare_tab"),("auto_analysis","auto_analysis_tab")):
                if getattr(self,attr,None)==frame:return key
        except Exception: pass
        return ""

    def dispatch_section_shortcut(self, action):
        key=self.active_tab_key()
        try:
            if action=="import":
                section={"players":"players","live":"passes","matrix":"matrix","matches":"matches","timeline":"events"}.get(key)
                if section:self.import_excel_file(section)
            elif action=="add":
                {"live":self.add_pass,"players":self.add_player,"timeline":self.add_match_event}.get(key,lambda:None)()
            elif action=="edit":
                {"live":self.edit_pass,"matches":self.edit_match,"timeline":self.edit_match_event}.get(key,lambda:None)()
            elif action=="delete":
                {"live":self.delete_pass,"matches":self.delete_match,"timeline":self.delete_match_event}.get(key,lambda:None)()
            elif action=="compare" and key=="compare": self.compare_players()
            elif action=="reorder_up":
                if key=="players":self.move_player(-1)
                elif key=="matrix":self.move_matrix_player(-1)
            elif action=="reorder_down":
                if key=="players":self.move_player(1)
                elif key=="matrix":self.move_matrix_player(1)
            elif action=="refresh": self.refresh()
        except Exception as e:
            messagebox.showerror("میانبر",f"اجرای میانبر ممکن نشد: {e}",parent=self)
        return "break"

    def show_shortcuts(self):
        global USER_FONT
        win=tk.Toplevel(self); win.title("راهنمای برنامه و میانبرها"); win.geometry("760x560"); win.configure(bg=BG); win.transient(self)
        tabs=ttk.Notebook(win); tabs.pack(fill="both",expand=True,padx=12,pady=12)
        self._enable_notebook_tab_drag(tabs)
        groups=[("عمومی",[("Ctrl+N","مسابقه جدید؛ در تب بازیکنان افزودن بازیکن"),("Ctrl+E","خروجی Excel"),("Ctrl+P","گزارش PDF"),("Ctrl+Shift+S","خروجی CSV آمار مسابقه"),("Ctrl+S","پشتیبان‌گیری دستی"),("Ctrl+Z","بازگردانی تغییر"),("Ctrl+Shift+Z / Ctrl+Y","تکرار تغییر برگردانده‌شده"),("Ctrl+R","به‌روزرسانی بخش جاری"),("Ctrl+I","ورود از Excel در بخش‌های پشتیبانی‌شده"),("Ctrl+F","رفتن به جست‌وجوی بازیکن یا مسابقه"),("Ctrl+Shift+T","تنظیمات ظاهر"),("Ctrl+1 تا Ctrl+9","رفتن به تب‌ها"),("F1","نمایش راهنما"),("Esc","بستن پنجرهٔ فرعی")]),
        ("ثبت سریع",[("Ctrl+Enter","ثبت پاس"),("Ctrl+I","ورود پاس از اکسل"),("Ctrl+Shift+E","ویرایش پاس انتخاب‌شده"),("Ctrl+Delete","حذف پاس انتخاب‌شده")]),
        ("بازیکنان",[("Ctrl+N","افزودن بازیکن"),("Ctrl+I","ورود بازیکنان از اکسل"),("Alt+↑ / Alt+↓","جابجایی بازیکن در فهرست")]),
        ("ماتریس پاس",[("Alt+↑ / Alt+↓","جابجایی بازیکن در ترتیب ماتریس"),("Ctrl+I","ورود ماتریس از اکسل"),("Ctrl+R","به‌روزرسانی ماتریس")]),
        ("مقایسه",[("Ctrl+Enter","اجرای مقایسهٔ بازیکنان")]),
        ("مسابقات و رویدادها",[("Ctrl+N","مسابقه جدید"),("Ctrl+Shift+E","ویرایش مسابقه/رویداد انتخاب‌شده"),("Ctrl+Delete","حذف مورد انتخاب‌شده"),("Ctrl+I","ورود از اکسل")])]
        for title, items in groups:
            page=tk.Frame(tabs,bg=BG);tabs.add(page,text=title)
            tree=ttk.Treeview(page,columns=("key","desc"),show="headings",height=14)
            tree.heading("key",text="میانبر");tree.heading("desc",text="عملکرد");tree.column("key",width=180,anchor="center");tree.column("desc",width=460,anchor="e")
            for item in items:tree.insert("","end",values=item)
            tree.pack(fill="both",expand=True,padx=12,pady=12)
        tk.Label(win,text="میانبرهای بخش‌ها فقط وقتی همان تب فعال است اجرا می‌شوند. برای جابه‌جایی ترتیب از Alt+↑ و Alt+↓ استفاده کن.",bg=BG,fg=MUTED,wraplength=700,justify="right").pack(fill="x",padx=14,pady=(0,10))
        return "break"

    def _restore_snapshot(self, snap):
        # Use SQLite's backup API, not file copy, so the destination is a valid DB.
        src=sqlite3.connect(snap)
        dst=sqlite3.connect(DB)
        try: src.backup(dst)
        finally: dst.close(); src.close()

    def undo_last_change(self):
        global _UNDO_STACK
        if not _UNDO_STACK:
            messagebox.showinfo("بازگشت تغییر", "تغییر قابل بازگشتی ثبت نشده است.", parent=self); return "break"
        if not messagebox.askyesno("بازگشت تغییر", "آخرین تغییر ثبت‌شده برگردانده شود؟", parent=self): return "break"
        snap=_UNDO_STACK[-1]
        redo=os.path.join(UNDO_DIR,f"redo_{time.time_ns()}_{os.getpid()}.db")
        try:
            src=sqlite3.connect(DB); dst=sqlite3.connect(redo)
            try: src.backup(dst)
            finally: dst.close(); src.close()
            self._restore_snapshot(snap)
            _UNDO_STACK.pop(); _REDO_STACK.append(redo); _save_history()
            try: os.remove(snap)
            except Exception: pass
            self.load_matches(); self.refresh()
            messagebox.showinfo("بازگشت تغییر", "آخرین تغییر با موفقیت برگردانده شد.", parent=self)
        except Exception as e:
            try: os.remove(redo)
            except Exception: pass
            messagebox.showerror("بازگشت تغییر", f"بازگردانی انجام نشد؛ تاریخچه حفظ شد:\n{e}", parent=self)
        return "break"

    def redo_last_change(self):
        if not _REDO_STACK:
            messagebox.showinfo("تکرار تغییر", "تغییری برای تکرار وجود ندارد.", parent=self); return "break"
        if not messagebox.askyesno("تکرار تغییر", "تغییر برگردانده‌شده دوباره اعمال شود؟", parent=self): return "break"
        snap=_REDO_STACK[-1]
        undo=os.path.join(UNDO_DIR,f"undo_{time.time_ns()}_{os.getpid()}.db")
        try:
            src=sqlite3.connect(DB); dst=sqlite3.connect(undo)
            try: src.backup(dst)
            finally: dst.close(); src.close()
            self._restore_snapshot(snap)
            _REDO_STACK.pop(); _UNDO_STACK.append(undo); _save_history()
            try: os.remove(snap)
            except Exception: pass
            self.load_matches(); self.refresh()
            messagebox.showinfo("تکرار تغییر", "تغییر با موفقیت دوباره اعمال شد.", parent=self)
        except Exception as e:
            try: os.remove(undo)
            except Exception: pass
            messagebox.showerror("تکرار تغییر", f"تکرار تغییر انجام نشد؛ تاریخچه حفظ شد:\n{e}", parent=self)
        return "break"

    def install_app_shortcuts(self):
        # bind_all lets shortcuts work from child widgets; a single router keeps
        # key handling consistent. Keep the additive binding so widget bindings
        # (including normal text editing) are not replaced.
        self.bind_all("<KeyPress>", self._shortcut_router, add="+")

    def _shortcut_router(self, event):
        """Route app shortcuts across Tk widgets and Windows/Linux modifier masks."""
        key = (event.keysym or "").lower()
        state = int(event.state or 0)
        ctrl = bool(state & 0x4)
        shift = bool(state & 0x1)
        # Tk uses Mod1 (0x8) on X11 and commonly 0x200 on Windows.
        alt = bool(state & (0x8 | 0x200))
        focused = self._focused_widget()
        text_widget = isinstance(focused, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text))

        # Preserve native clipboard/editing behavior in text fields.
        if ctrl and key in ("c", "v", "x", "a"):
            return None

        if ctrl and key == "z" and not shift:
            if text_widget:
                return None
            return self.undo_last_change()
        if (ctrl and shift and key == "z") or (ctrl and key == "y"):
            if text_widget:
                return None
            return self.redo_last_change()

        if key == "f1":
            return self.show_shortcuts()
        if key == "escape":
            try:
                top = focused.winfo_toplevel() if focused else None
                if top is not None and top is not self:
                    top.destroy()
                    return "break"
            except Exception:
                pass
            return None

        # Check modified variants before their unmodified counterparts.
        # Otherwise Ctrl+Shift+E was incorrectly caught as Ctrl+E (Excel export).
        if ctrl and shift and key == "s":
            return self.export_csv()
        if ctrl and shift and key == "e":
            return self.dispatch_section_shortcut("edit")
        if ctrl and shift and key == "t":
            return self.open_preferences()

        if ctrl and key == "n":
            return self.dispatch_ctrl_n()
        if ctrl and key == "e":
            return self.export_excel()
        if ctrl and key == "p":
            return self.export_pdf()
        if ctrl and key == "s":
            return self.backup()
        if ctrl and key == "i":
            return self.dispatch_section_shortcut("import")
        if ctrl and key == "r":
            return self.dispatch_section_shortcut("refresh")
        if ctrl and key in ("return", "kp_enter"):
            return self.dispatch_section_shortcut(
                "add" if self.active_tab_key() in ("live", "players", "timeline", "matches") else "compare"
            )
        if ctrl and key == "delete":
            return self.dispatch_section_shortcut("delete")
        if alt and key == "up":
            return self.dispatch_section_shortcut("reorder_up")
        if alt and key == "down":
            return self.dispatch_section_shortcut("reorder_down")
        if ctrl and key.isdigit() and len(key) == 1:
            return self.select_tab_shortcut(int(key))
        return None

    def _find_entry_for_var(self, widget, variable):
        try:
            if isinstance(widget,(tk.Entry,ttk.Entry)) and str(widget.cget("textvariable"))==str(variable):
                return widget
        except Exception: pass
        for child in widget.winfo_children():
            found=self._find_entry_for_var(child,variable)
            if found is not None:return found
        return None

    def dispatch_ctrl_n(self):
        if self.active_tab_key()=="players": self.add_player()
        else: self.create_match()
        return "break"

    def select_tab_shortcut(self,n):
        tabs=self.nb.tabs()
        if 1 <= n <= len(tabs): self.nb.select(tabs[n-1])
        return "break"

    def open_preferences(self):
        global USER_FONT, USER_FONT_SIZE, USER_THEME
        win=tk.Toplevel(self); win.title("تنظیمات ظاهر و شخصی‌سازی"); win.configure(bg=BG); win.transient(self); win.grab_set()
        families=sorted(set(tkfont.families(self)))
        persian_fonts=["Tahoma","Segoe UI","Vazirmatn","Shabnam","Sahel","IRANSansX","Noto Sans Arabic","Arial"]
        choices=sorted(set(persian_fonts + families),key=str.casefold)
        if USER_FONT not in choices: choices.insert(0,USER_FONT)
        if not choices: choices=["Tahoma"]
        fv=tk.StringVar(value=USER_FONT); sv=tk.IntVar(value=USER_FONT_SIZE); tv=tk.StringVar(value=USER_THEME)
        tk.Label(win,text="فونت (فونت‌های نصب‌شده روی سیستم)",bg=BG,fg=FG).pack(anchor="e",padx=14,pady=(12,4))
        ttk.Combobox(win,textvariable=fv,values=choices,state="readonly",justify="right",width=30).pack(padx=14)
        tk.Button(win,text="انتخاب پوشه فونت‌ها…",command=self.choose_font_folder,bg=PANEL2,fg=FG,relief="flat").pack(anchor="e",padx=14,pady=5)
        tk.Label(win,text="اندازه فونت",bg=BG,fg=FG).pack(anchor="e",padx=14,pady=(10,4))
        tk.Spinbox(win,from_=8,to=18,textvariable=sv,width=8).pack(anchor="e",padx=14)
        tk.Label(win,text="تم رنگی",bg=BG,fg=FG).pack(anchor="e",padx=14,pady=(10,4))
        ttk.Combobox(win,textvariable=tv,values=["Dark","Light","Hybrid","Blue","Forest"],state="readonly",justify="right",width=30).pack(padx=14)
        tk.Label(win,text="تم و فونت روی ظاهر کلی اعمال می‌شوند؛ برای فونت‌های فارسی باید فونت روی ویندوز نصب باشد.",bg=BG,fg=MUTED,wraplength=360,justify="right").pack(padx=14,pady=10)
        def apply():
            global USER_FONT, USER_FONT_SIZE, USER_THEME, USER_FONT_FOLDER, BG, PANEL, PANEL2, GOLD, FG, MUTED
            USER_FONT=fv.get(); USER_FONT_SIZE=max(8,min(18,int(sv.get()))); USER_THEME=tv.get()
            themes={"Dark":("#101820","#192630","#263B49","#E5B84B","#F4F6F8","#AAB7C2"),"Blue":("#101B2B","#172B43","#24415F","#69B7FF","#F4F8FF","#AFC2D8"),"Forest":("#101D19","#192D25","#29483A","#83C995","#F2FFF5","#B0C8B8"),"Light":("#EEF2F5","#FFFFFF","#DCE5EC","#1769AA","#17212B","#52616D"),"Hybrid":("#EEF2F5","#FFFFFF","#DCE5EC","#18845B","#17212B","#52616D")}
            old=(BG,PANEL,PANEL2,GOLD,FG,MUTED); BG,PANEL,PANEL2,GOLD,FG,MUTED=themes[USER_THEME]
            if USER_THEME=="Hybrid": BG="#EEF2F5"
            mapping=dict(zip(old,(BG,PANEL,PANEL2,GOLD,FG,MUTED)))
            self.configure(bg=BG)
            def restyle(w):
                try:
                    for opt in ("bg","background","fg","foreground"):
                        try:
                            val=w.cget(opt)
                            if val in mapping: w.configure(**{opt:mapping[val]})
                        except Exception: pass
                    try:
                        font=w.cget("font")
                        if isinstance(font,tuple): w.configure(font=(USER_FONT,USER_FONT_SIZE)+tuple(font[2:]))
                    except Exception: pass
                except Exception: pass
                for child in w.winfo_children(): restyle(child)
            restyle(self)
            self.style.configure(".",font=(USER_FONT,USER_FONT_SIZE)); self.style.configure("TLabel",font=(USER_FONT,USER_FONT_SIZE)); self.style.configure("TButton",font=(USER_FONT,USER_FONT_SIZE)); self.style.configure("Treeview",rowheight=USER_FONT_SIZE*3)
            self.save_preferences(); win.destroy()
        row=tk.Frame(win,bg=BG);row.pack(pady=12)
        tk.Button(row,text="اعمال",command=apply,bg=GOLD,fg=BG,relief="flat",padx=18).pack(side="right",padx=5)
        tk.Button(row,text="لغو",command=win.destroy,bg=PANEL2,fg=FG,relief="flat",padx=18).pack(side="right",padx=5)

    def lbl(self,p,t,size=10,color=FG,bold=False):
        return tk.Label(p,text=t,bg=p.cget("bg"),fg=color,font=(USER_FONT,size,"bold" if bold else "normal"))
    def btn(self,p,t,cmd,primary=False):
        return tk.Button(p,text=t,command=cmd,bg=GOLD if primary else PANEL2,fg=BG if primary else FG,activebackground="#F3CE73",relief="flat",bd=0,padx=14,pady=8,cursor="hand2",font=(USER_FONT,10,"bold" if primary else "normal"))
    def pack_scrollable(self, parent, widget, **pack_options):
        """Pack a list/tree/text widget with a vertical scrollbar and mouse-wheel support."""
        bar=ttk.Scrollbar(parent,orient="vertical",command=widget.yview)
        # Put the scrollbar on the right; the widget remains a direct child of parent.
        bar.pack(side="right",fill="y",padx=(0,4),pady=pack_options.get("pady",0))
        widget.configure(yscrollcommand=bar.set)
        widget.pack(**pack_options)
        def wheel(event):
            widget.yview_scroll(int(-1*(event.delta/120)),"units")
            return "break"
        widget.bind("<MouseWheel>",wheel)
        return bar

    def install_clipboard_shortcuts(self):
        # Native-style clipboard shortcuts for editable fields, text areas and lists.
        self.bind_all("<Control-c>", self.copy_focused, add="+")
        self.bind_all("<Control-C>", self.copy_focused, add="+")
        self.bind_all("<Control-v>", self.paste_focused, add="+")
        self.bind_all("<Control-V>", self.paste_focused, add="+")
        self.bind_all("<Control-x>", self.cut_focused, add="+")
        self.bind_all("<Control-X>", self.cut_focused, add="+")
        self.bind_all("<Control-a>", self.select_all_focused, add="+")
        self.bind_all("<Control-A>", self.select_all_focused, add="+")

    def _focused_widget(self):
        try: return self.focus_get()
        except Exception: return None

    def copy_focused(self, event=None):
        w=self._focused_widget()
        if w is None: return
        value=None
        try:
            if isinstance(w,(tk.Entry,ttk.Entry,ttk.Combobox)):
                try: value=w.selection_get()
                except Exception:
                    if isinstance(w,ttk.Combobox): value=w.get()
            elif isinstance(w,tk.Text):
                value=w.get("sel.first","sel.last")
            elif isinstance(w,ttk.Treeview):
                sel=w.selection()
                if sel:
                    value="\n".join("\t".join(str(x) for x in w.item(i,"values")) for i in sel)
            elif isinstance(w,tk.Listbox):
                sel=w.curselection()
                if sel: value="\n".join(w.get(i) for i in sel)
        except Exception: value=None
        if value is not None:
            self.clipboard_clear(); self.clipboard_append(str(value)); return "break"

    def paste_focused(self, event=None):
        w=self._focused_widget()
        if w is None: return
        # Entry/Text widgets already have native Tk paste bindings; let those run
        # to avoid inserting the clipboard contents twice.
        if isinstance(w,(tk.Entry,ttk.Entry,ttk.Combobox,tk.Text)):
            return None
        if isinstance(w,ttk.Treeview) and w is getattr(self,"player_tree",None):
            self.paste_players_from_excel(); return "break"
        return "break"

    def cut_focused(self, event=None):
        w=self._focused_widget()
        if w is None: return
        try:
            if isinstance(w,(tk.Entry,ttk.Entry,ttk.Combobox)):
                value=w.selection_get(); self.clipboard_clear(); self.clipboard_append(value)
                w.delete("sel.first","sel.last"); return "break"
            if isinstance(w,tk.Text):
                value=w.get("sel.first","sel.last"); self.clipboard_clear(); self.clipboard_append(value)
                w.delete("sel.first","sel.last"); return "break"
        except Exception: pass

    def select_all_focused(self, event=None):
        w=self._focused_widget()
        try:
            if isinstance(w,(tk.Entry,ttk.Entry,ttk.Combobox)):
                w.select_range(0,"end"); w.icursor("end"); return "break"
            if isinstance(w,tk.Text):
                w.tag_add("sel","1.0","end-1c"); return "break"
            if isinstance(w,ttk.Treeview):
                children=w.get_children()
                if children: w.selection_set(children)
                return "break"
        except Exception: pass

    def build(self):
        h=tk.Frame(self,bg="#0A1117"); h.pack(fill="x")
        tk.Label(h,image=self.logo_image,bg="#0A1117",borderwidth=0).pack(side="left",padx=(18,10),pady=5)
        tk.Label(h,text="FOOTBALL  /  PASS ANALYZER PRO",bg="#0A1117",fg=GOLD,font=(USER_FONT,18,"bold")).pack(side="left",padx=8,pady=17)
        self.match_var=tk.StringVar(); self.match_combo=ttk.Combobox(h,textvariable=self.match_var,state="readonly",width=35,justify="right"); self.match_combo.pack(side="right",padx=10,pady=18)
        self.match_combo.bind("<<ComboboxSelected>>",self.change_match)
        self.lbl(h,"مسابقه فعال",10,MUTED).pack(side="right")
        self.nb=ttk.Notebook(self); self.nb.pack(fill="both",expand=True,padx=16,pady=14)
        self.tabs={}
        for key,title in [("dash","داشبورد"),("matrix","ماتریس پاس"),("network","شبکه پاس"),("players","بازیکنان"),("compare","مقایسه بازیکنان"),("auto_analysis","تحلیل خودکار مسابقه"),("matches","مسابقات و گزارش")]:
            f=tk.Frame(self.nb,bg=BG); self.tabs[key]=f; self.nb.add(f,text=title)
        self.build_dash(); self.build_matrix(); self.build_network(); self.build_players(); self.build_matches()
        self.build_v3_tabs()
        # All top-level and nested tabs can be reordered by dragging with the left mouse button.
        for _notebook in (self.nb, self.matrix_notebook, self.network_notebook, self.auto_work_notebook):
            self._enable_notebook_tab_drag(_notebook)
        # Keep match management and reports as the final/rightmost tab initially.
        self.nb.insert("end", self.tabs["matches"])
        quick=tk.Frame(h,bg="#0A1117"); quick.pack(side="right",padx=10)
        for title,key in [("ثبت سریع","live"),("بازیکنان","players"),("شبکه ترکیب","network"),("گزارش","matches")]:
            action=self.show_quick_entry if key=="live" else (lambda k=key:self.nb.select(self.tabs[k]))
            tk.Button(quick,text=title,command=action,bg=PANEL2,fg=FG,activebackground=GOLD,relief="flat",bd=0,padx=8,pady=5).pack(side="right",padx=3)
        tk.Button(quick,text="بازگشت Ctrl+Z",command=self.undo_last_change,bg=PANEL2,fg=FG,activebackground=GOLD,relief="flat",bd=0,padx=8,pady=5).pack(side="right",padx=3)
        tk.Button(quick,text="راهنما F1",command=self.show_shortcuts,bg=PANEL2,fg=FG,activebackground=GOLD,relief="flat",bd=0,padx=8,pady=5).pack(side="right",padx=3)
        tk.Button(quick,text="تنظیمات",command=self.open_preferences,bg=PANEL2,fg=FG,activebackground=GOLD,relief="flat",bd=0,padx=8,pady=5).pack(side="right",padx=3)
    def show_quick_entry(self):
        self.nb.select(self.tabs["matrix"])
        self.matrix_notebook.select(self.tabs["live"])

    def _enable_notebook_tab_drag(self, notebook):
        """Enable left-click-and-drag reordering for a ttk.Notebook's tabs."""
        notebook._dragged_tab_id = None
        notebook.bind("<ButtonPress-1>",
                      lambda event, nb=notebook: self._notebook_drag_start(event, nb), add="+")
        notebook.bind("<B1-Motion>",
                      lambda event, nb=notebook: self._notebook_drag_motion(event, nb), add="+")
        notebook.bind("<ButtonRelease-1>",
                      lambda event, nb=notebook: self._notebook_drag_end(event, nb), add="+")

    def _notebook_drag_start(self, event, notebook):
        try:
            if notebook.identify(event.x, event.y) == "label":
                index = notebook.index("@%d,%d" % (event.x, event.y))
                notebook._dragged_tab_id = notebook.tabs()[index]
            else:
                notebook._dragged_tab_id = None
        except (tk.TclError, IndexError, ValueError):
            notebook._dragged_tab_id = None

    def _notebook_drag_motion(self, event, notebook):
        tab_id = getattr(notebook, "_dragged_tab_id", None)
        if not tab_id or not (event.state & 0x0100):
            return
        try:
            if notebook.identify(event.x, event.y) != "label":
                return
            target_index = notebook.index("@%d,%d" % (event.x, event.y))
            tabs = notebook.tabs()
            if not tabs or tab_id not in tabs:
                return
            current_index = tabs.index(tab_id)
            if target_index != current_index:
                notebook.insert(target_index, tab_id)
        except (tk.TclError, IndexError, ValueError):
            return

    def _notebook_drag_end(self, event, notebook):
        notebook._dragged_tab_id = None

    def active(self):
        if not self.active_match:
            r=rows("SELECT * FROM matches ORDER BY id LIMIT 1"); self.active_match=r[0]["id"] if r else None
        return self.active_match
    def load_matches(self):
        ms=rows("SELECT * FROM matches ORDER BY match_date DESC,id DESC")
        self.match_lookup={}
        vals=[]
        for m in ms:
            text=f'{format_dual_date(m["match_date"])} | {m["title"]}' + (f' - {m["opponent"]}' if m["opponent"] else "")
            vals.append(text); self.match_lookup[text]=m["id"]
        self.match_combo["values"]=vals
        if ms:
            if self.active_match not in [m["id"] for m in ms]: self.active_match=ms[0]["id"]
            for k,v in self.match_lookup.items():
                if v==self.active_match: self.match_var.set(k); break
        self.refresh()
        if hasattr(self,"match_tree"): self.refresh_match_list()
    def change_match(self,event=None):
        self.active_match=self.match_lookup.get(self.match_var.get()); self.refresh()
        if hasattr(self,"auto_roster_tree"): self.load_auto_analysis_settings()
    def build_dash(self):
        f=self.tabs["dash"]; cards=tk.Frame(f,bg=BG); cards.pack(fill="x",pady=10)
        self.kpis={}
        for key,title,col in [("total","کل پاس‌ها",FG),("ok","پاس صحیح",GREEN),("bad","پاس غلط",RED),("rate","درصد موفقیت",GOLD)]:
            box=tk.Frame(cards,bg=PANEL,highlightthickness=1,highlightbackground="#2D414E"); box.pack(side="right",expand=True,fill="x",padx=6)
            self.lbl(box,title,10,MUTED).pack(anchor="e",padx=14,pady=(12,0))
            v=tk.StringVar(value="0"); self.kpis[key]=v; self.lbl(box,"",22,col,True).pack_forget()
            tk.Label(box,textvariable=v,bg=PANEL,fg=col,font=(USER_FONT,25,"bold")).pack(anchor="e",padx=14,pady=(0,12))
        area=tk.Frame(f,bg=BG); area.pack(fill="both",expand=True)
        left=tk.Frame(area,bg=PANEL); left.pack(side="left",fill="both",expand=True,padx=(0,7),pady=8)
        right=tk.Frame(area,bg=PANEL); right.pack(side="right",fill="both",expand=True,padx=(7,0),pady=8)
        self.lbl(left,"آمار بازیکنان در مسابقه فعال",13,GOLD,True).pack(anchor="e",padx=14,pady=12)
        searchbar=tk.Frame(left,bg=PANEL); searchbar.pack(fill="x",padx=10,pady=(0,5))
        self.dash_search=tk.StringVar()
        self.dash_search.trace_add("write",lambda *_:self.refresh_stats())
        self.lbl(searchbar,"جستجوی بازیکن",9,MUTED).pack(side="right",padx=5)
        tk.Entry(searchbar,textvariable=self.dash_search,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=24).pack(side="right",ipady=5)
        self.stat_tree=ttk.Treeview(left,columns=("player","total","ok","bad","short","long","pct"),show="headings")
        for col,txt,w in [("player","بازیکن",150),("total","کل",60),("ok","صحیح",65),("bad","غلط",65),("short","کوتاه",70),("long","بلند",70),("pct","موفقیت",85)]:
            self.stat_tree.heading(col,text=txt); self.stat_tree.column(col,width=w,anchor="center")
        self.pack_scrollable(left,self.stat_tree,fill="both",expand=True,padx=10,pady=8)
        self.lbl(right,"نمای کلی",13,GOLD,True).pack(anchor="e",padx=14,pady=12)
        self.summary=tk.Label(right,text="برای شروع، بازیکنان را اضافه کن و سپس پاس‌ها را ثبت کن.",bg=PANEL,fg=FG,justify="right",anchor="ne",font=(USER_FONT,12),wraplength=420)
        self.summary.pack(fill="x",padx=18,pady=(8,12))
        self.lbl(right,"نمودار درصد موفقیت بازیکنان",11,GOLD,True).pack(anchor="e",padx=14,pady=(4,6))
        self.dash_chart=tk.Canvas(right,bg=PANEL,highlightthickness=0,height=260)
        self.dash_chart.pack(fill="both",expand=True,padx=12,pady=6)
        self.dash_chart.bind("<Configure>",lambda e:self.draw_dashboard_chart())
        self.lbl(right,"توزیع انواع پاس",11,GOLD,True).pack(anchor="e",padx=14,pady=(8,4))
        self.dash_type_chart=tk.Canvas(right,bg=PANEL,highlightthickness=0,height=150)
        self.dash_type_chart.pack(fill="x",padx=12,pady=(0,10))
        self.dash_type_chart.bind("<Configure>",lambda e:self.draw_dash_type_chart())
    def build_live(self):
        f=self.tabs["live"]; p=tk.Frame(f,bg=PANEL); p.pack(fill="x",padx=10,pady=18)
        self.lbl(p,"ثبت سریع پاس",16,GOLD,True).pack(anchor="e",padx=18,pady=14)
        row=tk.Frame(p,bg=PANEL); row.pack(fill="x",padx=15,pady=10)
        # Editable selectors allow coach to paste a copied player name directly.
        self.passer=ttk.Combobox(row,state="normal",width=20,justify="right")
        self.receiver=ttk.Combobox(row,state="normal",width=20,justify="right")
        self.outcome=tk.StringVar(value="صحیح"); self.length=tk.StringVar(value="کوتاه")
        self.pass_type=tk.StringVar(value="رو به جلو")
        self.pass_quantity=tk.StringVar(value="1")
        self.coord_label=tk.StringVar(value="موقعیت پاس: انتخاب نشده")
        fields=[
            ("پاس‌دهنده",self.passer,5),
            ("پاس‌گیرنده",self.receiver,4),
            ("نتیجه",ttk.Combobox(row,textvariable=self.outcome,values=["صحیح","غلط"],state="readonly",width=10),3),
            ("نوع پاس",ttk.Combobox(row,textvariable=self.length,values=["کوتاه","بلند"],state="readonly",width=10),2),
            ("جهت پاس",ttk.Combobox(row,textvariable=self.pass_type,values=["عمقی","عرضی","رو به جلو","رو به عقب"],state="readonly",width=12),1),
        ]
        for title,widget,col in fields:
            self.lbl(row,title).grid(row=0,column=col,padx=7,sticky="e")
            widget.grid(row=1,column=col,padx=7,pady=8)
        self.lbl(row,"مختصات زمین").grid(row=0,column=0,padx=7)
        self.btn(row,"انتخاب روی زمین",self.pick_pass_coordinates).grid(row=1,column=0,padx=7)
        self.lbl(row,"تعداد").grid(row=0,column=6,padx=7)
        tk.Entry(row,textvariable=self.pass_quantity,justify="center",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=7).grid(row=1,column=6,padx=7,ipady=4)
        self.btn(row,"ثبت پاس",self.add_pass,True).grid(row=1,column=7,padx=12)
        self.btn(row,"چسباندن از Excel",self.import_passes_from_excel).grid(row=1,column=8,padx=5)
        self.btn(row,"ورود فایل",lambda:self.import_excel_file("passes")).grid(row=1,column=9,padx=5)
        tk.Label(p,textvariable=self.coord_label,bg=PANEL,fg=GOLD,font=(USER_FONT,9)).pack(anchor="e",padx=18,pady=(0,4))
        self.lbl(p,"ترتیب ثبت: پاس‌دهنده ← پاس‌گیرنده ← نتیجه ← نوع پاس ← جهت پاس ← مختصات زمین ← تعداد",9,MUTED).pack(anchor="e",padx=18,pady=(0,5))
        self.lbl(f,"آخرین رویدادهای ثبت‌شده",13,GOLD,True).pack(anchor="e",padx=18,pady=8)
        self.recent=ttk.Treeview(f,columns=("time","a","b","result","length","direction","quantity","coords"),show="headings",height=14)
        for c,t,w in [("time","زمان",105),("a","پاس‌دهنده",135),("b","گیرنده",135),("result","نتیجه",65),("length","طول",65),("direction","جهت",90),("quantity","تعداد",55),("coords","مختصات",150)]:
            self.recent.heading(c,text=t); self.recent.column(c,width=w,anchor="center")
        self.recent.tag_configure("success_short",background="#174B38",foreground="#FFD166")
        self.recent.tag_configure("success_long",background="#174B38",foreground="#75D5F0")
        self.recent.tag_configure("failed_short",background="#632F35",foreground="#FFD166")
        self.recent.tag_configure("failed_long",background="#632F35",foreground="#75D5F0")
        self.recent.tag_configure("success_unknown",background="#174B38",foreground="#F4F6F8")
        self.recent.tag_configure("failed_unknown",background="#632F35",foreground="#F4F6F8")
        self.pack_scrollable(f,self.recent,fill="both",expand=True,padx=18,pady=8)
        legend=tk.Frame(f,bg=BG); legend.pack(anchor="e",padx=18)
        self.lbl(legend,"صحیح: سبز",9,GREEN,True).pack(side="right",padx=8)
        self.lbl(legend,"غلط: قرمز",9,RED,True).pack(side="right",padx=8)
        self.lbl(legend,"کوتاه: زرد",9,"#FFD166",True).pack(side="right",padx=8)
        self.lbl(legend,"بلند: آبی",9,"#75D5F0",True).pack(side="right",padx=8)
        actions=tk.Frame(f,bg=BG); actions.pack(fill="x",padx=18,pady=6)
        self.btn(actions,"ویرایش رویداد انتخاب‌شده",self.edit_pass,True).pack(side="right",padx=5)
        self.btn(actions,"حذف رویداد انتخاب‌شده",self.delete_pass).pack(side="right",padx=5)

    def build_matrix(self):
        host=self.tabs["matrix"]
        self.matrix_notebook=ttk.Notebook(host); self.matrix_notebook.pack(fill="both",expand=True,padx=4,pady=4)
        matrix_page=tk.Frame(self.matrix_notebook,bg=BG)
        quick_page=tk.Frame(self.matrix_notebook,bg=BG)
        self.matrix_notebook.add(matrix_page,text="ماتریس پاس")
        self.matrix_notebook.add(quick_page,text="ثبت سریع پاس")
        self.tabs["live"]=quick_page
        self.build_live()
        f=matrix_page; bar=tk.Frame(f,bg=BG); bar.pack(fill="x",pady=8)
        self.lbl(bar,"ماتریس پاس | سطر = پاس‌دهنده، ستون = گیرنده",13,GOLD,True).pack(side="right",padx=8)
        self.btn(bar,"ورود تعداد به‌صورت دستی",self.manual_entry).pack(side="left",padx=5)
        self.btn(bar,"چسباندن ماتریس",self.import_matrix_from_excel).pack(side="left",padx=5)
        self.btn(bar,"ورود فایل",lambda:self.import_excel_file("matrix")).pack(side="left",padx=5)
        self.btn(bar,"خروجی Excel",self.export_excel,True).pack(side="left",padx=5)
        orderbar=tk.Frame(f,bg=BG); orderbar.pack(fill="x",padx=8,pady=(0,5))
        self.lbl(orderbar,"تغییر جای بازیکن در جدول:",10,MUTED).pack(side="right",padx=5)
        self.matrix_order_player=ttk.Combobox(orderbar,state="readonly",width=28,justify="right")
        self.matrix_order_player.pack(side="right",padx=5)
        self.btn(orderbar,"↑ بالا",lambda:self.move_matrix_player(-1)).pack(side="right",padx=3)
        self.btn(orderbar,"↓ پایین",lambda:self.move_matrix_player(1)).pack(side="right",padx=3)
        self.btn(orderbar,"بازنشانی ترتیب",self.reset_matrix_player_order).pack(side="right",padx=3)
        self.matrix_area=tk.Frame(f,bg=PANEL); self.matrix_area.pack(fill="both",expand=True,padx=8,pady=8)
        self.lbl(f,"هر خانه: تعداد پاس صحیح / تعداد پاس غلط",9,MUTED).pack(anchor="e",padx=10)
    def build_network(self):
        host=self.tabs["network"]
        self.network_notebook=ttk.Notebook(host)
        self.network_notebook.pack(fill="both",expand=True,padx=4,pady=4)
        basic=tk.Frame(self.network_notebook,bg=BG)
        advanced=tk.Frame(self.network_notebook,bg=BG)
        self.network_notebook.add(basic,text="شبکه پاس تیمی")
        self.network_notebook.add(advanced,text="تحلیل پیشرفته شبکه پاس")
        self.network_pitch_frame=tk.Frame(self.network_notebook,bg=BG)
        self.network_notebook.add(self.network_pitch_frame,text="تحلیل مناطق زمین")
        self.network_basic_frame=basic
        self.network_advanced_frame=advanced
        self.build_advanced_network(advanced)
        f=basic; bar=tk.Frame(f,bg=BG); bar.pack(fill="x")
        self.lbl(bar,"شبکه پاس تیم | ضخامت خط بر اساس تعداد پاس صحیح",12,GOLD,True).pack(side="right",padx=8,pady=8)
        self.btn(bar,"به‌روزرسانی شبکه",self.draw_network).pack(side="left",padx=5)
        self.formation_var=tk.StringVar(value="4-3-3")
        self.formations=["4-3-3","4-2-3-1","4-4-2","3-5-2","3-4-3","4-1-4-1","4-4-1-1","4-3-2-1","4-2-2-2","4-1-2-1-2","4-5-1","5-3-2","5-4-1","5-2-3","3-4-2-1","3-4-1-2","3-1-4-2","3-2-4-1","3-3-3-1","4-2-1-3","4-3-1-2","4-1-3-2","5-2-1-2","5-3-1-1","3-5-1-1","3-6-1","4-6-0","4-2-4","3-3-1-3","4-1-1-4"]
        ttk.Combobox(bar,textvariable=self.formation_var,values=self.formations,state="readonly",width=12).pack(side="left",padx=5)
        self.btn(bar,"اعمال ترکیب",self.apply_formation,True).pack(side="left",padx=5)
        self.position_player=ttk.Combobox(bar,state="readonly",width=22,justify="right")
        self.position_player.pack(side="left",padx=5)
        self.btn(bar,"جای‌گذاری دستی",self.enable_manual_position).pack(side="left",padx=5)
        self.position_mode=False
        tools=tk.Frame(f,bg=BG); tools.pack(fill="x",padx=10,pady=(4,0))
        self.heatmap_var=tk.BooleanVar(value=False)
        self.failed_network_var=tk.BooleanVar(value=False)
        tk.Checkbutton(tools,text="نمایش پاس‌های غلط",variable=self.failed_network_var,command=self.draw_network,bg=BG,fg=FG,selectcolor=PANEL2,activebackground=BG,activeforeground=FG).pack(side="right",padx=6)
        tk.Checkbutton(tools,text="نمایش نقشه حرارتی مشارکت در پاس",variable=self.heatmap_var,
                       command=self.draw_network,bg=BG,fg=FG,selectcolor=PANEL2,
                       activebackground=BG,activeforeground=FG).pack(side="right",padx=6)
        self.lbl(tools,"نقشه حرارتی بر اساس مجموع پاس‌های ارسالی و دریافتی است.",9,MUTED).pack(side="right",padx=8)
        self.lbl(tools,"اندازه دایره: هر ۵ پاس ارسالی یک پله بزرگ‌تر",9,GOLD,True).pack(side="left",padx=8)
        # Always show successful and failed totals together, independent of the line-visibility toggle.
        totals_bar=tk.Frame(f,bg=PANEL,highlightthickness=1,highlightbackground="#304653")
        totals_bar.pack(fill="x",padx=10,pady=(5,0))
        self.network_correct_total_var=tk.StringVar(value="پاس صحیح: ۰")
        self.network_wrong_total_var=tk.StringVar(value="پاس غلط: ۰")
        self.network_all_total_var=tk.StringVar(value="مجموع پاس‌ها: ۰")
        tk.Label(totals_bar,textvariable=self.network_correct_total_var,bg=PANEL,fg="#55D69A",font=(USER_FONT,10,"bold")).pack(side="right",padx=14,pady=5)
        tk.Label(totals_bar,textvariable=self.network_wrong_total_var,bg=PANEL,fg="#FF7777",font=(USER_FONT,10,"bold")).pack(side="right",padx=14,pady=5)
        tk.Label(totals_bar,textvariable=self.network_all_total_var,bg=PANEL,fg=FG,font=(USER_FONT,10,"bold")).pack(side="left",padx=14,pady=5)
        self.net=tk.Canvas(f,bg="#1B4A3A",highlightthickness=0,height=420)
        self.net.pack(fill="both",expand=True,padx=10,pady=8)
        self.net.bind("<Configure>",lambda e:self.draw_network())
        self.net.bind("<ButtonPress-1>",self.start_network_drag)
        self.net.bind("<B1-Motion>",self.move_network_drag)
        self.net.bind("<ButtonRelease-1>",self.finish_network_drag)
        route_box=tk.Frame(f,bg=PANEL); route_box.pack(fill="x",padx=10,pady=(0,8))
        self.lbl(route_box,"مسیرهای پرتکرار پاس | بر اساس تعداد پاس صحیح",11,GOLD,True).pack(anchor="e",padx=10,pady=(6,2))
        self.route_tree=ttk.Treeview(route_box,columns=("rank","from","to","count","rate"),show="headings",height=4)
        for col,title,width in [("rank","رتبه",55),("from","پاس‌دهنده",180),("to","گیرنده",180),("count","پاس صحیح",100),("rate","سهم از پاس‌های صحیح",150)]:
            self.route_tree.heading(col,text=title); self.route_tree.column(col,width=width,anchor="center")
        self.pack_scrollable(route_box,self.route_tree,fill="x",padx=8,pady=(0,7))
    def build_advanced_network(self, frame):
        top=tk.Frame(frame,bg=BG); top.pack(fill="x",padx=12,pady=10)
        self.lbl(top,"تحلیل ساختار و کیفیت ارتباطات پاس",14,GOLD,True).pack(side="right",padx=6)
        self.network_filter_var=tk.StringVar(value="صحیح")
        self.lbl(top,"فیلتر نتیجه:",10,MUTED).pack(side="right",padx=(16,4))
        self.network_filter_combo=ttk.Combobox(top,textvariable=self.network_filter_var,values=["صحیح","همه","غلط"],state="readonly",width=10)
        self.network_filter_combo.pack(side="right")
        self.network_filter_combo.bind("<<ComboboxSelected>>",lambda e:self.refresh_advanced_network())
        self.btn(top,"محاسبه مجدد تحلیل",self.refresh_advanced_network,True).pack(side="left",padx=4)
        self.network_summary=tk.Frame(frame,bg=BG); self.network_summary.pack(fill="x",padx=12,pady=4)
        self.network_summary_labels=[]
        for _ in range(6):
            card=tk.Frame(self.network_summary,bg=PANEL,highlightthickness=1,highlightbackground="#304653")
            card.pack(side="right",fill="x",expand=True,padx=3)
            value=tk.Label(card,text="—",bg=PANEL,fg=GOLD,font=(USER_FONT,16,"bold")); value.pack(pady=(7,0))
            label=tk.Label(card,text="",bg=PANEL,fg=MUTED,font=(USER_FONT,9)); label.pack(pady=(0,7))
            self.network_summary_labels.append((value,label))
        body=tk.Frame(frame,bg=BG); body.pack(fill="both",expand=True,padx=12,pady=8)
        left=tk.Frame(body,bg=PANEL); left.pack(side="left",fill="both",expand=True,padx=(0,5))
        right=tk.Frame(body,bg=PANEL); right.pack(side="right",fill="both",expand=True,padx=(5,0))
        self.lbl(left,"شاخص‌های هر بازیکن",11,GOLD,True).pack(anchor="e",padx=8,pady=7)
        cols=("player","in_strength","out_strength","in_degree","out_degree","between","close","eigen","cluster")
        self.network_metrics_tree=ttk.Treeview(left,columns=cols,show="headings",height=16)
        headings=[("player","بازیکن",130),("in_strength","پاس دریافتی",85),("out_strength","پاس ارسالی",85),("in_degree","ارتباط ورودی",85),("out_degree","ارتباط خروجی",85),("between","واسطه‌گری",85),("close","دسترسی",75),("eigen","نفوذ",75),("cluster","مثلث",75)]
        for col,title,width in headings:
            self.network_metrics_tree.heading(col,text=title)
            self.network_metrics_tree.column(col,width=width,anchor="center",stretch=True)
        self.pack_scrollable(left,self.network_metrics_tree,fill="both",expand=True,padx=7,pady=(0,7))
        self.lbl(right,"ارتباط‌های پرتکرار و دوطرفه",11,GOLD,True).pack(anchor="e",padx=8,pady=7)
        self.network_routes_tree=ttk.Treeview(right,columns=("rank","route","count","share","reverse"),show="headings",height=9)
        for col,title,width in [("rank","رتبه",45),("route","مسیر پاس",190),("count","تعداد",65),("share","سهم",75),("reverse","پاس برگشتی",85)]:
            self.network_routes_tree.heading(col,text=title); self.network_routes_tree.column(col,width=width,anchor="center")
        self.pack_scrollable(right,self.network_routes_tree,fill="both",expand=True,padx=7,pady=(0,5))
        self.network_insights=tk.Text(right,height=8,wrap="word",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",font=(USER_FONT,10),padx=8,pady=8)
        self.network_insights.pack(fill="both",expand=True,padx=7,pady=7)
        self.network_insights.configure(state="disabled")

    def _network_analysis_data(self):
        players=self.match_players()
        ids=[p["id"] for p in players]
        names={p["id"]:f'{p["number"]} - {p["name"]}' if p["number"] else p["name"] for p in players}
        filt=self.network_filter_var.get() if hasattr(self,"network_filter_var") else "صحیح"
        sql="SELECT passer_id,receiver_id,outcome,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=?"
        params=[self.active()]
        if filt in ("صحیح","غلط"):
            sql+=" AND outcome=?"; params.append(filt)
        sql+=" GROUP BY passer_id,receiver_id,outcome"
        records=rows(sql,tuple(params))
        outgoing={i:{} for i in ids}; incoming={i:{} for i in ids}
        for r in records:
            a,b=r["passer_id"],r["receiver_id"]
            if a not in outgoing or b not in incoming: continue
            n=int(r["n"] or 0)
            outgoing[a][b]=outgoing[a].get(b,0)+n
            incoming[b][a]=incoming[b].get(a,0)+n
        return players,ids,names,outgoing,incoming

    def refresh_advanced_network(self):
        if not hasattr(self,"network_metrics_tree"):return
        for tree in (self.network_metrics_tree,self.network_routes_tree):
            for item in tree.get_children():tree.delete(item)
        players,ids,names,outgoing,incoming=self._network_analysis_data()
        n=len(ids); edges=sum(len(v) for v in outgoing.values())
        total=sum(sum(v.values()) for v in outgoing.values())
        possible=n*(n-1)
        density=edges/possible if possible else 0.0
        reciprocal=sum(1 for a in ids for b in outgoing[a] if a<b and outgoing.get(b,{}).get(a,0)>0)
        mutual_pairs=sum(1 for a in ids for b in ids if a<b and outgoing[a].get(b,0)>0 and outgoing[b].get(a,0)>0)
        possible_pairs=n*(n-1)/2
        reciprocity=(2*mutual_pairs/edges) if edges else 0.0
        # Directed Brandes betweenness on the unweighted passing topology.
        bet={v:0.0 for v in ids}
        for source in ids:
            stack=[]; pred={v:[] for v in ids}; sigma={v:0.0 for v in ids}; sigma[source]=1.0
            dist={v:-1 for v in ids}; dist[source]=0; queue=[source]
            for v in queue:
                stack.append(v)
                for w in outgoing[v]:
                    if dist[w]<0:
                        queue.append(w);dist[w]=dist[v]+1
                    if dist[w]==dist[v]+1:
                        sigma[w]+=sigma[v];pred[w].append(v)
            delta={v:0.0 for v in ids}
            while stack:
                w=stack.pop()
                for v in pred[w]:
                    if sigma[w]:delta[v]+=(sigma[v]/sigma[w])*(1+delta[w])
                if w!=source:bet[w]+=delta[w]
        scale=((n-1)*(n-2)) if n>2 else 1
        bet={v:(bet[v]/scale if n>2 else 0.0) for v in ids}
        # Outbound closeness centrality, normalized by reachable players.
        close={}
        for source in ids:
            dist={source:0};queue=[source]
            for v in queue:
                for w in outgoing[v]:
                    if w not in dist:dist[w]=dist[v]+1;queue.append(w)
            reach=len(dist)-1; close[source]=(reach/sum(d for k,d in dist.items() if k!=source)*(reach/(n-1)) if reach and n>1 else 0.0)
        # Weighted incoming eigenvector centrality via power iteration.
        eigen={v:1.0 for v in ids}
        for _ in range(60):
            nxt={v:sum(incoming[v].get(u,0)*eigen[u] for u in ids) for v in ids}
            norm=(sum(x*x for x in nxt.values())**.5) or 1.0
            nxt={v:x/norm for v,x in nxt.items()}
            if max((abs(nxt[v]-eigen[v]) for v in ids),default=0)<1e-8:eigen=nxt;break
            eigen=nxt
        # Clustering on the undirected projection of the directed graph.
        cluster={}
        for v in ids:
            neigh=set(outgoing[v])|set(incoming[v])
            k=len(neigh)
            if k<2:cluster[v]=0.0;continue
            links=sum(1 for a in neigh for b in neigh if a<b and (outgoing[a].get(b,0) or outgoing[b].get(a,0)))
            cluster[v]=links/(k*(k-1)/2)
        in_strength={v:sum(incoming[v].values()) for v in ids}
        out_strength={v:sum(outgoing[v].values()) for v in ids}
        in_degree={v:len(incoming[v]) for v in ids};out_degree={v:len(outgoing[v]) for v in ids}
        max_out=max(out_degree.values(),default=0)
        centralization=(min(1.0,sum(max_out-v for v in out_degree.values())/((n-1)*(n-1))) if n>1 else 0.0)
        stats=[(str(total),"تعداد کل پاس‌ها"),(str(edges),"ارتباط‌های جهت‌دار"),(f"{density*100:.1f}%","تراکم شبکه"),(f"{reciprocity*100:.1f}%","دوطرفه بودن ارتباط"),(f"{centralization*100:.1f}%","تمرکز پاس‌دهی"),(f"{sum(cluster.values())/n*100:.1f}%" if n else "0%","میانگین مثلث‌ها")]
        for (value,label),(widget,caption) in zip(stats,self.network_summary_labels):widget.configure(text=value);caption.configure(text=label)
        for pid in sorted(ids,key=lambda v:(-in_strength[v],-out_strength[v],names[v])):
            self.network_metrics_tree.insert("","end",values=(names[pid],in_strength[pid],out_strength[pid],in_degree[pid],out_degree[pid],f"{bet[pid]:.3f}",f"{close[pid]:.3f}",f"{eigen[pid]:.3f}",f"{cluster[pid]:.3f}"))
        total=max(total,1)
        pairs=[]
        for a in ids:
            for b,count in outgoing[a].items():
                if count>0:pairs.append((a,b,count,outgoing[b].get(a,0)))
        pairs.sort(key=lambda x:(-x[2],names[x[0]],names[x[1]]))
        for rank,(a,b,count,reverse) in enumerate(pairs[:20],1):
            self.network_routes_tree.insert("","end",values=(rank,f"{names[a]} → {names[b]}",count,f"{count/total*100:.1f}%",reverse))
        insights=[]
        if total==0:insights.append("برای این فیلتر هنوز پاس ثبت نشده است.")
        else:
            if ids:
                key=max(ids,key=lambda v:in_strength[v]+out_strength[v])
                recv=max(ids,key=lambda v:in_strength[v])
                passer=max(ids,key=lambda v:out_strength[v])
                bridge=max(ids,key=lambda v:bet[v])
                insights.extend([f"بیشترین مشارکت کلی: {names[key]} ({in_strength[key]+out_strength[key]} مشارکت پاس).",f"بیشترین پاس دریافتی: {names[recv]} ({in_strength[recv]}).",f"بیشترین پاس ارسالی: {names[passer]} ({out_strength[passer]}).",f"بالاترین شاخص واسطه‌گری: {names[bridge]} ({bet[bridge]:.3f})."])
            insights.append("تراکم شبکه، نسبت ارتباط‌های موجود به تمام ارتباط‌های جهت‌دار ممکن است.")
            insights.append("شاخص واسطه‌گری و دسترسی بر پایه کوتاه‌ترین مسیرهای توپ در گراف جهت‌دار محاسبه می‌شوند؛ این شاخص‌ها جایگزین ارزیابی ویدئویی و زمینه تاکتیکی نیستند.")
        self.network_insights.configure(state="normal");self.network_insights.delete("1.0","end");self.network_insights.insert("1.0","\n\n".join(insights));self.network_insights.configure(state="disabled")

    def build_players(self):
        f=self.tabs["players"]; p=tk.Frame(f,bg=PANEL); p.pack(fill="x",padx=10,pady=12)
        self.lbl(p,"افزودن بازیکن به فهرست تیم",14,GOLD,True).pack(anchor="e",padx=14,pady=10)
        r=tk.Frame(p,bg=PANEL); r.pack(fill="x",padx=14,pady=8)
        self.pname=tk.Entry(r,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",font=(USER_FONT,11),width=28)
        self.pnum=tk.Entry(r,justify="center",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",font=(USER_FONT,11),width=10)
        self.lbl(r,"نام").pack(side="right",padx=5); self.pname.pack(side="right",ipady=7,padx=5)
        self.lbl(r,"شماره پیراهن").pack(side="right",padx=5); self.pnum.pack(side="right",ipady=7,padx=5)
        self.player_positions=[
            "دروازه‌بان (GK)",
            "مدافع راست (RB)","مدافع میانی راست (RCB)","مدافع میانی (CB)","مدافع میانی چپ (LCB)","مدافع چپ (LB)",
            "وینگ‌بک راست (RWB)","وینگ‌بک چپ (LWB)",
            "هافبک دفاعی راست (RDM)","هافبک دفاعی مرکزی (CDM)","هافبک دفاعی چپ (LDM)",
            "هافبک میانی راست (RCM)","هافبک میانی مرکزی (CM)","هافبک میانی چپ (LCM)",
            "هافبک راست (RM)","هافبک چپ (LM)",
            "هافبک هجومی راست (RAM)","هافبک هجومی مرکزی (CAM)","هافبک هجومی چپ (LAM)",
            "وینگر راست (RW)","وینگر چپ (LW)",
            "مهاجم کناری راست (RF)","مهاجم سایه (SS)","مهاجم کناری چپ (LF)",
            "مهاجم مرکزی (CF)","مهاجم نوک (ST)","مهاجم کاذب (False 9)",
            "تعیین نشده"
        ]
        self.new_player_position= tk.StringVar(value="تعیین نشده")
        self.lbl(r,"پست بازیکن").pack(side="right",padx=5)
        ttk.Combobox(r,textvariable=self.new_player_position,values=self.player_positions,state="readonly",width=17,justify="right").pack(side="right",padx=5,ipady=4)
        self.btn(r,"افزودن بازیکن",self.add_player,True).pack(side="right",padx=10)
        self.btn(r,"چسباندن از Excel",self.paste_players_from_excel).pack(side="right",padx=4)
        self.btn(r,"ورود فایل",lambda:self.import_excel_file("players")).pack(side="right",padx=4)
        searchbar=tk.Frame(f,bg=BG); searchbar.pack(fill="x",padx=18,pady=(4,0))
        self.player_search=tk.StringVar()
        self.player_search.trace_add("write",lambda *_:self.refresh_player_tree())
        self.lbl(searchbar,"جستجوی نام بازیکن",10,MUTED).pack(side="right",padx=5)
        tk.Entry(searchbar,textvariable=self.player_search,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=28).pack(side="right",ipady=5)
        self.lbl(f,"برای انتخاب چند بازیکن: کلیک چپ را نگه دار و روی ردیف‌ها بکش؛ Ctrl و Shift هم قابل استفاده‌اند.",9,MUTED).pack(anchor="e",padx=20,pady=(4,0))
        self.player_tree=ttk.Treeview(f,columns=("num","name","position","inmatch"),show="headings",selectmode="extended")
        self._player_drag_anchor=None; self._player_drag_active=False
        self.player_tree.bind("<ButtonPress-1>",self._player_drag_start,add="+")
        self.player_tree.bind("<B1-Motion>",self._player_drag_motion,add="+")
        self.player_tree.bind("<ButtonRelease-1>",self._player_drag_end,add="+")
        for c,t,w in [("num","شماره",90),("name","نام بازیکن",220),("position","پست",170),("inmatch","عضو مسابقه فعال",150)]:
            self.player_tree.heading(c,text=t); self.player_tree.column(c,width=w,anchor="center")
        self.pack_scrollable(f,self.player_tree,fill="both",expand=True,padx=18,pady=10)
        actions=tk.Frame(f,bg=BG); actions.pack(fill="x",padx=18,pady=6)
        self.btn(actions,"↑ جابه‌جایی به بالا",lambda:self.move_player(-1)).pack(side="right",padx=5)
        self.btn(actions,"↓ جابه‌جایی به پایین",lambda:self.move_player(1)).pack(side="right",padx=5)
        self.btn(actions,"افزودن به مسابقه فعال",self.add_to_match).pack(side="right",padx=5)
        self.btn(actions,"حذف از مسابقه فعال",self.remove_from_match).pack(side="right",padx=5)
        self.edit_player_position=tk.StringVar(value="تعیین نشده")
        ttk.Combobox(actions,textvariable=self.edit_player_position,values=self.player_positions,state="readonly",width=17,justify="right").pack(side="right",padx=6)
        self.btn(actions,"ثبت پست برای انتخاب‌ها",self.update_player_position,True).pack(side="right",padx=5)
        self.btn(actions,"ویرایش گروهی چند بازیکن",self.bulk_edit_players).pack(side="right",padx=5)
    def _player_drag_start(self,event):
        row=self.player_tree.identify_row(event.y)
        self._player_drag_anchor=row or None
        self._player_drag_active=False

    def _player_drag_motion(self,event):
        if not self._player_drag_anchor:return
        row=self.player_tree.identify_row(event.y)
        if not row:return
        children=list(self.player_tree.get_children(""))
        try:a=children.index(self._player_drag_anchor); b=children.index(row)
        except ValueError:return
        if a==b and not self._player_drag_active:return
        lo,hi=sorted((a,b))
        self.player_tree.selection_set(children[lo:hi+1])
        self.player_tree.focus(row)
        self._player_drag_active=True

    def _player_drag_end(self,event=None):
        self._player_drag_anchor=None
        self._player_drag_active=False

    def build_matches(self):
        f=self.tabs["matches"]; top=tk.Frame(f,bg=PANEL); top.pack(fill="x",padx=10,pady=12)
        self.lbl(top,"ساخت مسابقه جدید",14,GOLD,True).pack(anchor="e",padx=14,pady=10)
        r=tk.Frame(top,bg=PANEL); r.pack(fill="x",padx=14,pady=8)
        self.mtitle=tk.Entry(r,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=22)
        self.mopp=tk.Entry(r,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=20)
        self.mdate=tk.Entry(r,justify="center",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=16); self.mdate.insert(0,date.today().isoformat())
        for title,w in [("عنوان مسابقه",self.mtitle),("حریف",self.mopp),("تاریخ شمسی یا میلادی",self.mdate)]:
            self.lbl(r,title).pack(side="right",padx=4); w.pack(side="right",ipady=6,padx=5)
        self.btn(r,"ایجاد مسابقه",self.create_match,True).pack(side="right",padx=10)
        self.btn(r,"ورود مسابقات از فایل",lambda:self.import_excel_file("matches")).pack(side="right",padx=4)
        self.btn(f,"حذف مسابقه فعال",self.delete_match).pack(anchor="e",padx=18,pady=(2,8))
        self.lbl(f,"گزارش و خروجی مسابقه فعال",13,GOLD,True).pack(anchor="e",padx=18,pady=8)
        self.btn(f,"ذخیره گزارش PDF",self.export_pdf).pack(anchor="e",padx=18,pady=5)
        backupbar=tk.Frame(f,bg=BG); backupbar.pack(anchor="e",padx=18,pady=5)
        self.btn(backupbar,"پشتیبان‌گیری دستی Ctrl+S",self.backup).pack(side="right",padx=4)
        self.btn(backupbar,"بازیابی پشتیبان",self.restore_backup).pack(side="right",padx=4)
        self.lbl(f,"فهرست مسابقات مشاهده‌شده و مسابقات ثبت‌شده",13,GOLD,True).pack(anchor="e",padx=18,pady=(16,5))
        msearch=tk.Frame(f,bg=BG); msearch.pack(fill="x",padx=18,pady=4)
        self.match_search=tk.StringVar()
        self.match_search.trace_add("write",lambda *_:self.refresh_match_list())
        self.lbl(msearch,"جستجو (عنوان، حریف یا تاریخ)",9,MUTED).pack(side="right",padx=5)
        tk.Entry(msearch,textvariable=self.match_search,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat",width=30).pack(side="right",ipady=5)
        self.watched_only=tk.BooleanVar(value=False)
        tk.Checkbutton(msearch,text="فقط بازی‌های دیده‌شده",variable=self.watched_only,command=self.refresh_match_list,bg=BG,fg=FG,selectcolor=PANEL2,activebackground=BG,activeforeground=FG).pack(side="right",padx=12)
        self.match_tree=ttk.Treeview(f,columns=("date","title","opponent","watched"),show="headings",height=7)
        for col,txt,wid in [("date","تاریخ میلادی | شمسی",190),("title","عنوان مسابقه",230),("opponent","حریف",180),("watched","وضعیت مشاهده",130)]:
            self.match_tree.heading(col,text=txt); self.match_tree.column(col,width=wid,anchor="center")
        self.pack_scrollable(f,self.match_tree,fill="both",expand=True,padx=18,pady=5)
        actions=tk.Frame(f,bg=BG); actions.pack(fill="x",padx=18,pady=4)
        self.btn(actions,"ویرایش مسابقه انتخاب‌شده",self.edit_match,True).pack(side="right",padx=5)
        self.btn(actions,"علامت‌گذاری به‌عنوان دیده‌شده",lambda:self.set_watched(1)).pack(side="right",padx=5)
        self.btn(actions,"علامت‌گذاری به‌عنوان دیده‌نشده",lambda:self.set_watched(0)).pack(side="right",padx=5)
        self.lbl(f,f"محل ذخیره خودکار داده‌ها: {DB}",9,MUTED).pack(anchor="w",padx=18,pady=10)
    def match_players(self):
        return rows("""SELECT p.* FROM players p JOIN match_players mp ON mp.player_id=p.id WHERE mp.match_id=? ORDER BY CAST(p.number AS INTEGER),p.id""",(self.active(),))
    def refresh(self):
        if not self.active(): return
        ps=self.match_players(); names=[f'{p["number"]} - {p["name"]}' if p["number"] else p["name"] for p in ps]
        if hasattr(self,"manual_object_combo"):
            self.refresh_manual_player_options()
        self.passer["values"]=names; self.receiver["values"]=names
        if hasattr(self,"player_tree"): self.refresh_player_tree()
        if hasattr(self,"position_player"): self.position_player["values"]=names
        self.refresh_stats(); self.refresh_recent(); self.refresh_matrix(); self.draw_network()
        if hasattr(self,"route_tree"): self.refresh_top_routes()
        if hasattr(self,"event_tree"): self.refresh_timeline()
        if hasattr(self,"compare_list"): self.refresh_compare_players()
        if hasattr(self,"pitch_heat"):self.refresh_pitch_analysis()
        if hasattr(self,"network_metrics_tree"): self.refresh_advanced_network()
        if hasattr(self,"match_tree"): self.refresh_match_list()
    def refresh_player_tree(self):
        if not hasattr(self,"player_tree"): return
        for x in self.player_tree.get_children(): self.player_tree.delete(x)
        mids={p["id"] for p in self.match_players()}
        q=self.player_search.get().strip().casefold() if hasattr(self,"player_search") else ""
        for p in rows("SELECT p.* FROM players p LEFT JOIN player_list_order o ON o.player_id=p.id ORDER BY COALESCE(o.sort_order,999999),CAST(p.number AS INTEGER),p.id"):
            if q and q not in p["name"].casefold() and q not in str(p["number"]).casefold(): continue
            self.player_tree.insert("","end",iid=str(p["id"]),values=(p["number"],p["name"],p["position"],"بله" if p["id"] in mids else "خیر"))
    def refresh_match_list(self):
        if not hasattr(self,"match_tree"): return
        for x in self.match_tree.get_children(): self.match_tree.delete(x)
        q=self.match_search.get().strip().casefold() if hasattr(self,"match_search") else ""
        only=self.watched_only.get() if hasattr(self,"watched_only") else False
        for m in rows("SELECT * FROM matches ORDER BY match_date DESC,id DESC"):
            if only and not m["watched"]: continue
            hay=" ".join([m["title"] or "",m["opponent"] or "",m["match_date"] or ""]).casefold()
            if q and q not in hay: continue
            self.match_tree.insert("","end",iid=str(m["id"]),values=(format_dual_date(m["match_date"]),m["title"],m["opponent"],"دیده‌شده" if m["watched"] else "دیده‌نشده"))
    def set_watched(self,value):
        sel=self.match_tree.selection()
        if not sel: messagebox.showinfo("انتخاب مسابقه","ابتدا یک مسابقه از فهرست انتخاب کن."); return
        with connect() as c: c.execute("UPDATE matches SET watched=? WHERE id=?",(int(value),int(sel[0])))
        self.refresh_match_list(); self.load_matches()
    def add_player(self):
        n=self.pname.get().strip(); num=self.pnum.get().strip()
        if not n: messagebox.showwarning("نام بازیکن","نام را وارد کن."); return
        try:
            # Keep player creation and match membership in one transaction so one Undo reverses both.
            with connect() as c:
                cur=c.execute("INSERT INTO players(name,number,position) VALUES(?,?,?)",(n,num,self.new_player_position.get()))
                pid=cur.lastrowid
                c.execute("INSERT OR IGNORE INTO match_players(match_id,player_id) VALUES(?,?)",(self.active(),pid))
        except sqlite3.IntegrityError: messagebox.showerror("تکراری","این بازیکن قبلاً ثبت شده است."); return
        self.pname.delete(0,"end"); self.pnum.delete(0,"end"); self.new_player_position.set("تعیین نشده"); self.refresh()
    def _read_excel_file(self, path):
        """Read first worksheet or CSV/TSV into a list of string rows."""
        ext=os.path.splitext(path)[1].lower()
        if ext in (".csv",".tsv",".txt"):
            with open(path,"r",encoding="utf-8-sig",newline="") as f:
                sample=f.read(4096); f.seek(0)
                dialect=csv.excel_tab if ext==".tsv" or "\t" in sample else csv.excel
                return [[str(v).strip() for v in row] for row in csv.reader(f,dialect)]
        if ext in (".xlsx",".xlsm"):
            try: from openpyxl import load_workbook
            except ImportError: raise RuntimeError("برای خواندن فایل Excel دستور زیر را اجرا کن:\npython -m pip install openpyxl")
            wb=load_workbook(path,read_only=True,data_only=True)
            ws=wb.active
            data=[[str(v).strip() if v is not None else "" for v in row] for row in ws.iter_rows(values_only=True)]
            wb.close()
            return data
        raise ValueError("فرمت پشتیبانی‌شده: .xlsx، .xlsm، .csv یا .tsv")

    def import_excel_file(self, section):
        """Import a workbook/CSV directly, without requiring copy/paste."""
        path=filedialog.askopenfilename(title="انتخاب فایل Excel یا CSV",
            filetypes=[("Excel / CSV","*.xlsx *.xlsm *.csv *.tsv"),("همه فایل‌ها","*.*")])
        if not path:return
        try: data=self._read_excel_file(path)
        except Exception as e:
            messagebox.showerror("خواندن فایل",str(e));return
        data=[row for row in data if any(str(cell).strip() for cell in row)]
        if not data:
            messagebox.showwarning("فایل خالی","فایل انتخاب‌شده ردیف قابل‌خواندن ندارد.");return
        # Feed file rows directly into shared validators; preserve system clipboard.
        handlers={"players":self.paste_players_from_excel,"passes":self.import_passes_from_excel,
                  "matrix":self.import_matrix_from_excel,"events":self.import_events_from_excel,
                  "matches":self.import_matches_from_excel}
        if section not in handlers:
            messagebox.showerror("ورود از فایل","بخش انتخاب‌شده برای ورود پشتیبانی نمی‌شود.",parent=self)
            return
        self._pending_import_rows=data
        try:
            handlers[section]()
        except Exception as e:
            messagebox.showerror("ورود از فایل",f"ورود فایل انجام نشد:\n{e}",parent=self)
        finally:
            self._pending_import_rows=None

    def import_matrix_from_excel(self):
        """Import a square passer/receiver matrix copied from Excel.

        Expected layout: first row contains receiver names; first column of
        following rows contains passer names. Cells may contain "2 / 1"
        (successful / unsuccessful) or a single successful-pass count.
        """
        pending = getattr(self, "_pending_import_rows", None)
        if pending is not None:
            data = pending
        else:
            try:
                raw = self.clipboard_get()
            except Exception:
                messagebox.showwarning("ورود ماتریس", "ابتدا ماتریس را از Excel کپی کن.")
                return
            data = [line.split("\t") for line in raw.splitlines() if line.strip()]
        if len(data) < 2 or len(data[0]) < 2:
            messagebox.showwarning("ورود ماتریس", "ساختار ماتریس کامل نیست؛ سطر اول باید نام گیرنده‌ها و ستون اول نام پاس‌دهنده‌ها باشد.")
            return

        players = self.match_players()
        lookup = {}
        for player in players:
            name = str(player["name"]).strip().casefold()
            lookup[name] = int(player["id"])
            display = (f'{player["number"]} - {player["name"]}' if player["number"] else player["name"]).strip().casefold()
            lookup[display] = int(player["id"])
        if not lookup:
            messagebox.showwarning("ورود ماتریس", "برای مسابقه فعال بازیکنی ثبت نشده است.")
            return

        def clean(value):
            return normalize_digits(str(value or "")).strip().casefold()

        headers = [lookup.get(clean(v)) for v in data[0][1:]]
        if not any(headers):
            messagebox.showwarning("ورود ماتریس", "نام بازیکنان در سطر اول با فهرست بازیکنان مسابقه مطابقت ندارد.")
            return

        added_ok = added_bad = 0
        skipped = []
        now = datetime.now().isoformat(timespec="seconds")
        with connect() as conn:
            for row_no, row in enumerate(data[1:], 2):
                if not row or not str(row[0]).strip():
                    continue
                passer = lookup.get(clean(row[0]))
                if not passer:
                    skipped.append(f"ردیف {row_no}: پاس‌دهنده شناخته نشد.")
                    continue
                for col, receiver in enumerate(headers, 1):
                    if receiver is None or receiver == passer or col >= len(row):
                        continue
                    value = clean(row[col])
                    if value in ("", "-", "—", "0", "0/0", "0 / 0"):
                        continue
                    parts = [x.strip() for x in value.replace("\\", "/").split("/")]
                    try:
                        ok_count = int(parts[0]) if parts[0] else 0
                        bad_count = int(parts[1]) if len(parts) > 1 and parts[1] else 0
                        if len(parts) > 2 or min(ok_count, bad_count) < 0 or ok_count + bad_count > 10000:
                            raise ValueError
                    except ValueError:
                        skipped.append(f"ردیف {row_no}، ستون {col+1}: تعداد نامعتبر است.")
                        continue
                    for outcome, quantity in (("صحیح", ok_count), ("غلط", bad_count)):
                        if quantity:
                            conn.execute("""INSERT INTO passes
                                (match_id,passer_id,receiver_id,outcome,length,created_at,quantity)
                                VALUES(?,?,?,?,?,?,?)""",
                                (self.active(), passer, receiver, outcome, "کوتاه", now, quantity))
                            if outcome == "صحیح": added_ok += quantity
                            else: added_bad += quantity
        self.refresh()
        messagebox.showinfo("ورود ماتریس", f"ورود ماتریس انجام شد.\nپاس صحیح: {added_ok}\nپاس غلط: {added_bad}" + ("\n\nردیف‌های نیازمند بررسی:\n" + "\n".join(skipped[:10]) if skipped else ""))

    def import_matches_from_excel(self):
        data=self._excel_clipboard_rows("ورود مسابقات از Excel")
        if not data:return
        m=self._excel_header_map(data[0]);header=(m["title"] is not None and m["date"] is not None)
        if not header:
            m={"title":0,"opponent":1,"date":2}
        else:
            data=data[1:]
        added=0;skipped=[]
        with connect() as c:
            for n,row in enumerate(data,1):
                title=self._excel_cell(row,m,"title");opp=self._excel_cell(row,m,"opponent");dt=self._excel_cell(row,m,"date")
                if not title or not dt:skipped.append(f"ردیف {n}: عنوان یا تاریخ خالی");continue
                try:dt=parse_match_date(normalize_digits(dt))
                except Exception:skipped.append(f"ردیف {n}: تاریخ نامعتبر");continue
                c.execute("INSERT INTO matches(title,match_date,opponent) VALUES(?,?,?)",(title,dt,opp));added+=1
        self.load_matches();messagebox.showinfo("ورود مسابقات",f"{added} مسابقه اضافه شد."+("\n"+"\n".join(skipped[:8]) if skipped else ""))

    def import_events_from_excel(self):
        data=self._excel_clipboard_rows("ورود رویدادها از Excel")
        if not data:return
        m=self._excel_header_map(data[0]);header=m["minute"] is not None and m["title"] is not None
        if not header:m={"minute":0,"title":1,"description":2,"video_time":3}
        else:data=data[1:]
        added=0;skipped=[]
        with connect() as c:
            for n,row in enumerate(data,1):
                try:minute=int(normalize_digits(self._excel_cell(row,m,"minute")))
                except ValueError:skipped.append(f"ردیف {n}: دقیقه نامعتبر");continue
                title=self._excel_cell(row,m,"title");desc=self._excel_cell(row,m,"description");vtime=self._excel_cell(row,m,"video_time")
                if not title or not 0<=minute<=150:skipped.append(f"ردیف {n}: عنوان یا دقیقه نامعتبر");continue
                c.execute("INSERT INTO match_events(match_id,minute,title,description,video_time,video_path,created_at) VALUES(?,?,?,?,?,?,?)",(self.active(),minute,title,desc,vtime,"",datetime.now().isoformat(timespec="seconds")));added+=1
        self.refresh_timeline();messagebox.showinfo("ورود رویدادها",f"{added} رویداد اضافه شد."+("\n"+"\n".join(skipped[:8]) if skipped else ""))

    def paste_players_from_excel(self):
        """Import copied spreadsheet rows: name [tab] shirt number [tab] position."""
        try: raw=self.clipboard_get()
        except Exception:
            messagebox.showwarning("ورود از Excel","ابتدا ردیف‌های بازیکنان را در Excel کپی کن."); return
        lines=[line for line in raw.splitlines() if line.strip()]
        if not lines:
            messagebox.showwarning("ورود از Excel","محتوای قابل‌ورودی در کلیپ‌بورد نیست."); return
        # Accept a header row and common Persian/English column names.
        rows_in=[line.split("\t") for line in lines]
        header=[x.strip().lower() for x in rows_in[0]]
        has_header=any(x in header for x in ("نام","نام بازیکن","name","player","شماره","number","position","پست"))
        if has_header:
            rows_in=rows_in[1:]
            name_i=next((i for i,x in enumerate(header) if x in ("نام","نام بازیکن","name","player")),0)
            num_i=next((i for i,x in enumerate(header) if x in ("شماره","شماره پیراهن","number","shirt")),1)
            pos_i=next((i for i,x in enumerate(header) if x in ("پست","position","role")),2)
        else: name_i,num_i,pos_i=0,1,2
        valid=set(self.player_positions); added=0; skipped=[]
        with connect() as c:
            for n,line in enumerate(rows_in, start=2 if has_header else 1):
                if not line or not line[0].strip(): continue
                name=line[name_i].strip() if name_i<len(line) else ""
                number=line[num_i].strip() if num_i<len(line) else ""
                position=line[pos_i].strip() if pos_i<len(line) else "تعیین نشده"
                if position not in valid: position="تعیین نشده"
                try:
                    cur=c.execute("INSERT INTO players(name,number,position) VALUES(?,?,?)",(name,number,position))
                    c.execute("INSERT OR IGNORE INTO match_players VALUES(?,?)",(self.active(),cur.lastrowid)); added+=1
                except sqlite3.IntegrityError: skipped.append(name)
        self.refresh()
        messagebox.showinfo("ورود از Excel",f"به مسابقه فعال اضافه شد: {added} بازیکن"+(f"\nردشده (تکراری یا نامعتبر): {', '.join(skipped[:10])}" if skipped else ""))

    def move_player(self, direction):
        sel=self.player_tree.selection()
        if not sel:return
        allrows=rows("SELECT p.id FROM players p LEFT JOIN player_list_order o ON o.player_id=p.id ORDER BY COALESCE(o.sort_order,999999),CAST(p.number AS INTEGER),p.id")
        ids=[r["id"] for r in allrows]; pid=int(sel[0])
        if pid not in ids:return
        idx=ids.index(pid); target=idx+direction
        if target<0 or target>=len(ids):return
        ids[idx],ids[target]=ids[target],ids[idx]
        with connect() as c:
            for order,player_id in enumerate(ids):
                c.execute("INSERT INTO player_list_order(player_id,sort_order) VALUES(?,?) ON CONFLICT(player_id) DO UPDATE SET sort_order=excluded.sort_order",(player_id,order))
        self.refresh_player_tree(); self.player_tree.selection_set(str(pid)); self.player_tree.see(str(pid))

    def _selected_player_ids(self):
        return [int(x) for x in self.player_tree.selection()] if hasattr(self,"player_tree") else []

    def update_player_position(self):
        ids=self._selected_player_ids()
        if not ids:
            messagebox.showinfo("انتخاب بازیکن","ابتدا یک یا چند بازیکن را انتخاب کن."); return
        pos=self.edit_player_position.get()
        with connect() as c:
            c.executemany("UPDATE players SET position=? WHERE id=?",[(pos,pid) for pid in ids])
        self.refresh_player_tree()
        messagebox.showinfo("پست بازیکنان",f"پست {len(ids)} بازیکن به «{pos}» تغییر کرد.")

    def bulk_edit_players(self):
        ids=self._selected_player_ids()
        if not ids:
            messagebox.showinfo("ویرایش گروهی","ابتدا یک یا چند بازیکن را با Ctrl یا Shift انتخاب کن."); return
        win=tk.Toplevel(self); win.title("ویرایش گروهی بازیکنان"); win.configure(bg=BG); win.transient(self); win.grab_set()
        tk.Label(win,text=f"ویرایش {len(ids)} بازیکن انتخاب‌شده",bg=BG,fg=GOLD,font=(USER_FONT,12,"bold")).pack(anchor="e",padx=14,pady=10)
        pos_var=tk.StringVar(value="بدون تغییر")
        tk.Label(win,text="تغییر پست",bg=BG,fg=FG).pack(anchor="e",padx=14)
        ttk.Combobox(win,textvariable=pos_var,state="readonly",values=["بدون تغییر"]+self.player_positions,width=25,justify="right").pack(padx=14,pady=5)
        member_var=tk.StringVar(value="بدون تغییر")
        tk.Label(win,text="عضویت در مسابقه فعال",bg=BG,fg=FG).pack(anchor="e",padx=14,pady=(8,0))
        ttk.Combobox(win,textvariable=member_var,state="readonly",values=["بدون تغییر","افزودن به مسابقه","حذف از مسابقه"],width=25,justify="right").pack(padx=14,pady=5)
        def apply():
            pos=pos_var.get(); membership=member_var.get(); mid=self.active()
            with connect() as c:
                if pos!="بدون تغییر":
                    c.executemany("UPDATE players SET position=? WHERE id=?",[(pos,pid) for pid in ids])
                if membership=="افزودن به مسابقه":
                    c.executemany("INSERT OR IGNORE INTO match_players(match_id,player_id) VALUES(?,?)",[(mid,pid) for pid in ids])
                elif membership=="حذف از مسابقه":
                    for pid in ids:
                        c.execute("DELETE FROM passes WHERE match_id=? AND (passer_id=? OR receiver_id=?)",(mid,pid,pid))
                        c.execute("DELETE FROM player_positions WHERE match_id=? AND player_id=?",(mid,pid))
                        c.execute("DELETE FROM match_players WHERE match_id=? AND player_id=?",(mid,pid))
            win.destroy(); self.refresh()
            messagebox.showinfo("ویرایش گروهی",f"ویرایش گروهی {len(ids)} بازیکن انجام شد.")
        row=tk.Frame(win,bg=BG); row.pack(fill="x",padx=14,pady=12)
        self.btn(row,"اعمال تغییرات",apply,True).pack(side="right",padx=5)
        self.btn(row,"انصراف",win.destroy).pack(side="right",padx=5)

    def add_to_match(self):
        sel=self._selected_player_ids()
        if not sel: return
        with connect() as c:
            c.executemany("INSERT OR IGNORE INTO match_players(match_id,player_id) VALUES(?,?)",[(self.active(),pid) for pid in sel])
        self.refresh()

    def remove_from_match(self):
        sel=self._selected_player_ids()
        if not sel: return
        if messagebox.askyesno("حذف از مسابقه",f"{len(sel)} بازیکن از مسابقه فعال حذف شوند؟ پاس‌ها و جایگاه‌های مربوط به آن‌ها در همین مسابقه نیز حذف می‌شود."):
            with connect() as c:
                for pid in sel:
                    c.execute("DELETE FROM passes WHERE match_id=? AND (passer_id=? OR receiver_id=?)",(self.active(),pid,pid))
                    c.execute("DELETE FROM player_positions WHERE match_id=? AND player_id=?",(self.active(),pid))
                    c.execute("DELETE FROM match_players WHERE match_id=? AND player_id=?",(self.active(),pid))
            self.refresh()

    def import_passes_from_excel(self):
        """Import pass rows from copied Excel cells or rows supplied by file import."""
        pending = getattr(self, "_pending_import_rows", None)
        if pending is not None:
            data = pending
        else:
            try:
                raw = self.clipboard_get()
            except Exception:
                messagebox.showwarning("ورود از Excel", "ابتدا ردیف‌های پاس را در Excel کپی کن.")
                return
            data = [line.split("\\t") for line in raw.splitlines() if line.strip()]
        if not data:
            messagebox.showwarning("ورود از Excel", "هیچ ردیف قابل‌خواندنی پیدا نشد.")
            return

        def norm(value):
            value = normalize_digits(str(value or "")).strip().casefold()
            return re.sub(r"[\\s_\\-]+", "", value)

        aliases = {
            "passer": {"پاسدهنده", "پاسزن", "ارسالکننده", "passer", "from", "sender", "بازیکن"},
            "receiver": {"پاسگیرنده", "گیرنده", "دریافتکننده", "receiver", "to", "target"},
            "outcome": {"نتیجه", "موفقیت", "صحیحغلط", "outcome", "result", "status"},
            "length": {"طولپاس", "نوعطول", "کوتاهبلند", "length", "passlength"},
            "pass_type": {"جهتپاس", "نوعپاس", "direction", "passtype"},
            "quantity": {"تعداد", "تعدادپاس", "quantity", "count"},
            "start_x": {"شروعx", "xشروع", "startx"},
            "start_y": {"شروعy", "yشروع", "starty"},
            "end_x": {"پایانx", "xپایان", "endx"},
            "end_y": {"پایانy", "yپایان", "endy"},
        }
        header = [norm(x) for x in data[0]]
        indexes = {}
        for key, names in aliases.items():
            indexes[key] = next((i for i, value in enumerate(header) if value in names), None)
        has_header = indexes["passer"] is not None and indexes["receiver"] is not None
        if not has_header:
            indexes = {"passer": 0, "receiver": 1, "outcome": 2, "length": 3,
                       "pass_type": 4, "quantity": 5, "start_x": 6, "start_y": 7,
                       "end_x": 8, "end_y": 9}
        else:
            data = data[1:]

        players = self.match_players()
        lookup = {}
        for player in players:
            name = str(player["name"]).strip().casefold()
            display = (f'{player["number"]} - {player["name"]}' if player["number"] else player["name"]).strip().casefold()
            lookup[name] = player["id"]
            lookup[display] = player["id"]

        def cell(row, key, default=""):
            idx = indexes.get(key)
            return str(row[idx]).strip() if idx is not None and idx < len(row) and row[idx] is not None else default

        added, skipped = 0, []
        valid_outcomes = {"صحیح", "غلط"}
        valid_lengths = {"کوتاه", "بلند"}
        valid_types = {"عمقی", "عرضی", "رو به جلو", "رو به عقب"}
        with connect() as conn:
            for row_no, row in enumerate(data, 2 if has_header else 1):
                if not any(str(v).strip() for v in row):
                    continue
                passer = lookup.get(cell(row, "passer").casefold())
                receiver = lookup.get(cell(row, "receiver").casefold())
                if not passer or not receiver or passer == receiver:
                    skipped.append(f"ردیف {row_no}: نام پاس‌دهنده/گیرنده نامعتبر است.")
                    continue
                outcome = cell(row, "outcome", "صحیح") or "صحیح"
                length = cell(row, "length", "کوتاه") or "کوتاه"
                pass_type = cell(row, "pass_type", "رو به جلو") or "رو به جلو"
                if outcome not in valid_outcomes or length not in valid_lengths or pass_type not in valid_types:
                    skipped.append(f"ردیف {row_no}: نتیجه، طول یا جهت پاس نامعتبر است.")
                    continue
                try:
                    quantity = int(normalize_digits(cell(row, "quantity", "1") or "1"))
                    if not 1 <= quantity <= 10000:
                        raise ValueError
                except ValueError:
                    skipped.append(f"ردیف {row_no}: تعداد باید بین ۱ تا ۱۰۰۰۰ باشد.")
                    continue
                coords = []
                coord_error = False
                for key in ("start_x", "start_y", "end_x", "end_y"):
                    raw_value = cell(row, key)
                    if raw_value == "":
                        coords.append(None)
                    else:
                        try:
                            val = float(normalize_digits(raw_value).replace(",", "."))
                            if not 0 <= val <= 1:
                                raise ValueError
                            coords.append(val)
                        except ValueError:
                            coord_error = True
                            break
                if coord_error:
                    skipped.append(f"ردیف {row_no}: مختصات باید عددی بین ۰ تا ۱ باشند.")
                    continue
                conn.execute("""INSERT INTO passes(match_id,passer_id,receiver_id,outcome,length,created_at,
                    start_x,start_y,end_x,end_y,pass_type,quantity)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (self.active(), passer, receiver, outcome, length,
                     datetime.now().strftime("%H:%M:%S"), *coords, pass_type, quantity))
                added += 1
        self.refresh()
        messagebox.showinfo("ورود پاس‌ها",
            f"{added} ردیف پاس اضافه شد." +
            (("\\n" + "\\n".join(skipped[:10])) if skipped else ""))

    def add_pass(self):
        ps=self.match_players()
        passer_text=self.passer.get().strip(); receiver_text=self.receiver.get().strip()
        def find_player_index(value):
            if not value:return -1
            for i,p in enumerate(ps):
                display=f'{p["number"]} - {p["name"]}' if p["number"] else p["name"]
                if value.casefold() in (display.casefold(),p["name"].casefold()):return i
            return -1
        a=find_player_index(passer_text); b=find_player_index(receiver_text)
        if a<0 or b<0: messagebox.showwarning("انتخاب بازیکن","نام پاس‌دهنده و پاس‌گیرنده را از فهرست انتخاب یا دقیقاً وارد/پیست کن."); return
        if a==b: messagebox.showwarning("انتخاب نامعتبر","پاس‌دهنده و گیرنده باید متفاوت باشند."); return
        try: quantity=int(normalize_digits(self.pass_quantity.get().strip()))
        except (ValueError,AttributeError): quantity=0
        if quantity<1 or quantity>10000:
            messagebox.showwarning("تعداد نامعتبر","تعداد باید عدد صحیح بین ۱ تا ۱۰۰۰۰ باشد."); return
        coords=getattr(self,"pass_coords",None) or (None,None,None,None)
        with connect() as c:
            c.execute("""INSERT INTO passes(match_id,passer_id,receiver_id,outcome,length,created_at,
                start_x,start_y,end_x,end_y,pass_type,quantity) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                (self.active(),ps[a]["id"],ps[b]["id"],self.outcome.get(),self.length.get(),
                 datetime.now().strftime("%H:%M:%S"),*coords,self.pass_type.get(),quantity))
        self.pass_coords=None
        self.pass_quantity.set("1")
        if hasattr(self,"coord_label"): self.coord_label.set("موقعیت پاس: انتخاب نشده")
        self.refresh()

    def edit_pass(self):
        sel=self.recent.selection()
        if not sel:
            messagebox.showinfo("ویرایش رویداد","ابتدا یک رویداد از فهرست انتخاب کن."); return
        r=rows("SELECT * FROM passes WHERE id=?",(int(sel[0]),))
        if not r:return
        r=r[0]; win=tk.Toplevel(self); win.title("ویرایش رویداد پاس"); win.configure(bg=PANEL); win.transient(self); win.grab_set()
        fields={}
        specs=[("پاس‌دهنده","passer_id",[ (p["id"],p["name"]) for p in self.match_players()]),
               ("پاس‌گیرنده","receiver_id",[(p["id"],p["name"]) for p in self.match_players()])]
        for label,key,opts in specs:
            self.lbl(win,label).pack(anchor="e",padx=12,pady=(8,2))
            cb=ttk.Combobox(win,state="readonly",width=32,justify="right",values=[f"{i} | {n}" for i,n in opts]); cb.pack(padx=12)
            cb.set(next((f'{i} | {n}' for i,n in opts if i==r[key]),"")); fields[key]=cb
        for label,key,values in [("نتیجه","outcome",["صحیح","غلط"]),("طول پاس","length",["کوتاه","بلند"]),("جهت پاس","pass_type",["عمقی","عرضی","رو به جلو","رو به عقب"])]:
            self.lbl(win,label).pack(anchor="e",padx=12,pady=(8,2))
            cb=ttk.Combobox(win,state="readonly",width=32,justify="right",values=values); cb.pack(padx=12); cb.set(r[key] or values[0]); fields[key]=cb
        self.lbl(win,"تعداد (۱ تا ۱۰۰۰۰)").pack(anchor="e",padx=12,pady=(8,2))
        qty=tk.Entry(win,justify="center"); qty.insert(0,str(r["quantity"] or 1)); qty.pack(padx=12)
        coord_entries=[]
        self.lbl(win,"مختصات زمین (۰ تا ۱؛ خالی = پاک‌کردن مختصات)").pack(anchor="e",padx=12,pady=(8,2))
        coord_row=tk.Frame(win,bg=PANEL); coord_row.pack(padx=12,pady=2)
        for key,caption in (("start_x","X شروع"),("start_y","Y شروع"),("end_x","X پایان"),("end_y","Y پایان")):
            cell=tk.Frame(coord_row,bg=PANEL); cell.pack(side="right",padx=3)
            self.lbl(cell,caption,9).pack()
            entry=tk.Entry(cell,width=8,justify="center")
            if r[key] is not None: entry.insert(0,str(r[key]))
            entry.pack(); coord_entries.append(entry)
        def save():
            try:
                a=int(fields["passer_id"].get().split(" | ",1)[0]); b=int(fields["receiver_id"].get().split(" | ",1)[0]); q=int(normalize_digits(qty.get().strip()))
                if a==b or not 1<=q<=10000: raise ValueError
                raw_coords=[normalize_digits(e.get().strip()) for e in coord_entries]
                if all(not value for value in raw_coords): coords=(None,None,None,None)
                elif any(not value for value in raw_coords): raise ValueError
                else:
                    coords=tuple(float(value) for value in raw_coords)
                    if not all(0.0<=value<=1.0 for value in coords): raise ValueError
            except Exception:
                messagebox.showwarning("اطلاعات نامعتبر","بازیکنان باید متفاوت باشند؛ تعداد ۱ تا ۱۰۰۰۰ و مختصات باید همگی خالی یا عددی بین ۰ و ۱ باشند.",parent=win); return
            with connect() as c:
                c.execute("UPDATE passes SET passer_id=?,receiver_id=?,outcome=?,length=?,pass_type=?,quantity=?,start_x=?,start_y=?,end_x=?,end_y=? WHERE id=?",
                    (a,b,fields["outcome"].get(),fields["length"].get(),fields["pass_type"].get(),q,*coords,int(sel[0])))
            win.destroy(); self.refresh()
        self.btn(win,"ذخیره تغییرات",save,True).pack(pady=12)

    def delete_pass(self):
        s=self.recent.selection()
        if not s:return
        if messagebox.askyesno("حذف پاس","رویداد انتخاب‌شده حذف شود؟"):
            with connect() as c:c.execute("DELETE FROM passes WHERE id=?",(int(s[0]),))
            self.refresh()
    def stats_data(self):
        return rows("""SELECT p.id,p.name,p.number,
        SUM(CASE WHEN x.outcome='صحیح' THEN COALESCE(x.quantity,1) ELSE 0 END) ok,
        SUM(CASE WHEN x.outcome='غلط' THEN COALESCE(x.quantity,1) ELSE 0 END) bad,
        SUM(CASE WHEN x.length='کوتاه' THEN COALESCE(x.quantity,1) ELSE 0 END) sh,
        SUM(CASE WHEN x.length='بلند' THEN COALESCE(x.quantity,1) ELSE 0 END) lo
        FROM match_players mp JOIN players p ON p.id=mp.player_id
        LEFT JOIN passes x ON x.passer_id=p.id AND x.match_id=mp.match_id
        WHERE mp.match_id=? GROUP BY p.id ORDER BY CAST(p.number AS INTEGER),p.id""",(self.active(),))
    def refresh_stats(self):
        total=ok=bad=0
        for i in self.stat_tree.get_children(): self.stat_tree.delete(i)
        q=self.dash_search.get().strip().casefold() if hasattr(self,"dash_search") else ""
        for r in self.stats_data():
            if q and q not in r["name"].casefold() and q not in str(r["number"] or "").casefold(): continue
            o=r["ok"] or 0;b=r["bad"] or 0;t=o+b;total+=t;ok+=o;bad+=b
            self.stat_tree.insert("","end",values=(r["name"],t,o,b,r["sh"] or 0,r["lo"] or 0,f"{o/t*100:.1f}%" if t else "—"))
        self.kpis["total"].set(str(total));self.kpis["ok"].set(str(ok));self.kpis["bad"].set(str(bad));self.kpis["rate"].set(f"{ok/total*100:.1f}%" if total else "0%")
        self.summary.config(text=f"در مسابقه فعال {total} پاس ثبت شده است.\n\nپاس صحیح: {ok}\nپاس غلط: {bad}\nدرصد موفقیت تیم: {ok/total*100:.1f}%" if total else "هنوز پاسی برای این مسابقه ثبت نشده است.")
        self.draw_dashboard_chart()
        self.draw_dash_type_chart()
    def draw_dashboard_chart(self):
        canvas=getattr(self,"dash_chart",None)
        if canvas is None or not canvas.winfo_exists():return
        canvas.delete("all")
        try:w=max(220,canvas.winfo_width());h=max(180,canvas.winfo_height())
        except Exception:return
        data=[]
        for r in self.stats_data():
            ok=int(r["ok"] or 0);bad=int(r["bad"] or 0);n=ok+bad
            if n:data.append((r["name"],ok/n*100,n))
        data=sorted(data,key=lambda x:(x[1],x[2]),reverse=True)[:8]
        if not data:
            canvas.create_text(w/2,h/2,text="پس از ثبت پاس، نمودار نمایش داده می‌شود",fill=MUTED,font=(USER_FONT,10));return
        left=112;right=48;top=12;rowh=max(25,min(34,(h-24)/len(data)));usable=max(80,w-left-right)
        for i,(name,pct,n) in enumerate(data):
            y=top+i*rowh; canvas.create_text(left-8,y+rowh/2,text=name[:16],anchor="e",fill=FG,font=(USER_FONT,9))
            canvas.create_rectangle(left,y+5,left+usable,y+rowh-5,fill=PANEL2,outline="")
            canvas.create_rectangle(left,y+5,left+usable*pct/100,y+rowh-5,fill=GREEN,outline="")
            canvas.create_text(left+usable+6,y+rowh/2,text=f"{pct:.0f}%",anchor="w",fill=FG,font=(USER_FONT,9,"bold"))
    def draw_dash_type_chart(self):
        canvas=getattr(self,"dash_type_chart",None)
        if canvas is None or not canvas.winfo_exists(): return
        canvas.delete("all")
        try: w=max(220,canvas.winfo_width()); h=max(120,canvas.winfo_height())
        except Exception: return
        labels=[("عمقی","پاس عمقی"),("عرضی","پاس عرضی"),("رو به جلو","رو به جلو"),("رو به عقب","رو به عقب")]
        try:
            data=rows("SELECT pass_type,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=? GROUP BY pass_type",(self.active(),))
            counts={r["pass_type"]:(r["n"] or 0) for r in data}
        except Exception: counts={}
        maxv=max([counts.get(k,0) for k,_ in labels]+[1]); left=95; right=45; top=8; rowh=(h-16)/4; usable=max(80,w-left-right)
        for i,(key,label) in enumerate(labels):
            val=counts.get(key,0); y=top+i*rowh
            canvas.create_text(left-8,y+rowh/2,text=label,anchor="e",fill=FG,font=(USER_FONT,9))
            canvas.create_rectangle(left,y+4,left+usable,y+rowh-4,fill=PANEL2,outline="")
            canvas.create_rectangle(left,y+4,left+usable*val/maxv,y+rowh-4,fill=GOLD,outline="")
            canvas.create_text(left+usable+5,y+rowh/2,text=str(val),anchor="w",fill=FG,font=(USER_FONT,9,"bold"))
    def refresh_recent(self):
        for i in self.recent.get_children(): self.recent.delete(i)
        rs=rows("""SELECT x.id,x.created_at,a.name an,b.name bn,x.outcome,x.length,x.pass_type,COALESCE(x.quantity,1) quantity,x.start_x,x.start_y,x.end_x,x.end_y FROM passes x
        JOIN players a ON a.id=x.passer_id JOIN players b ON b.id=x.receiver_id
        WHERE x.match_id=? ORDER BY x.id DESC LIMIT 100""",(self.active(),))
        for r in rs:
            length_tag="short" if r["length"]=="کوتاه" else "long" if r["length"]=="بلند" else "unknown"
            tag=("success_" if r["outcome"]=="صحیح" else "failed_")+length_tag
            self.recent.insert("","end",iid=str(r["id"]),values=(r["created_at"],r["an"],r["bn"],r["outcome"],r["length"],r["pass_type"] or "",r["quantity"],(f'{r["start_x"]:.2f},{r["start_y"]:.2f} → {r["end_x"]:.2f},{r["end_y"]:.2f}' if r["start_x"] is not None else "—")),tags=(tag,))
    def matrix_values(self):
        return rows("""SELECT passer_id,receiver_id,SUM(COALESCE(quantity,1)*(outcome='صحیح')) ok,SUM(COALESCE(quantity,1)*(outcome='غلط')) bad FROM passes WHERE match_id=? GROUP BY passer_id,receiver_id""",(self.active(),))
    def matrix_ordered_players(self):
        ps=self.match_players()
        if not ps:return []
        order_rows=rows("SELECT player_id,sort_order FROM matrix_player_order WHERE match_id=?",(self.active(),))
        order={r["player_id"]:r["sort_order"] for r in order_rows}
        # Existing players without a saved position follow the current default order.
        return sorted(ps,key=lambda p:(order.get(p["id"],10**9),ps.index(p)))
    def _save_matrix_order(self, players):
        with connect() as c:
            for idx,p in enumerate(players):
                c.execute("INSERT INTO matrix_player_order(match_id,player_id,sort_order) VALUES(?,?,?) ON CONFLICT(match_id,player_id) DO UPDATE SET sort_order=excluded.sort_order",(self.active(),p["id"],idx))
    def _refresh_matrix_order_picker(self, players=None):
        if not hasattr(self,"matrix_order_player"):return
        players=players if players is not None else self.matrix_ordered_players()
        values=[f'{p["number"]} - {p["name"]}' if p["number"] else p["name"] for p in players]
        current=self.matrix_order_player.current()
        self.matrix_order_player["values"]=values
        if values:
            self.matrix_order_player.current(max(0,min(current,len(values)-1)))
        else:self.matrix_order_player.set("")
    def move_matrix_player(self,delta):
        players=self.matrix_ordered_players()
        idx=self.matrix_order_player.current() if hasattr(self,"matrix_order_player") else -1
        target=idx+delta
        if idx<0 or idx>=len(players) or target<0 or target>=len(players):return
        players[idx],players[target]=players[target],players[idx]
        self._save_matrix_order(players)
        self.refresh_matrix()
        self.matrix_order_player.current(target)
    def reset_matrix_player_order(self):
        ps=self.match_players()
        with connect() as c:c.execute("DELETE FROM matrix_player_order WHERE match_id=?",(self.active(),))
        self.refresh_matrix()
        if hasattr(self,"matrix_order_player") and ps:self.matrix_order_player.current(0)
    def refresh_matrix(self):
        for w in self.matrix_area.winfo_children():w.destroy()
        ps=self.matrix_ordered_players()
        self._refresh_matrix_order_picker(ps)
        if not ps:self.lbl(self.matrix_area,"برای این مسابقه بازیکن تعریف نشده است.",12,MUTED).pack(pady=30);return
        d={(r["passer_id"],r["receiver_id"]):(r["ok"],r["bad"]) for r in self.matrix_values()}
        cv=tk.Canvas(self.matrix_area,bg=PANEL,highlightthickness=0); sx=ttk.Scrollbar(self.matrix_area,orient="horizontal",command=cv.xview); sy=ttk.Scrollbar(self.matrix_area,orient="vertical",command=cv.yview)
        inner=tk.Frame(cv,bg=PANEL); inner.bind("<Configure>",lambda e:cv.configure(scrollregion=cv.bbox("all")))
        cv.create_window((0,0),window=inner,anchor="nw");cv.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        cv.grid(row=0,column=0,sticky="nsew");sy.grid(row=0,column=1,sticky="ns");sx.grid(row=1,column=0,sticky="ew");self.matrix_area.rowconfigure(0,weight=1);self.matrix_area.columnconfigure(0,weight=1)
        tk.Label(inner,text="پاس‌دهنده ↓ / گیرنده →",bg=PANEL2,fg=GOLD,width=20,height=3).grid(row=0,column=0)
        for j,p in enumerate(ps,1):tk.Label(inner,text=f'{p["number"]} {p["name"]}',bg=PANEL2,fg=FG,width=15,height=3,wraplength=100).grid(row=0,column=j,padx=1,pady=1)
        for i,a in enumerate(ps,1):
            tk.Label(inner,text=f'{a["number"]} {a["name"]}',bg=PANEL2,fg=FG,width=20,height=2,anchor="e").grid(row=i,column=0,padx=1,pady=1)
            for j,b in enumerate(ps,1):
                o,e=d.get((a["id"],b["id"]),(0,0));text="—" if a["id"]==b["id"] else f"{o} / {e}"
                bg="#294D3E" if o and not e else "#573737" if e and not o else "#344754"
                if a["id"]==b["id"]:bg=PANEL
                tk.Label(inner,text=text,bg=bg,fg=FG,width=15,height=2).grid(row=i,column=j,padx=1,pady=1)
    def manual_entry(self):
        ps=self.match_players()
        if len(ps)<2:messagebox.showinfo("بازیکنان","ابتدا حداقل دو بازیکن را به مسابقه اضافه کن.");return
        w=tk.Toplevel(self);w.title("ورود دستی تعداد پاس");w.configure(bg=PANEL);w.resizable(False,False);w.grab_set()
        self.lbl(w,"ورود تعداد پاس بین دو بازیکن",13,GOLD,True).pack(padx=20,pady=12)
        opts=[f'{p["number"]} - {p["name"]}' for p in ps];a=ttk.Combobox(w,values=opts,state="readonly",width=30);b=ttk.Combobox(w,values=opts,state="readonly",width=30);a.current(0);b.current(1);a.pack(pady=5);b.pack(pady=5)
        res=tk.StringVar(value="صحیح");ln=tk.StringVar(value="کوتاه")
        ttk.Combobox(w,textvariable=res,values=["صحیح","غلط"],state="readonly").pack(pady=5);ttk.Combobox(w,textvariable=ln,values=["کوتاه","بلند"],state="readonly").pack(pady=5)
        ent=tk.Entry(w,justify="center");ent.insert(0,"1");ent.pack(pady=8)
        def save():
            try:n=int(ent.get())
            except:n=0
            if a.current()==b.current() or n<1 or n>10000:messagebox.showwarning("ورودی نامعتبر","دو بازیکن متفاوت و تعداد ۱ تا ۱۰۰۰۰ وارد کن.");return
            with connect() as c:
                c.execute("INSERT INTO passes(match_id,passer_id,receiver_id,outcome,length,created_at,quantity) VALUES(?,?,?,?,?,?,?)",
                (self.active(),ps[a.current()]["id"],ps[b.current()]["id"],res.get(),ln.get(),datetime.now().strftime("%H:%M:%S"),n))
            w.destroy();self.refresh()
        self.btn(w,"ثبت تعداد",save,True).pack(pady=12)
    def formation_positions(self,formation,count):
        """Generate normalized pitch coordinates for a large set of tactical shapes."""
        try: lines=[int(v) for v in formation.split("-")]
        except Exception: lines=[4,3,3]
        if not lines or sum(lines)<1: lines=[4,3,3]
        coords=[(.075,.50)]  # goalkeeper always starts in the goal area
        nlines=len(lines)
        for li,n in enumerate(lines):
            x=.24+(.62*(li/max(1,nlines-1)))
            if n==1: ys=[.50]
            else: ys=[.12+.76*i/(n-1) for i in range(n)]
            coords.extend((x,y) for y in ys)
        # Reserve a bench lane for players beyond the starting eleven.
        while len(coords)<count:
            i=len(coords)-11
            coords.append((.12+.76*((i-1)%max(1,count-11))/max(1,count-11),.94))
        return coords[:count]

    def _player_role_depth(self, position):
        p=(position or "").replace("‌","").replace(" ","")
        if "دروازه" in p:return 0.075
        if "دفاعمیانیر" in p or "دفاعکناریر" in p or "دفاعراست" in p:return .22
        if "دفاعمیانیچ" in p or "دفاعکناریچ" in p or "دفاعچپ" in p:return .22
        if "مدافع" in p:return .22
        if "هافبکدفاعی" in p:return .38
        if "هافبکمیانیر" in p:return .43
        if "هافبکمیانیچ" in p:return .43
        if "هافبکمرکزی" in p:return .50
        if any(k in p for k in ("هافبکهجومی","هافبکراست","هافبکچپ")):return .64
        if any(k in p for k in ("وینگر","مهاجمسایه")):return .77
        if "مهاجم" in p:return .86
        return .50

    def role_based_positions(self, players, formation):
        slots=self.formation_positions(formation,len(players))
        # Sort players by their registered tactical role, then place them in the
        # corresponding depth of the selected formation. This guarantees GK at goal
        # and keeps centre-backs in the defensive line rather than shirt-number order.
        def shirt_number_key(player):
            raw=str(player["number"] or "").strip()
            digits=normalize_digits(raw)
            match=re.search(r"\d+",digits)
            return (int(match.group()) if match else 999, raw.casefold())
        ordered=sorted(players,key=lambda p:(self._player_role_depth(p["position"]),shirt_number_key(p),p["id"]))
        field_count=min(11,len(slots))
        slot_order=sorted(range(field_count),key=lambda i:(slots[i][0],slots[i][1]))
        slot_order += list(range(field_count,len(slots)))
        result={}
        for p,idx in zip(ordered,slot_order): result[p["id"]]=slots[idx]
        return result

    def apply_formation(self):
        ps=self.match_players()
        if not ps: messagebox.showinfo("ترکیب","ابتدا بازیکنان را به مسابقه فعال اضافه کن."); return
        positions=self.role_based_positions(ps,self.formation_var.get())
        with connect() as c:
            c.execute("DELETE FROM player_positions WHERE match_id=?",(self.active(),))
            c.executemany("INSERT INTO player_positions(match_id,player_id,x,y) VALUES(?,?,?,?)",
                          [(self.active(),p["id"],*positions[p["id"]]) for p in ps])
        self.position_mode=False; self.draw_network()

    def enable_manual_position(self):
        if not self.position_player.get():
            messagebox.showinfo("جای‌گذاری دستی","ابتدا بازیکنی را از فهرست کنار دکمه انتخاب کن."); return
        self.position_mode=True
        messagebox.showinfo("جای‌گذاری دستی","حالا روی نقطه دلخواه زمین کلیک کن تا بازیکن انتخاب‌شده در همان نقطه قرار بگیرد.")
    def _network_positions_pixels(self):
        w=max(self.net.winfo_width(),700); h=max(self.net.winfo_height(),450)
        saved=rows("SELECT player_id,x,y FROM player_positions WHERE match_id=?",(self.active(),))
        pos={r["player_id"]:(24+r["x"]*(w-48),24+r["y"]*(h-48)) for r in saved}
        defaults=self.role_based_positions(self.match_players(),self.formation_var.get())
        for player in self.match_players():
            if player["id"] not in pos:
                x,y=defaults[player["id"]]; pos[player["id"]]=(24+x*(w-48),24+y*(h-48))
        return pos

    def _persist_network_position(self,pid,x,y):
        w=max(self.net.winfo_width(),700); h=max(self.net.winfo_height(),450)
        nx=max(.04,min(.96,(x-24)/(w-48))); ny=max(.06,min(.94,(y-24)/(h-48)))
        with connect() as c:
            c.execute("INSERT INTO player_positions(match_id,player_id,x,y) VALUES(?,?,?,?) ON CONFLICT(match_id,player_id) DO UPDATE SET x=excluded.x,y=excluded.y",
                      (self.active(),pid,nx,ny))

    def start_network_drag(self,event):
        self._drag_player_id=None
        positions=self._network_positions_pixels()
        # Manual placement mode still supports clicking an empty area after choosing a player.
        nearest=None; nearest_dist=10**9
        for pid,(px,py) in positions.items():
            d=((event.x-px)**2+(event.y-py)**2)**.5
            if d<=30 and d<nearest_dist: nearest,nearest_dist=pid,d
        if nearest is not None:
            self._drag_player_id=nearest
            self._drag_last_xy=(event.x,event.y)
        elif self.position_mode:
            self.set_manual_position(event)

    def move_network_drag(self,event):
        pid=getattr(self,"_drag_player_id",None)
        if pid is None:return
        # Redraw from a temporary in-memory position while dragging; save only on release.
        if not hasattr(self,"_drag_preview"): self._drag_preview={}
        self._drag_preview[pid]=(event.x,event.y)
        self.draw_network()

    def finish_network_drag(self,event):
        pid=getattr(self,"_drag_player_id",None)
        if pid is None:return
        self._drag_player_id=None
        self._persist_network_position(pid,event.x,event.y)
        if hasattr(self,"_drag_preview"): self._drag_preview.pop(pid,None)
        self.draw_network()

    def set_manual_position(self,event):
        if not self.position_mode:return
        ps=self.match_players(); idx=self.position_player.current()
        if idx<0 or idx>=len(ps):return
        self._persist_network_position(ps[idx]["id"],event.x,event.y)
        self.position_mode=False; self.draw_network()
    def refresh_top_routes(self):
        if not hasattr(self,"route_tree"): return
        for item in self.route_tree.get_children():
            self.route_tree.delete(item)
        total_row=rows("SELECT COALESCE(SUM(quantity),0) n FROM passes WHERE match_id=? AND outcome='صحیح'",(self.active(),))
        total=total_row[0]["n"] if total_row else 0
        routes=rows("""SELECT a.name passer,b.name receiver,SUM(COALESCE(x.quantity,1)) n
                       FROM passes x JOIN players a ON a.id=x.passer_id
                       JOIN players b ON b.id=x.receiver_id
                       WHERE x.match_id=? AND x.outcome='صحیح'
                       GROUP BY x.passer_id,x.receiver_id
                       ORDER BY n DESC, a.name, b.name LIMIT 10""",(self.active(),))
        for rank,r in enumerate(routes,1):
            share=(r["n"]/total*100) if total else 0
            self.route_tree.insert("","end",values=(rank,r["passer"],r["receiver"],r["n"],f"{share:.1f}%"))

    @staticmethod
    def heat_color(value, maximum):
        # Interpolate from cool blue (low involvement) through yellow to red (high).
        ratio=max(0.0,min(1.0,value/maximum)) if maximum else 0.0
        stops=[(0.0,(45,145,210)),(0.5,(245,205,75)),(1.0,(220,75,65))]
        if ratio<=0.5:
            t=ratio*2; a,b=stops[0][1],stops[1][1]
        else:
            t=(ratio-0.5)*2; a,b=stops[1][1],stops[2][1]
        rgb=tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
        return "#%02X%02X%02X"%rgb

    def draw_heatmap(self, positions, width, height):
        involvement=rows("""SELECT player_id,SUM(n) n FROM (
                             SELECT passer_id AS player_id,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=? GROUP BY passer_id
                             UNION ALL
                             SELECT receiver_id AS player_id,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=? GROUP BY receiver_id
                           ) GROUP BY player_id""",(self.active(),self.active()))
        counts={r["player_id"]:r["n"] for r in involvement}
        if not counts: return
        maximum=max(counts.values()) or 1
        for pid,(x,y) in positions.items():
            value=counts.get(pid,0)
            if not value: continue
            radius=22+42*(value/maximum)
            color=self.heat_color(value,maximum)
            # Stipple gives a translucent-looking heat spot without obscuring the pitch.
            self.net.create_oval(x-radius,y-radius,x+radius,y+radius,
                                 fill=color,outline="",stipple="gray50")
            self.net.create_oval(x-radius*.58,y-radius*.58,x+radius*.58,y+radius*.58,
                                 fill=color,outline="",stipple="gray25")

    def draw_network(self):
        if not hasattr(self,"net"):return
        self.net.delete("all");w=max(self.net.winfo_width(),700);h=max(self.net.winfo_height(),450)
        self.net.create_rectangle(24,24,w-24,h-24,outline="#D9E6DF",width=2)
        self.net.create_line(w/2,24,w/2,h-24,fill="#D9E6DF",width=2)
        self.net.create_oval(w/2-65,h/2-65,w/2+65,h/2+65,outline="#D9E6DF",width=2)
        self.net.create_rectangle(24,h*.28,w*.16,h*.72,outline="#D9E6DF",width=2)
        self.net.create_rectangle(w*.84,h*.28,w-24,h*.72,outline="#D9E6DF",width=2)
        ps=self.match_players()
        if not ps:self.net.create_text(w/2,h/2,text="ابتدا بازیکنان مسابقه را اضافه کن",fill="white",font=(USER_FONT,14));return
        pos=self._network_positions_pixels()
        if getattr(self,"_drag_preview",None): pos.update(self._drag_preview)
        if hasattr(self,"heatmap_var") and self.heatmap_var.get():
            self.draw_heatmap(pos,w,h)
        # Count directed passes: A -> B is independent from B -> A.
        # Both correct and failed quantities are included in the directional thickness.
        total_rows=rows("SELECT outcome,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=? GROUP BY outcome",(self.active(),))
        correct_total=sum(int(r["n"] or 0) for r in total_rows if r["outcome"]=="صحیح")
        wrong_total=sum(int(r["n"] or 0) for r in total_rows if r["outcome"]!="صحیح")
        if hasattr(self,"network_correct_total_var"):
            self.network_correct_total_var.set(f"پاس صحیح: {correct_total:,}")
            self.network_wrong_total_var.set(f"پاس غلط: {wrong_total:,}")
            self.network_all_total_var.set(f"مجموع پاس‌ها: {correct_total+wrong_total:,}")
        vals=rows("""SELECT passer_id,receiver_id,outcome,SUM(COALESCE(quantity,1)) n
                    FROM passes WHERE match_id=?
                    GROUP BY passer_id,receiver_id,outcome""",(self.active(),))
        # Circle size is based on each player's TOTAL passes sent to everyone.
        # Every complete group of five outgoing passes adds one size level.
        sent_rows=rows("SELECT passer_id,SUM(COALESCE(quantity,1)) n FROM passes WHERE match_id=? GROUP BY passer_id",(self.active(),))
        sent={r["passer_id"]:int(r["n"] or 0) for r in sent_rows}
        directed_totals={}
        for r in vals:
            key=(r["passer_id"],r["receiver_id"])
            directed_totals[key]=directed_totals.get(key,0)+int(r["n"] or 0)
        for r in vals:
            if r["passer_id"] not in pos or r["receiver_id"] not in pos:continue
            if r["outcome"]!="صحیح" and not (hasattr(self,"failed_network_var") and self.failed_network_var.get()):continue
            x1,y1=pos[r["passer_id"]];x2,y2=pos[r["receiver_id"]]
            # Line size is based ONLY on passes from this passer to this receiver.
            # Reverse-direction passes (receiver -> passer) are deliberately excluded.
            # Correct and failed passes on this same directed route are combined.
            directed_count=directed_totals.get((r["passer_id"],r["receiver_id"]),int(r["n"] or 0))
            line_level=directed_count//5
            line_width=min(14.0,1.2+1.45*line_level)
            color="#F2D16B" if r["outcome"]=="صحیح" else "#E06464"
            dash=() if r["outcome"]=="صحیح" else (5,3)
            self.net.create_line(x1,y1,x2,y2,fill=color,width=line_width,arrow="last",arrowshape=(10,12,5),dash=dash)
        for p in ps:
            x,y=pos[p["id"]]
            # The node grows from this player's TOTAL outgoing passes to ALL teammates,
            # regardless of receiver or outcome; every five passes adds one level.
            sender_total=sent.get(p["id"],0)
            sender_level=sender_total//5
            radius=min(42,16+3*sender_level)
            self.net.create_oval(x-radius,y-radius,x+radius,y+radius,fill="#F5F7F8",outline="#10221B",width=2)
            self.net.create_text(x,y,text=str(p["number"] or "•"),fill="#14251E",font=(USER_FONT,11,"bold"))
            self.net.create_text(x,y+radius+9,text=p["name"],fill="white",font=(USER_FONT,9,"bold"))
            self.net.create_text(x,y+radius+22,text=p["position"],fill="#E5B84B",font=(USER_FONT,8))
        if hasattr(self,"route_tree"):
            self.refresh_top_routes()
    def build_v3_tabs(self):
        self.v3_pitch_tab=self.network_pitch_frame
        self.v3_compare_tab=self.tabs["compare"]
        self.auto_analysis_tab=self.tabs["auto_analysis"]
        self.auto_work_notebook=ttk.Notebook(self.auto_analysis_tab)
        self.auto_work_notebook.pack(fill="both",expand=True,padx=4,pady=4)
        self.auto_main_page=tk.Frame(self.auto_work_notebook,bg=BG)
        self.v3_timeline_tab=tk.Frame(self.auto_work_notebook,bg=BG)
        self.auto_work_notebook.add(self.auto_main_page,text="معرفی، ردیابی و تحلیل مسابقه")
        self.auto_work_notebook.add(self.v3_timeline_tab,text="خط زمانی مسابقه")
        # One vertically scrollable workspace: settings, multi-frame annotation and analysis.
        scroll_host=tk.Frame(self.auto_main_page,bg=BG)
        scroll_host.pack(fill="both",expand=True)
        self.auto_scroll_canvas=tk.Canvas(scroll_host,bg=BG,highlightthickness=0)
        self.auto_scrollbar=ttk.Scrollbar(scroll_host,orient="vertical",command=self.auto_scroll_canvas.yview)
        self.auto_scroll_canvas.configure(yscrollcommand=self.auto_scrollbar.set)
        self.auto_scrollbar.pack(side="right",fill="y")
        self.auto_scroll_canvas.pack(side="left",fill="both",expand=True)
        self.auto_scroll_content=tk.Frame(self.auto_scroll_canvas,bg=BG)
        self.auto_scroll_window=self.auto_scroll_canvas.create_window((0,0),window=self.auto_scroll_content,anchor="nw")
        self.auto_scroll_content.bind("<Configure>",lambda e:self.after_idle(self._refresh_auto_scroll_region),add="+")
        self.auto_scroll_canvas.bind("<Enter>",self._auto_scroll_enter,add="+")
        self.auto_scroll_canvas.bind("<Leave>",self._auto_scroll_leave,add="+")
        self.auto_scroll_canvas.bind("<Configure>",lambda e:(self.auto_scroll_canvas.itemconfigure(self.auto_scroll_window,width=e.width),self.after_idle(self._refresh_auto_scroll_region)),add="+")
        self.auto_settings_panel=tk.Frame(self.auto_scroll_content,bg=BG)
        self.manual_tracking_tab=tk.Frame(self.auto_scroll_content,bg=BG)
        self.auto_settings_panel.pack(fill="x",expand=False)
        self.manual_tracking_tab.pack(fill="x",expand=False)
        scroll_host.bind("<Enter>",self._auto_scroll_enter,add="+")
        scroll_host.bind("<Leave>",self._auto_scroll_leave,add="+")
        self.build_v3_pitch_tab(); self.build_v3_compare_tab(); self.build_v3_timeline_tab(); self.build_auto_analysis_tab()
        self.build_manual_tracking_tab()
        self.after(150,self._refresh_auto_scroll_region)

    def _refresh_auto_scroll_region(self):
        if not hasattr(self,"auto_scroll_canvas"):return
        try:
            self.auto_scroll_canvas.update_idletasks()
            bbox=self.auto_scroll_canvas.bbox("all")
            if bbox:self.auto_scroll_canvas.configure(scrollregion=bbox)
        except tk.TclError:pass

    def _auto_scroll_enter(self,event=None):
        self.bind_all("<MouseWheel>",self._auto_workspace_mousewheel,add="+")
        self.bind_all("<Button-4>",self._auto_workspace_mousewheel,add="+")
        self.bind_all("<Button-5>",self._auto_workspace_mousewheel,add="+")

    def _auto_scroll_leave(self,event=None):
        self.unbind_all("<MouseWheel>")
        self.unbind_all("<Button-4>")
        self.unbind_all("<Button-5>")

    def _auto_workspace_mousewheel(self,event):
        try:
            if getattr(event,"num",None)==4:steps=-3
            elif getattr(event,"num",None)==5:steps=3
            else:
                delta=getattr(event,"delta",0)
                steps=int(-delta/120) if abs(delta)>=120 else (-1 if delta>0 else 1 if delta<0 else 0)
            if steps:self.auto_scroll_canvas.yview_scroll(steps,"units")
        except (tk.TclError,AttributeError):pass

    def build_auto_analysis_tab(self):
        """Offline match-analysis workspace: video selection, team setup and roster mapping."""
        host=self.auto_settings_panel
        header=tk.Frame(host,bg=BG); header.pack(fill="x",padx=12,pady=(12,6))
        self.lbl(header,"تحلیل یکپارچه مسابقه | انتخاب ویدیو، راهنمای فریم‌ها و تحلیل",15,GOLD,True).pack(side="right")
        self.lbl(header,"ابتدا ویدیو و تیم‌ها، سپس چند فریم راهنما؛ در پایان تحلیل خودکار",10,MUTED).pack(side="left")
        body=tk.Frame(host,bg=BG); body.pack(fill="both",expand=True,padx=12,pady=6)
        left=tk.Frame(body,bg=PANEL,highlightthickness=1,highlightbackground="#2D414E"); left.pack(side="left",fill="both",expand=True,padx=(0,6))
        right=tk.Frame(body,bg=PANEL,highlightthickness=1,highlightbackground="#2D414E"); right.pack(side="right",fill="both",expand=True,padx=(6,0))
        self.lbl(left,"۱. فایل مسابقه",12,GOLD,True).pack(anchor="e",padx=12,pady=(12,5))
        video_row=tk.Frame(left,bg=PANEL); video_row.pack(fill="x",padx=12)
        self.auto_video_var=tk.StringVar()
        tk.Entry(video_row,textvariable=self.auto_video_var,justify="left",bg="#101820",fg=FG,insertbackground=FG,relief="flat").pack(side="left",fill="x",expand=True,ipady=7)
        self.btn(video_row,"انتخاب ویدیو",self.choose_auto_video).pack(side="right",padx=(6,0))
        self.auto_video_info=self.lbl(left,"هنوز ویدیویی انتخاب نشده است",9,MUTED); self.auto_video_info.pack(anchor="e",padx=14,pady=6)
        self.lbl(left,"۲. تنظیم تیم‌ها",12,GOLD,True).pack(anchor="e",padx=12,pady=(12,5))
        form=tk.Frame(left,bg=PANEL); form.pack(fill="x",padx=12)
        self.auto_team_a=tk.StringVar(value="تیم خودی"); self.auto_team_b=tk.StringVar(value="تیم حریف")
        self.auto_color_a=tk.StringVar(value="روشن"); self.auto_color_b=tk.StringVar(value="تیره")
        self.auto_target=tk.StringVar(value="A")
        for r,(lab,var) in enumerate([("نام تیم خودی",self.auto_team_a),("رنگ لباس تیم خودی",self.auto_color_a),("نام تیم حریف",self.auto_team_b),("رنگ لباس تیم حریف",self.auto_color_b)]):
            self.lbl(form,lab,9,MUTED).grid(row=r,column=1,sticky="e",padx=5,pady=4)
            ttk.Entry(form,textvariable=var,justify="right",width=24).grid(row=r,column=0,sticky="ew",padx=5,pady=4)
        form.columnconfigure(0,weight=1)
        self.lbl(left,"تفکیک اولیه تیم‌ها با رنگ لباس انجام می‌شود؛ لباس‌ها باید از نظر رنگ قابل تشخیص و متفاوت باشند.",8,MUTED).pack(anchor="e",padx=14,pady=(2,3))
        self.lbl(left,"آمار کامل کدام تیم استخراج شود؟",10,FG,True).pack(anchor="e",padx=14,pady=(10,3))
        target=tk.Frame(left,bg=PANEL); target.pack(anchor="e",padx=12)
        tk.Radiobutton(target,text="تیم خودی",variable=self.auto_target,value="A",bg=PANEL,fg=FG,selectcolor=BG,activebackground=PANEL).pack(side="right",padx=8)
        tk.Radiobutton(target,text="تیم حریف",variable=self.auto_target,value="B",bg=PANEL,fg=FG,selectcolor=BG,activebackground=PANEL).pack(side="right",padx=8)
        self.lbl(left,"۳. مدل هوش مصنوعی داخلی",12,GOLD,True).pack(anchor="e",padx=12,pady=(14,5))
        self.auto_model_var=tk.StringVar(value=DEFAULT_MODEL_PATH if os.path.isfile(DEFAULT_MODEL_PATH) else "")
        self.auto_model_info=self.lbl(left,("مدل YOLOv8n همراه پروژه است و به‌صورت خودکار استفاده می‌شود." if os.path.isfile(DEFAULT_MODEL_PATH) else "فایل داخلی yolov8n.pt پیدا نشد؛ فایل مدل باید کنار برنامه یا داخل بسته نصب باشد."),9,MUTED)
        self.auto_model_info.pack(anchor="e",padx=14,pady=6)
        stride_row=tk.Frame(left,bg=PANEL); stride_row.pack(fill="x",padx=12,pady=4)
        self.lbl(stride_row,"فاصله ذخیره‌سازی نتایج (پردازش همه فریم‌ها)",9,MUTED).pack(side="right",padx=5)
        self.auto_stride_var=tk.StringVar(value="5")
        ttk.Combobox(stride_row,textvariable=self.auto_stride_var,values=("2","5","8","10","15"),state="readonly",width=6).pack(side="right")
        self.auto_track_percent_var=tk.StringVar(value="ردیابی و شناسایی: آماده | ۰٪")
        tk.Label(left,textvariable=self.auto_track_percent_var,bg=PANEL,fg=FG,anchor="e").pack(fill="x",padx=12,pady=(8,1))
        self.auto_progress=ttk.Progressbar(left,mode="determinate",maximum=100)
        self.auto_progress.pack(fill="x",padx=12,pady=(0,6))
        self.auto_event_percent_var=tk.StringVar(value="تحلیل تیم‌ها، مالکیت و رویدادها: آماده | ۰٪")
        tk.Label(left,textvariable=self.auto_event_percent_var,bg=PANEL,fg=FG,anchor="e").pack(fill="x",padx=12,pady=(3,1))
        self.auto_event_progress=ttk.Progressbar(left,mode="determinate",maximum=100)
        self.auto_event_progress.pack(fill="x",padx=12,pady=(0,8))
        actionbar=tk.Frame(left,bg=PANEL); actionbar.pack(fill="x",padx=12,pady=(4,10))
        self.btn(actionbar,"۱. شروع ردیابی ویدیو",self.start_auto_tracking,True).pack(side="right",padx=4)
        self.btn(actionbar,"۲. شروع تحلیل رویدادها",self.start_auto_event_analysis).pack(side="right",padx=4)
        self.btn(actionbar,"ذخیره تنظیمات",self.save_auto_analysis_settings).pack(side="left",padx=4)
        self.lbl(right,"۴. ترکیب بازیکنان",12,GOLD,True).pack(anchor="e",padx=12,pady=(12,5))
        rosterbar=tk.Frame(right,bg=PANEL); rosterbar.pack(fill="x",padx=12)
        self.btn(rosterbar,"افزودن به تیم خودی",lambda:self.add_auto_roster_player("A")).pack(side="right",padx=3)
        self.btn(rosterbar,"افزودن به تیم حریف",lambda:self.add_auto_roster_player("B")).pack(side="right",padx=3)
        self.btn(rosterbar,"حذف بازیکن انتخاب‌شده",self.remove_auto_roster_player).pack(side="left",padx=3)
        cols=("team","number","name","position","player_id")
        self.auto_roster_tree=ttk.Treeview(right,columns=cols,show="headings",height=11)
        for col,title,width in [("team","تیم",90),("number","شماره",65),("name","نام بازیکن",170),("position","پست",100),("player_id","شناسه",0)]:
            self.auto_roster_tree.heading(col,text=title); self.auto_roster_tree.column(col,width=width,anchor="center",stretch=(col!="player_id"))
        self.auto_roster_tree.pack(fill="both",expand=True,padx=12,pady=8)
        self.lbl(right,"۵. رویدادهای قابل بازبینی",12,GOLD,True).pack(anchor="e",padx=12,pady=(8,5))
        self.auto_event_tree=ttk.Treeview(right,columns=("time","event","player","status"),show="headings",height=5)
        for col,title,width in [("time","زمان",70),("event","رویداد",140),("player","بازیکن",130),("status","وضعیت",90)]:
            self.auto_event_tree.heading(col,text=title); self.auto_event_tree.column(col,width=width,anchor="center")
        self.auto_event_tree.pack(fill="x",padx=12,pady=(0,4))
        self.auto_event_tree.bind("<Double-1>",self.review_auto_event)
        self.lbl(right,"برای تأیید یا برگرداندن وضعیت هر رویداد، روی ردیف آن دوبار کلیک کن.",8,MUTED).pack(anchor="e",padx=12,pady=(0,5))
        self.auto_summary_var=tk.StringVar(value="پس از ردیابی، تحلیل اولیه مالکیت و رویدادها اینجا نمایش داده می‌شود.")
        tk.Label(right,textvariable=self.auto_summary_var,bg=PANEL,fg=MUTED,justify="right",anchor="e",wraplength=520).pack(fill="x",padx=12,pady=(0,10))
        foot=tk.Frame(host,bg=BG); foot.pack(fill="x",padx=12,pady=(0,10))
        self.auto_status=self.lbl(foot,"مرحله فعلی: تنظیم مسابقه، ترکیب‌ها و انتخاب فایل‌ها؛ موتور استخراج رویداد در مرحله بعد متصل می‌شود.",9,MUTED)
        self.auto_status.pack(side="right")
        self.btn(foot,"تازه‌سازی اطلاعات",self.load_auto_analysis_settings).pack(side="left")
        self.load_auto_analysis_settings()

    # ------------------------------------------------------------------
    # Manual-seed workspace embedded in the unified automatic-analysis screen.
    # ------------------------------------------------------------------
    def build_manual_tracking_tab(self):
        host=self.manual_tracking_tab
        self.manual_video_var=self.auto_video_var
        self.manual_model_var=self.auto_model_var
        self.manual_time_var=tk.StringVar(value="0")
        self.manual_object_var=tk.StringVar(value="بازیکن 1")
        self.manual_team_var=tk.StringVar(value="A")
        self.manual_name_var=tk.StringVar(value="بازیکن 1")
        self.manual_status_var=tk.StringVar(value="ابتدا ویدئو را انتخاب کن، سپس فریم مرجع را بارگذاری کن.")
        self.manual_seed_boxes={}
        self.manual_snapshots={}
        self.manual_custom_player_keys=set()
        self.manual_player_ids={}
        self.manual_current_frame_no=None
        self.manual_video_fps=25.0
        self.manual_video_total_frames=0
        self.manual_frame_bgr=None; self.manual_photo=None; self.manual_canvas_image=None
        self.manual_drag_start=None; self.manual_temp_rect=None; self.manual_image_scale=1.0; self.manual_image_offset=(0,0)
        self.manual_zoom=1.0
        self.manual_canvas_width=960; self.manual_canvas_height=540

        top=tk.Frame(host,bg=BG); top.pack(fill="x",padx=12,pady=(12,6))
        self.lbl(top,"راهنمایی تحلیل با علامت‌گذاری چند فریم از مسابقه",15,GOLD,True).pack(side="right")
        self.lbl(top,"در چند زمان مختلف، هویت بازیکن‌ها و توپ را مشخص کن؛ سپس تحلیل را اجرا کن.",9,MUTED).pack(side="left")
        controls=tk.Frame(host,bg=PANEL); controls.pack(fill="x",padx=12,pady=5)
        self.lbl(controls,"زمان فریم (ثانیه)",9,MUTED).grid(row=0,column=5,padx=5,pady=6,sticky="e")
        ttk.Entry(controls,textvariable=self.manual_time_var,width=14,justify="center").grid(row=0,column=4,padx=5,pady=6,sticky="e")
        self.btn(controls,"نمایش فریم",self.load_manual_frame,True).grid(row=0,column=3,padx=5,pady=6)
        self.btn(controls,"ثبت فریم جاری",self.save_manual_snapshot).grid(row=0,column=2,padx=5,pady=6)
        self.lbl(controls,"ویدیو و مدل از بخش تنظیمات بالای همین صفحه گرفته می‌شوند.",9,MUTED).grid(row=0,column=1,sticky="e",padx=8,pady=6)
        controls.columnconfigure(1,weight=1)

        body=tk.Frame(host,bg=BG); body.pack(fill="x",expand=False,padx=12,pady=5)
        viewer=tk.Frame(body,bg=PANEL); viewer.pack(side="left",fill="both",expand=True,padx=(0,6))
        zoombar=tk.Frame(viewer,bg=PANEL); zoombar.pack(fill="x",padx=7,pady=(7,0))
        self.btn(zoombar,"+ زوم",lambda:self.zoom_manual_frame(1.25)).pack(side="right",padx=2)
        self.btn(zoombar,"− زوم",lambda:self.zoom_manual_frame(0.8)).pack(side="right",padx=2)
        self.btn(zoombar,"اندازه مناسب",self.reset_manual_zoom).pack(side="right",padx=2)
        self.btn(zoombar,"بازبینی فریم‌های ثبت‌شده",self.open_manual_reference_viewer).pack(side="left",padx=2)
        canvas_wrap=tk.Frame(viewer,bg=PANEL); canvas_wrap.pack(fill="both",expand=True,padx=7,pady=7)
        self.manual_canvas=tk.Canvas(canvas_wrap,width=self.manual_canvas_width,height=self.manual_canvas_height,bg="#080D11",highlightthickness=1,highlightbackground="#405463",cursor="crosshair")
        self.manual_canvas_xbar=ttk.Scrollbar(canvas_wrap,orient="horizontal",command=self.manual_canvas.xview)
        self.manual_canvas_ybar=ttk.Scrollbar(canvas_wrap,orient="vertical",command=self.manual_canvas.yview)
        self.manual_canvas.configure(xscrollcommand=self.manual_canvas_xbar.set,yscrollcommand=self.manual_canvas_ybar.set)
        self.manual_canvas.grid(row=0,column=0,sticky="nsew")
        self.manual_canvas_ybar.grid(row=0,column=1,sticky="ns")
        self.manual_canvas_xbar.grid(row=1,column=0,sticky="ew")
        canvas_wrap.rowconfigure(0,weight=1); canvas_wrap.columnconfigure(0,weight=1)
        viewer.configure(height=590)
        viewer.pack_propagate(False)
        self.manual_canvas.bind("<ButtonPress-1>",self.manual_box_start)
        self.manual_canvas.bind("<B1-Motion>",self.manual_box_motion)
        self.manual_canvas.bind("<ButtonRelease-1>",self.manual_box_end)
        self.manual_canvas.bind("<MouseWheel>",self._manual_mousewheel_zoom)
        self.manual_canvas.bind("<Button-4>",lambda e:self.zoom_manual_frame(1.15))
        self.manual_canvas.bind("<Button-5>",lambda e:self.zoom_manual_frame(0.87))
        self.manual_canvas.create_text(
            self.manual_canvas_width//2,self.manual_canvas_height//2,
            text="ابتدا ویدئو را از تنظیمات بالای صفحه انتخاب کن، سپس زمان فریم را وارد کن و «نمایش فریم» را بزن.",
            fill="#AAB8C2",font=(USER_FONT,12),width=700,justify="center",tags=("placeholder",)
        )
        self.lbl(viewer,"برای هر مورد، آن را از فهرست انتخاب کن و دور همان بازیکن/توپ روی تصویر کادر بکش.",9,MUTED).pack(anchor="e",padx=10,pady=(0,7))

        side=tk.Frame(body,bg=PANEL,width=310); side.pack(side="right",fill="y",padx=(6,0)); side.pack_propagate(False)

        # Split the crowded right column into two clear tabs so both lists remain usable.
        side_tabs=ttk.Notebook(side)
        side_tabs.pack(fill="both",expand=True,padx=6,pady=(6,3))
        players_tab=tk.Frame(side_tabs,bg=PANEL)
        snapshots_tab=tk.Frame(side_tabs,bg=PANEL)
        side_tabs.add(players_tab,text="بازیکن‌ها و کادرها")
        side_tabs.add(snapshots_tab,text="فریم‌های ثبت‌شده")

        self.lbl(players_tab,"۱. انتخاب شناسه برای کادر بعدی",10,GOLD,True).pack(anchor="e",padx=8,pady=(8,4))
        self.manual_object_combo=ttk.Combobox(players_tab,textvariable=self.manual_object_var,state="readonly",values=["بازیکن 1","توپ"],justify="right")
        self.manual_object_combo.pack(fill="x",padx=8,pady=3)
        self.btn(players_tab,"افزودن بازیکن به فهرست",self.add_manual_player_key).pack(fill="x",padx=8,pady=3)
        self.manual_object_combo.bind("<<ComboboxSelected>>",self._manual_object_selected,add="+")
        self.refresh_manual_player_options()
        teamrow=tk.Frame(players_tab,bg=PANEL); teamrow.pack(fill="x",padx=8,pady=3)
        self.lbl(teamrow,"تیم",9,MUTED).pack(side="right")
        ttk.Combobox(teamrow,textvariable=self.manual_team_var,state="readonly",values=("A","B"),width=5).pack(side="left")
        self.lbl(players_tab,"نام/شماره (اختیاری)",9,MUTED).pack(anchor="e",padx=8,pady=(4,1))
        ttk.Entry(players_tab,textvariable=self.manual_name_var,justify="right").pack(fill="x",padx=8,pady=2)
        self.btn(players_tab,"حذف کادر انتخاب‌شده",self.remove_manual_seed).pack(fill="x",padx=8,pady=3)
        self.lbl(players_tab,"۲. موارد معرفی‌شده در فریم جاری",10,GOLD,True).pack(anchor="e",padx=8,pady=(7,3))
        seed_box=tk.Frame(players_tab,bg=PANEL)
        seed_box.pack(fill="both",expand=True,padx=8,pady=(0,7))
        self.manual_seed_list=tk.Listbox(seed_box,bg="#101820",fg=FG,selectbackground="#3B596C",height=8,justify="right",relief="flat",highlightthickness=0,exportselection=False)
        seed_scroll=ttk.Scrollbar(seed_box,orient="vertical",command=self.manual_seed_list.yview)
        self.manual_seed_list.configure(yscrollcommand=seed_scroll.set)
        self.manual_seed_list.pack(side="right",fill="both",expand=True)
        seed_scroll.pack(side="left",fill="y")

        self.lbl(snapshots_tab,"فریم‌های ذخیره‌شده را انتخاب کن تا محل ثبت بازیکن‌ها را ببینی.",9,MUTED).pack(anchor="e",padx=8,pady=(8,4))
        snapshot_box=tk.Frame(snapshots_tab,bg=PANEL)
        snapshot_box.pack(fill="both",expand=True,padx=8,pady=4)
        self.manual_snapshot_list=tk.Listbox(snapshot_box,bg="#101820",fg=FG,selectbackground="#3B596C",height=12,justify="right",relief="flat",highlightthickness=0,exportselection=False)
        snapshot_scroll=ttk.Scrollbar(snapshot_box,orient="vertical",command=self.manual_snapshot_list.yview)
        self.manual_snapshot_list.configure(yscrollcommand=snapshot_scroll.set)
        self.manual_snapshot_list.pack(side="right",fill="both",expand=True)
        snapshot_scroll.pack(side="left",fill="y")
        self.manual_snapshot_list.bind("<<ListboxSelect>>",self.load_manual_snapshot)
        self.btn(snapshots_tab,"بازبینی تصویری فریم انتخاب‌شده",self.open_manual_reference_viewer).pack(fill="x",padx=8,pady=4)
        self.btn(snapshots_tab,"حذف فریم انتخاب‌شده",self.remove_manual_snapshot).pack(fill="x",padx=8,pady=4)

        self.btn(side,"پاک‌کردن کادرهای فریم جاری",self.clear_manual_seeds).pack(fill="x",padx=8,pady=3)
        self.btn(side,"شروع تحلیل یکپارچه با راهنمای فریم‌ها",self.start_auto_tracking,True).pack(fill="x",padx=8,pady=3)
        self.manual_progress=ttk.Progressbar(side,mode="determinate",maximum=100)
        self.manual_progress.pack(fill="x",padx=8,pady=3)
        tk.Label(side,textvariable=self.manual_status_var,bg=PANEL,fg=MUTED,justify="right",wraplength=285).pack(fill="x",padx=8,pady=(2,6))
        self.lbl(host,"هر فریم ثبت‌شده یک نقطه راهنما برای شناسایی شناسه بازیکن/توپ در همان لحظه است. برای پوشش بهتر، از زمان‌های مختلف مسابقه فریم ثبت کن. در صورت نداشتن فریم راهنما نیز تحلیل عمومی قابل اجراست.",9,MUTED).pack(anchor="e",padx=16,pady=(0,12))
        self.btn(host,"رفتن به انتهای بخش تحلیل خودکار",lambda:self.auto_scroll_canvas.yview_moveto(1.0)).pack(anchor="e",padx=16,pady=(0,14))

    def refresh_manual_player_options(self):
        """Populate manual tracking IDs from players assigned to the active match."""
        if not hasattr(self,"manual_object_combo"):
            return
        try:
            active_players=self.match_players()
        except Exception:
            active_players=[]
        values=[]
        self.manual_player_ids={}
        for player in active_players:
            number=str(player["number"] or "").strip()
            name=str(player["name"] or "").strip()
            label=f"{number} - {name}" if number else name
            if not label:
                continue
            # Keep labels unique even if the database contains repeated display names.
            if label in values:
                label=f"{label} (ID {player['id']})"
            values.append(label)
            self.manual_player_ids[label]=int(player["id"])
        # Keep names manually added by the user and identities already used in annotations.
        preserved=set(getattr(self,"manual_custom_player_keys",set()))
        preserved.update(self.manual_seed_boxes.keys())
        for snapshot in self.manual_snapshots.values():
            preserved.update(snapshot.keys())
        for key in sorted(preserved):
            if key not in values and key!="توپ":
                values.append(key)
        if not values:
            values=["بازیکن 1"]
        values.append("توپ")
        current=self.manual_object_var.get().strip()
        self.manual_object_combo["values"]=values
        if current not in values:
            current=next((v for v in values if v!="توپ"),"توپ")
            self.manual_object_var.set(current)
        self._manual_object_selected()

    def _manual_object_selected(self,event=None):
        key=self.manual_object_var.get().strip()
        if key and key!="توپ":
            self.manual_name_var.set(key)
        elif key=="توپ":
            self.manual_name_var.set("توپ")

    def add_manual_player_key(self):
        name=simpledialog.askstring("افزودن بازیکن","نام یا شناسه بازیکن را وارد کن:",parent=self)
        if not name or not name.strip():
            return
        key=name.strip()
        if key=="توپ":
            messagebox.showinfo("شناسه نامعتبر","«توپ» شناسه اختصاصی است و نمی‌تواند نام بازیکن باشد.",parent=self)
            return
        values=list(self.manual_object_combo["values"])
        if key in values:
            messagebox.showinfo("بازیکن تکراری","این شناسه از قبل در فهرست وجود دارد.",parent=self)
            self.manual_object_var.set(key)
            self._manual_object_selected()
            return
        self.manual_custom_player_keys.add(key)
        self.refresh_manual_player_options()
        self.manual_object_var.set(key)
        self.manual_name_var.set(key)

    def choose_manual_video(self):
        path=filedialog.askopenfilename(parent=self,title="انتخاب ویدئوی مسابقه",filetypes=[("Video files","*.mp4 *.mkv *.avi *.mov *.m4v"),("All files","*.*")])
        if path:
            self.manual_video_var.set(path)
            if hasattr(self,"auto_video_var"):
                self.auto_video_var.set(path); self.update_auto_video_info(path)
            self.manual_seed_boxes={}; self.manual_snapshots={}; self.manual_current_frame_no=None
            self.refresh_manual_seed_list(); self.refresh_manual_snapshots()
            self.manual_status_var.set("ویدئو انتخاب شد. زمان دلخواه را وارد کن، فریم را نمایش بده و کادرها را ثبت کن.")

    def choose_manual_model(self):
        path=filedialog.askopenfilename(parent=self,title="انتخاب وزن مدل",filetypes=[("YOLO weights","*.pt *.onnx *.engine"),("All files","*.*")])
        if path:
            self.manual_model_var.set(path)
            if hasattr(self,"auto_model_var"): self.auto_model_var.set(path)

    def load_manual_frame(self):
        path=self.manual_video_var.get().strip()
        if not path or not os.path.isfile(path):
            messagebox.showwarning("ویدئو","ابتدا ویدئوی معتبر انتخاب کن.",parent=self); return
        try:
            import cv2, numpy as np
            # Preserve annotations on the frame being left before loading another timestamp.
            if self.manual_current_frame_no is not None:
                if self.manual_seed_boxes:
                    self.manual_snapshots[int(self.manual_current_frame_no)]={k:dict(v) for k,v in self.manual_seed_boxes.items()}
                else:
                    self.manual_snapshots.pop(int(self.manual_current_frame_no),None)
                self.refresh_manual_snapshots()
            sec=max(0.0,float(normalize_digits(self.manual_time_var.get().strip() or "0")))
            cap=cv2.VideoCapture(path)
            if not cap.isOpened():raise RuntimeError("ویدئو باز نشد.")
            fps=cap.get(cv2.CAP_PROP_FPS) or 25.0; total=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            frame_no=min(max(0,int(sec*fps)),max(0,total-1)); cap.set(cv2.CAP_PROP_POS_FRAMES,frame_no)
            ok,frame=cap.read(); cap.release()
            if not ok:raise RuntimeError("فریم در زمان انتخاب‌شده خوانده نشد.")
            self.manual_video_fps=float(fps); self.manual_video_total_frames=total
            self.manual_frame_bgr=frame
            self.manual_zoom=1.0
            self.manual_current_frame_no=frame_no
            self.render_manual_frame()
            self.manual_seed_boxes={k:dict(v) for k,v in self.manual_snapshots.get(frame_no,{}).items()}
            self.manual_time_var.set(f"{frame_no/fps:.3f}")
            self.manual_status_var.set(f"فریم {frame_no:,} از {total:,} | زمان {frame_no/fps:.2f} ثانیه. کادرها را مشخص و «ثبت فریم جاری» را بزن.")
            self.refresh_manual_seed_list(); self.redraw_manual_seed_boxes()
        except Exception as e:
            messagebox.showerror("بارگذاری فریم",str(e),parent=self)

    def render_manual_frame(self):
        """Render the current video frame at the selected zoom and redraw its annotations."""
        if self.manual_frame_bgr is None:
            return
        import cv2
        h,w=self.manual_frame_bgr.shape[:2]
        self.manual_canvas.update_idletasks()
        cw=max(320,self.manual_canvas.winfo_width()); ch=max(240,self.manual_canvas.winfo_height())
        fit=min((cw-12)/w,(ch-12)/h,1.0)
        scale=max(0.1,min(6.0,fit*self.manual_zoom))
        nw=max(1,int(w*scale)); nh=max(1,int(h*scale))
        interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR
        resized=cv2.resize(self.manual_frame_bgr,(nw,nh),interpolation=interpolation)
        ok,encoded=cv2.imencode('.png',resized)
        if not ok: raise RuntimeError("نمایش فریم ساخته نشد.")
        self.manual_photo=tk.PhotoImage(data=base64.b64encode(encoded.tobytes()).decode("ascii"))
        ox=max(0,(cw-nw)//2); oy=max(0,(ch-nh)//2)
        self.manual_image_scale=scale; self.manual_image_offset=(ox,oy)
        self.manual_canvas.delete("all")
        self.manual_canvas.create_image(ox,oy,image=self.manual_photo,anchor="nw",tags=("frame",))
        self.manual_canvas_image=(ox,oy,nw,nh)
        self.manual_canvas.configure(scrollregion=(0,0,max(cw,nw+ox),max(ch,nh+oy)))
        self.redraw_manual_seed_boxes()

    def zoom_manual_frame(self,factor):
        if self.manual_frame_bgr is None:return
        self.manual_zoom=max(0.25,min(5.0,self.manual_zoom*float(factor)))
        self.render_manual_frame()

    def reset_manual_zoom(self):
        if self.manual_frame_bgr is None:return
        self.manual_zoom=1.0
        self.render_manual_frame()

    def _manual_mousewheel_zoom(self,event):
        self.zoom_manual_frame(1.15 if event.delta>0 else 0.87)
        return "break"

    def open_manual_reference_viewer(self):
        if not self.manual_snapshots:
            messagebox.showinfo("فریم‌های ثبت‌شده","هنوز فریم راهنمایی ثبت نشده است.",parent=self)
            return
        win=tk.Toplevel(self); win.title("بازبینی فریم‌های ثبت‌شده و محل بازیکن‌ها"); win.geometry("1200x760"); win.minsize(900,560); win.configure(bg=BG)
        win.transient(self)
        left=tk.Frame(win,bg=PANEL,width=260); left.pack(side="right",fill="y",padx=8,pady=8); left.pack_propagate(False)
        self.lbl(left,"فریم‌های ذخیره‌شده",12,GOLD,True).pack(anchor="e",padx=10,pady=8)
        lb=tk.Listbox(left,bg="#101820",fg=FG,selectbackground="#3B596C",justify="right",height=20,exportselection=False)
        lb.pack(fill="both",expand=True,padx=8,pady=5)
        frames=sorted(self.manual_snapshots)
        for fr in frames:
            boxes=self.manual_snapshots[fr]
            lb.insert("end",f"{fr/self.manual_video_fps:.2f} ثانیه | {len(boxes)} مورد")
        right=tk.Frame(win,bg=PANEL); right.pack(side="left",fill="both",expand=True,padx=8,pady=8)
        bar=tk.Frame(right,bg=PANEL); bar.pack(fill="x",pady=5)
        state={"zoom":1.0,"frame":None,"photo":None,"boxes":{},"scale":1.0,"offset":(0,0),"canvas_image":None}
        canvas_wrap=tk.Frame(right,bg=PANEL); canvas_wrap.pack(fill="both",expand=True)
        cv=tk.Canvas(canvas_wrap,bg="#080D11",highlightthickness=1,highlightbackground="#405463")
        xb=ttk.Scrollbar(canvas_wrap,orient="horizontal",command=cv.xview); yb=ttk.Scrollbar(canvas_wrap,orient="vertical",command=cv.yview)
        cv.configure(xscrollcommand=xb.set,yscrollcommand=yb.set)
        cv.grid(row=0,column=0,sticky="nsew"); yb.grid(row=0,column=1,sticky="ns"); xb.grid(row=1,column=0,sticky="ew")
        canvas_wrap.rowconfigure(0,weight=1); canvas_wrap.columnconfigure(0,weight=1)
        def render_ref():
            if state["frame"] is None:return
            import cv2
            h,w=state["frame"].shape[:2]; cv.update_idletasks()
            cw=max(320,cv.winfo_width()); ch=max(240,cv.winfo_height())
            fit=min((cw-12)/w,(ch-12)/h,1.0); scale=max(0.1,min(6.0,fit*state["zoom"]))
            nw=max(1,int(w*scale)); nh=max(1,int(h*scale))
            resized=cv2.resize(state["frame"],(nw,nh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
            ok,enc=cv2.imencode('.png',resized)
            if not ok:return
            state["photo"]=tk.PhotoImage(data=base64.b64encode(enc.tobytes()).decode("ascii"))
            ox=max(0,(cw-nw)//2); oy=max(0,(ch-nh)//2); state["scale"]=scale; state["offset"]=(ox,oy)
            cv.delete("all"); cv.create_image(ox,oy,image=state["photo"],anchor="nw")
            cv.configure(scrollregion=(0,0,max(cw,nw+ox),max(ch,nh+oy)))
            for key,item in state["boxes"].items():
                x1,y1,x2,y2=item["bbox"]; color="#F2C14E" if key!="توپ" else "#FF6B6B"
                cv.create_rectangle(ox+x1*scale,oy+y1*scale,ox+x2*scale,oy+y2*scale,outline=color,width=2)
                cv.create_text(ox+x1*scale+4,oy+y1*scale+4,text=key,anchor="nw",fill=color,font=(USER_FONT,10,"bold"))
        def load_ref(event=None):
            sel=lb.curselection()
            if not sel:return
            fr=frames[sel[0]]
            import cv2
            cap=cv2.VideoCapture(self.manual_video_var.get().strip())
            cap.set(cv2.CAP_PROP_POS_FRAMES,int(fr)); ok,frame=cap.read(); cap.release()
            if not ok:
                messagebox.showerror("خواندن فریم","امکان خواندن این فریم از ویدئو وجود ندارد.",parent=win); return
            state["frame"]=frame; state["boxes"]={k:dict(v) for k,v in self.manual_snapshots.get(fr,{}).items()}; state["zoom"]=1.0
            render_ref()
            status.set(f"فریم {fr} | {fr/self.manual_video_fps:.2f} ثانیه — کادرها محل ثبت‌شده بازیکن‌ها را نشان می‌دهند.")
        def zoom_ref(factor):
            if state["frame"] is None:return
            state["zoom"]=max(0.25,min(5.0,state["zoom"]*factor)); render_ref()
        self.btn(bar,"+ زوم",lambda:zoom_ref(1.25)).pack(side="right",padx=3)
        self.btn(bar,"− زوم",lambda:zoom_ref(0.8)).pack(side="right",padx=3)
        self.btn(bar,"اندازه مناسب",lambda:(state.update(zoom=1.0),render_ref())).pack(side="right",padx=3)
        status=tk.StringVar(value="یک فریم از فهرست انتخاب کن تا تصویر و محل کادرهای بازیکن‌ها نمایش داده شود.")
        tk.Label(right,textvariable=status,bg=PANEL,fg=MUTED,anchor="e",justify="right").pack(fill="x",pady=5)
        lb.bind("<<ListboxSelect>>",load_ref)
        cv.bind("<MouseWheel>",lambda e:(zoom_ref(1.15 if e.delta>0 else 0.87),"break")[1])
        cv.bind("<Button-4>",lambda e:zoom_ref(1.15)); cv.bind("<Button-5>",lambda e:zoom_ref(0.87))
        lb.selection_set(0); load_ref()

    def save_manual_snapshot(self):
        if self.manual_current_frame_no is None:
            messagebox.showinfo("ثبت فریم","ابتدا یک فریم از ویدئو نمایش بده.",parent=self); return
        if not any(k!="توپ" for k in self.manual_seed_boxes):
            messagebox.showwarning("فریم خالی","برای ثبت فریم، حداقل یک بازیکن را مشخص کن. توپ اختیاری است.",parent=self); return
        fr=int(self.manual_current_frame_no)
        self.manual_snapshots[fr]={k:dict(v) for k,v in self.manual_seed_boxes.items()}
        self.refresh_manual_snapshots()
        self.manual_status_var.set(f"فریم {fr} ({fr/self.manual_video_fps:.2f} ثانیه) با {len(self.manual_seed_boxes)} مورد راهنما ذخیره شد. می‌توانی زمان دیگری را بارگذاری کنی.")

    def refresh_manual_snapshots(self):
        if not hasattr(self,"manual_snapshot_list"):return
        self.manual_snapshot_list.delete(0,"end")
        for fr,items in sorted(self.manual_snapshots.items()):
            self.manual_snapshot_list.insert("end",f"{fr/self.manual_video_fps:.2f} ثانیه | {len(items)} مورد")

    def load_manual_snapshot(self,event=None):
        if not hasattr(self,"manual_snapshot_list"):return
        sel=self.manual_snapshot_list.curselection()
        if not sel:return
        fr=sorted(self.manual_snapshots)[sel[0]]
        self.manual_time_var.set(f"{fr/self.manual_video_fps:.3f}")
        self.load_manual_frame()

    def remove_manual_snapshot(self):
        sel=self.manual_snapshot_list.curselection()
        if not sel:return
        fr=sorted(self.manual_snapshots)[sel[0]]
        self.manual_snapshots.pop(fr,None)
        if self.manual_current_frame_no==fr:self.manual_seed_boxes={}; self.refresh_manual_seed_list(); self.redraw_manual_seed_boxes()
        self.refresh_manual_snapshots()
        self.manual_status_var.set(f"فریم راهنمای {fr/self.manual_video_fps:.2f} ثانیه حذف شد.")

    def _manual_canvas_to_frame(self,x,y):
        if self.manual_frame_bgr is None or not self.manual_canvas_image:return None
        ox,oy,nw,nh=self.manual_canvas_image
        x=self.manual_canvas.canvasx(x); y=self.manual_canvas.canvasy(y)
        if x<ox or y<oy or x>ox+nw or y>oy+nh:return None
        scale=self.manual_image_scale
        return (x-ox)/scale,(y-oy)/scale

    def manual_box_start(self,event):
        pt=self._manual_canvas_to_frame(event.x,event.y)
        if pt is None:return
        cx=self.manual_canvas.canvasx(event.x); cy=self.manual_canvas.canvasy(event.y)
        self.manual_drag_start=(event.x,event.y)
        if self.manual_temp_rect:self.manual_canvas.delete(self.manual_temp_rect)
        self.manual_temp_rect=self.manual_canvas.create_rectangle(cx,cy,cx,cy,outline=GOLD,width=2,dash=(4,2))

    def manual_box_motion(self,event):
        if self.manual_drag_start and self.manual_temp_rect:
            x0,y0=self.manual_drag_start
            self.manual_canvas.coords(self.manual_temp_rect,self.manual_canvas.canvasx(x0),self.manual_canvas.canvasy(y0),self.manual_canvas.canvasx(event.x),self.manual_canvas.canvasy(event.y))

    def manual_box_end(self,event):
        if not self.manual_drag_start:return
        start=self._manual_canvas_to_frame(*self.manual_drag_start); end=self._manual_canvas_to_frame(event.x,event.y)
        self.manual_drag_start=None
        if self.manual_temp_rect:self.manual_canvas.delete(self.manual_temp_rect); self.manual_temp_rect=None
        if not start or not end:return
        x1,y1=map(int,(min(start[0],end[0]),min(start[1],end[1])))
        x2,y2=map(int,(max(start[0],end[0]),max(start[1],end[1])))
        if x2-x1<5 or y2-y1<5:return
        key=self.manual_object_var.get(); team=self.manual_team_var.get(); name=self.manual_name_var.get().strip() or key
        self.manual_seed_boxes[key]={"team":team,"name":name,"bbox":[x1,y1,x2,y2]}
        if key in getattr(self,"manual_player_ids",{}):
            self.manual_seed_boxes[key]["player_id"]=self.manual_player_ids[key]
        self.refresh_manual_seed_list(); self.redraw_manual_seed_boxes()
        self.manual_status_var.set(f"کادر {key} ثبت شد. مورد بعدی را از فهرست انتخاب کن.")

    def refresh_manual_seed_list(self):
        if not hasattr(self,"manual_seed_list"):return
        self.manual_seed_list.delete(0,"end")
        for key in self.manual_object_combo["values"]:
            item=self.manual_seed_boxes.get(key)
            self.manual_seed_list.insert("end",f"{key}  |  {item['name']}" if item else f"{key}  |  تعیین نشده")

    def redraw_manual_seed_boxes(self):
        if not self.manual_canvas_image:return
        self.manual_canvas.delete("seed")
        ox,oy,_,_=self.manual_canvas_image; sc=self.manual_image_scale
        for key,item in self.manual_seed_boxes.items():
            x1,y1,x2,y2=item["bbox"]; color="#F2C14E" if key!="توپ" else "#FF6B6B"
            self.manual_canvas.create_rectangle(ox+x1*sc,oy+y1*sc,ox+x2*sc,oy+y2*sc,outline=color,width=2,tags=("seed",))
            self.manual_canvas.create_text(ox+x1*sc+4,oy+y1*sc+4,text=key,anchor="nw",fill=color,font=(USER_FONT,9,"bold"),tags=("seed",))

    def remove_manual_seed(self):
        key=self.manual_object_var.get()
        self.manual_seed_boxes.pop(key,None); self.refresh_manual_seed_list(); self.redraw_manual_seed_boxes()

    def clear_manual_seeds(self):
        self.manual_seed_boxes={}
        if self.manual_current_frame_no is not None:self.manual_snapshots.pop(int(self.manual_current_frame_no),None)
        self.refresh_manual_seed_list(); self.refresh_manual_snapshots(); self.redraw_manual_seed_boxes()

    @staticmethod
    def _manual_iou(a,b):
        x1=max(a[0],b[0]); y1=max(a[1],b[1]); x2=min(a[2],b[2]); y2=min(a[3],b[3])
        inter=max(0,x2-x1)*max(0,y2-y1)
        aa=max(0,a[2]-a[0])*max(0,a[3]-a[1]); bb=max(0,b[2]-b[0])*max(0,b[3]-b[1])
        return inter/max(1,aa+bb-inter)

    def start_manual_tracking(self):
        video=self.manual_video_var.get().strip(); model_path=DEFAULT_MODEL_PATH
        self.manual_model_var.set(model_path)
        if not video or not os.path.isfile(video):
            messagebox.showwarning("ویدئو","ابتدا ویدئو را انتخاب کن.",parent=self); return
        player_seeds=[k for k in self.manual_seed_boxes if k!="توپ"]
        if not player_seeds:
            messagebox.showwarning("معرفی ناقص","حداقل یک بازیکن را روی فریم معرفی کن؛ معرفی توپ اختیاری است.",parent=self); return
        if getattr(self,"_manual_tracking_running",False) or getattr(self,"_auto_tracking_running",False):
            messagebox.showwarning("پردازش فعال","یک پردازش رهگیری در حال اجراست. تا پایان آن صبر کن.",parent=self); return
        if not model_path or not os.path.isfile(model_path):
            messagebox.showerror("مدل داخلی پیدا نشد","فایل yolov8n.pt همراه پروژه نیست. پوشه کامل پروژه را استخراج کن و دوباره اجرا کن.",parent=self); return
        try:
            import ultralytics  # noqa: F401
        except Exception as e:
            messagebox.showerror("کتابخانه لازم است",f"Ultralytics در این پایتون نصب نیست:\n{e}",parent=self); return
        try:
            import cv2
            cap=cv2.VideoCapture(video); fps=cap.get(cv2.CAP_PROP_FPS) or 25.0; total=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0); cap.release()
            seed_sec=max(0.0,float(normalize_digits(self.manual_time_var.get().strip() or "0")))
            seed_frame=int(seed_sec*fps)
            if total and seed_frame>=total:raise ValueError("زمان فریم مرجع از مدت ویدئو بیشتر است.")
            out_dir=os.path.join(APP_DIR,"ManualTracking"); os.makedirs(out_dir,exist_ok=True)
            stamp=datetime.now().strftime("%Y%m%d_%H%M%S")
            output=os.path.join(out_dir,f"manual_tracking_{stamp}.csv")
            seed_snapshot={k:dict(v) for k,v in self.manual_seed_boxes.items()}
            project_path=output.replace(".csv","_project.json")
            with open(project_path,"w",encoding="utf-8") as pf:
                json.dump({"video":video,"model":model_path,"seed_frame":seed_frame,"fps":fps,"seeds":seed_snapshot},pf,ensure_ascii=False,indent=2)
            self.manual_progress.configure(maximum=max(1,total-seed_frame),value=0)
            self.manual_status_var.set("ردیابی در حال اجراست؛ پردازش ممکن است روی CPU زمان‌بر باشد.")
            self._manual_tracking_running=True
            threading.Thread(target=self._manual_tracking_worker,args=(video,model_path,seed_frame,fps,total,seed_snapshot,output),daemon=True).start()
        except Exception as e:
            messagebox.showerror("شروع ردیابی",str(e),parent=self)

    def _manual_tracking_worker(self,video,model_path,seed_frame,fps,total,seeds,output):
        error=""; frame_count=0; rows_out=0
        try:
            import csv
            from ultralytics import YOLO
            model=YOLO(model_path)
            assigned={}; used=set(); header=["frame","seconds","object_key","name","team","track_id","class_id","confidence","x1","y1","x2","y2"]
            with open(output,"w",newline="",encoding="utf-8-sig") as f:
                writer=csv.writer(f); writer.writerow(header)
                results=model.track(source=video,stream=True,persist=True,tracker="bytetrack.yaml",conf=0.20,
                                    classes=[0,32],device="cpu",vid_stride=1,verbose=False)
                for idx,result in enumerate(results):
                    frame_count=idx+1
                    if idx==seed_frame:
                        boxes=getattr(result,"boxes",None)
                        if boxes is None or len(boxes)==0:raise RuntimeError("در فریم مرجع YOLO هیچ بازیکن یا توپی تشخیص نداد. فریم واضح‌تری انتخاب کن.")
                        xyxy=boxes.xyxy.cpu().tolist(); cls=boxes.cls.cpu().tolist(); conf=boxes.conf.cpu().tolist()
                        ids=boxes.id.int().cpu().tolist() if getattr(boxes,"id",None) is not None else [-1]*len(xyxy)
                        candidates=[(list(map(float,b)),int(c),float(cf),int(t)) for b,c,cf,t in zip(xyxy,cls,conf,ids) if t is not None and int(t)>=0]
                        for key,seed in seeds.items():
                            want_cls=32 if key=="توپ" else 0
                            opts=[(self._manual_iou(seed["bbox"],b),b,c,cf,t) for b,c,cf,t in candidates if c==want_cls and t not in used]
                            if not opts:continue
                            score,b,c,cf,tid=max(opts,key=lambda x:x[0])
                            if score<0.03:continue
                            assigned[tid]=(key,seed["name"],seed["team"],want_cls); used.add(tid)
                    if idx>=seed_frame and assigned:
                        boxes=getattr(result,"boxes",None)
                        if boxes is not None and len(boxes):
                            xyxy=boxes.xyxy.cpu().tolist(); cls=boxes.cls.cpu().tolist(); conf=boxes.conf.cpu().tolist()
                            ids=boxes.id.int().cpu().tolist() if getattr(boxes,"id",None) is not None else [-1]*len(xyxy)
                            for b,c,cf,tid in zip(xyxy,cls,conf,ids):
                                tid=int(tid) if tid is not None else -1
                                if tid in assigned:
                                    key,name,team,want_cls=assigned[tid]
                                    writer.writerow([idx,round(idx/fps,3),key,name,team,tid,int(c),round(float(cf),4),*map(lambda z:round(float(z),2),b)])
                                    rows_out+=1
                    if idx%25==0:
                        try:self.after(0,lambda n=idx-seed_frame:self._manual_tracking_progress(n,total-seed_frame))
                        except Exception:pass
            matched_keys={v[0] for v in assigned.values()}
            unmatched=[k for k in seeds if k not in matched_keys]
            if not any(k!="توپ" for k in matched_keys):
                raise RuntimeError("برای هیچ‌یک از بازیکنان معرفی‌شده شناسه ردیابی پیدا نشد. کادرها را دقیق‌تر مشخص کن یا فریم واضح‌تری انتخاب کن.")
            if unmatched:
                meta_note="موارد بدون شناسه ردیابی: "+", ".join(unmatched)
            else:
                meta_note=""
            meta={"video":video,"seed_frame":seed_frame,"fps":fps,"assigned_tracks":{str(t):{"object":v[0],"name":v[1],"team":v[2]} for t,v in assigned.items()},"csv":output,"rows":rows_out,"unmatched":unmatched,"note":meta_note}
            with open(output.replace(".csv","_summary.json"),"w",encoding="utf-8") as mf:json.dump(meta,mf,ensure_ascii=False,indent=2)
        except Exception as e:error=str(e)
        try:self.after(0,lambda:self._manual_tracking_finished(output,frame_count,rows_out,error))
        except Exception:pass

    def _manual_tracking_progress(self,count,total):
        if hasattr(self,"manual_progress"):
            self.manual_progress.configure(value=min(max(0,count),max(1,total)))
            self.manual_status_var.set(f"ردیابی در حال انجام است: {count:,} فریم از {total:,}")

    def _manual_tracking_finished(self,output,frames,rows_count,error):
        self._manual_tracking_running=False
        if error:
            self.manual_status_var.set("ردیابی کامل نشد: "+error[:180])
            messagebox.showerror("ردیابی دستی",error,parent=self); return
        self.manual_status_var.set(f"ردیابی تمام شد؛ {rows_count:,} ردیف ثبت شد. خروجی: {output}")
        messagebox.showinfo("پایان ردیابی",f"ردیابی موارد معرفی‌شده تمام شد.\nفریم‌های پردازش‌شده: {frames:,}\nردیف‌های ثبت‌شده: {rows_count:,}\n\nفایل CSV مستقل:\n{output}\n\nرویدادهای حاصل از رهگیری باید بازبینی شوند؛ این خروجی به‌تنهایی پاس قطعی محسوب نمی‌شود.",parent=self)

    def choose_auto_video(self):
        path=filedialog.askopenfilename(parent=self,title="انتخاب ویدیوی کامل مسابقه",filetypes=[("Video files","*.mp4 *.mkv *.avi *.mov *.m4v"),("All files","*.*")])
        if not path:return
        self.auto_video_var.set(path)
        if hasattr(self,"manual_video_var"): self.manual_video_var.set(path)
        self.update_auto_video_info(path)

    def update_auto_video_info(self,path):
        try:
            import cv2
            cap=cv2.VideoCapture(path)
            if not cap.isOpened(): raise RuntimeError("خواندن ویدیو ممکن نشد")
            fps=cap.get(cv2.CAP_PROP_FPS) or 0; frames=cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
            width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0); height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0); cap.release()
            duration=frames/fps if fps>0 else 0
            self.auto_video_info.config(text=f"{width}×{height} | {fps:.2f} FPS | مدت {int(duration//60):02d}:{int(duration%60):02d}")
        except Exception as e:
            self.auto_video_info.config(text=f"مشخصات ویدیو خوانده نشد: {e}")

    def choose_auto_model(self):
        path=filedialog.askopenfilename(parent=self,title="انتخاب مدل جایگزین (اختیاری)",filetypes=[("Model weights","*.pt *.onnx *.engine"),("All files","*.*")])
        if not path:return
        self.auto_model_var.set(path)
        if hasattr(self,"manual_model_var"): self.manual_model_var.set(path)
        try:
            import ultralytics
            info="کتابخانه Ultralytics نصب است؛ سازگاری وزن باید هنگام راه‌اندازی موتور بررسی شود."
        except Exception:
            info="فایل مدل انتخاب شد؛ کتابخانه اجرای مدل هنوز نصب نیست. برای اجرای کاملاً آفلاین باید بسته‌ها و وزن‌ها از قبل روی سیستم موجود باشند."
        self.auto_model_info.config(text=info)

    def start_auto_tracking(self):
        if getattr(self,"_auto_tracking_running",False) or getattr(self,"_manual_tracking_running",False):
            messagebox.showwarning("پردازش فعال","یک پردازش رهگیری در حال اجراست. تا پایان آن صبر کن.",parent=self); return
        video=self.auto_video_var.get().strip(); model=DEFAULT_MODEL_PATH
        self.auto_model_var.set(model)
        if not video or not os.path.isfile(video):
            messagebox.showwarning("ویدیو","ابتدا فایل ویدیوی مسابقه را انتخاب کن.",parent=self);return
        if not model or not os.path.isfile(model):
            messagebox.showerror("مدل داخلی پیدا نشد","فایل yolov8n.pt کنار برنامه یا داخل بسته نصب پیدا نشد. پوشه کامل پروژه را استخراج کن و دوباره اجرا کن.",parent=self);return
        try:
            import ultralytics  # noqa: F401
        except Exception:
            messagebox.showerror("نیازمندی اجرا","کتابخانه Ultralytics روی این محیط نصب نیست. برای اجرای کاملاً آفلاین باید بسته و وابستگی‌های آن از قبل نصب شده باشند.",parent=self);return
        seed_count=len(getattr(self,"manual_snapshots",{})) + int(bool(getattr(self,"manual_current_frame_no",None) is not None and getattr(self,"manual_seed_boxes",{})))
        if not messagebox.askyesno("شروع تحلیل یکپارچه", f"پردازش ویدیو شروع شود؟\n\nفریم‌های راهنمای ثبت‌شده: {seed_count}\nدر صورت وجود فریم راهنما، شناسه‌های دستی در چند زمان به ردیابی خودکار متصل می‌شوند. برای تطبیق دقیق فریم‌ها، پردازش تصویر به‌صورت فریم‌به‌فریم انجام می‌شود و ممکن است زمان‌بر باشد.\n\nخروجی هنوز نیازمند بازبینی مربی است.",parent=self):return
        try:
            self.save_auto_analysis_settings(quiet=True)
            import cv2
            cap=cv2.VideoCapture(video)
            if not cap.isOpened(): raise RuntimeError("فایل ویدیو قابل خواندن نیست.")
            fps=cap.get(cv2.CAP_PROP_FPS) or 25; frames=int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0); cap.release()
            stride=max(1,int(self.auto_stride_var.get() or 5)); total=max(1,frames)
            # Capture the currently visible annotations too, then combine every marked frame.
            if self.manual_current_frame_no is not None and self.manual_seed_boxes:
                self.manual_snapshots[int(self.manual_current_frame_no)]={k:dict(v) for k,v in self.manual_seed_boxes.items()}
            seed_snapshots={int(fr):{k:dict(v) for k,v in items.items()} for fr,items in self.manual_snapshots.items() if items}
            seed_count=sum(len(x) for x in seed_snapshots.values())
            if seed_count:
                player_seed_count=sum(1 for items in seed_snapshots.values() for k in items if k!="توپ")
                if not player_seed_count:
                    messagebox.showwarning("فریم راهنما","فریم‌های ثبت‌شده باید دست‌کم یک بازیکن داشته باشند.",parent=self); return
            with connect() as c:
                c.execute("DELETE FROM auto_detections WHERE match_id=?",(self.active(),))
                c.execute("UPDATE auto_analysis_settings SET status='tracking' WHERE match_id=?",(self.active(),))
                self.auto_progress.configure(maximum=100,value=0)
                self.auto_event_progress.configure(maximum=100,value=0)
            self.auto_track_percent_var.set("ردیابی و شناسایی: شروع شد | ۰٪")
            self.auto_event_percent_var.set("تحلیل تیم‌ها، مالکیت و رویدادها: در انتظار | ۰٪")
            self.auto_status.config(text="ردیابی در حال اجراست؛ پنجره برنامه را نبند.",fg=GOLD)
            self._auto_tracking_running=True
            worker=threading.Thread(target=self._auto_tracking_worker,args=(self.active(),video,model,stride,fps,total,seed_snapshots),daemon=True)
            worker.start()
        except Exception as e:
            messagebox.showerror("شروع ردیابی",str(e),parent=self)

    def _auto_tracking_worker(self,match_id,video,model_path,stride,fps,total,seed_snapshots=None):
        """Track the full video and use annotations from multiple sampled frames to label stable track IDs."""
        count=0; detections=0; error=""; seed_snapshots=seed_snapshots or {}; track_labels={}; matched_seeds=set()
        try:
            import cv2
            from ultralytics import YOLO
            model=YOLO(model_path)
            # To hit arbitrary manually selected timestamps exactly, inference runs frame-by-frame.
            # Only sampled frames and annotated frames are written to the database.
            results=model.track(source=video,stream=True,persist=True,tracker="bytetrack.yaml",conf=0.25,
                                classes=[0,32],device="cpu",vid_stride=1,verbose=False)
            batch=[]
            for frame_no,result in enumerate(results):
                count=frame_no+1
                boxes=getattr(result,"boxes",None)
                xyxy=boxes.xyxy.cpu().tolist() if boxes is not None and len(boxes) else []
                confs=boxes.conf.cpu().tolist() if boxes is not None and len(boxes) else []
                classes=boxes.cls.cpu().tolist() if boxes is not None and len(boxes) else []
                ids=boxes.id.int().cpu().tolist() if boxes is not None and len(boxes) and getattr(boxes,"id",None) is not None else [-1]*len(xyxy)
                # At each manually annotated frame, associate each rectangle with a YOLO/ByteTrack ID.
                if frame_no in seed_snapshots:
                    used=set()
                    candidates=[(list(map(float,b)),int(cl),float(cf),int(tid)) for b,cl,cf,tid in zip(xyxy,classes,confs,ids) if tid is not None and int(tid)>=0]
                    for key,seed in seed_snapshots[frame_no].items():
                        wanted_class=32 if key=="توپ" else 0
                        options=[]
                        for box,cid,cf,tid in candidates:
                            if cid!=wanted_class or tid in used:continue
                            iou=self._manual_iou(seed["bbox"],box)
                            # Also allow a manually drawn box whose center falls inside a detector box.
                            sx=(seed["bbox"][0]+seed["bbox"][2])/2; sy=(seed["bbox"][1]+seed["bbox"][3])/2
                            center_inside=(box[0]<=sx<=box[2] and box[1]<=sy<=box[3])
                            score=max(iou,0.08 if center_inside else 0.0)
                            options.append((score,box,cid,cf,tid))
                        if options:
                            score,box,cid,cf,tid=max(options,key=lambda x:x[0])
                            if score>=0.05:
                                team=str(seed.get("team","A")) if key!="توپ" else ""
                                name=str(seed.get("name",key))
                                track_labels[tid]={"key":key,"name":name,"team":team,"class_id":wanted_class}
                                matched_seeds.add((frame_no,key)); used.add(tid)
                # Store the requested regular samples plus every manually annotated frame.
                if frame_no%max(1,stride)==0 or frame_no in seed_snapshots:
                    names=getattr(result,"names",{})
                    for box,cf,cl,tid in zip(xyxy,confs,classes,ids):
                        cid=int(cl); tid=int(tid) if tid is not None else -1
                        cname=str(names.get(cid,cid)) if isinstance(names,dict) else str(cid)
                        if tid in track_labels:
                            label=track_labels[tid]
                            cname=f"{cname}|MANUAL|{label['key']}|{label['team']}|{label['name']}"
                        batch.append((match_id,frame_no/float(fps or 25),frame_no,cid,cname,tid,float(cf),*map(float,box)))
                        detections+=1
                if len(batch)>=500:
                    with connect() as c:c.executemany("""INSERT INTO auto_detections(match_id,video_seconds,frame_number,class_id,class_name,track_id,confidence,x1,y1,x2,y2)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",batch)
                    batch=[]
                if count%25==0:self.after(0,lambda n=count,d=detections:self._auto_tracking_progress(n,total,d))
            if batch:
                with connect() as c:c.executemany("""INSERT INTO auto_detections(match_id,video_seconds,frame_number,class_id,class_name,track_id,confidence,x1,y1,x2,y2)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",batch)
            # Backfill manual identity/team labels to all sampled rows for matched track IDs.
            with connect() as c:
                for tid,label in track_labels.items():
                    prefix="person" if label["class_id"]==0 else "sports ball"
                    marker=f"{prefix}|MANUAL|{label['key']}|{label['team']}|{label['name']}"
                    c.execute("UPDATE auto_detections SET class_name=? WHERE match_id=? AND track_id=? AND class_id=?",(marker,match_id,int(tid),int(label["class_id"])))
            unmatched=[]
            for fr,items in seed_snapshots.items():
                for key in items:
                    if (fr,key) not in matched_seeds:unmatched.append(f"{key}@{fr}")
            if seed_snapshots and not any(v["class_id"]==0 for v in track_labels.values()):
                raise RuntimeError("هیچ‌یک از کادرهای بازیکنان به شناسه رهگیری متصل نشد. کادرها را دقیق‌تر بکش و چند فریم واضح‌تر انتخاب کن.")
            if unmatched:
                note="کادرهای بدون تطبیق: "+", ".join(unmatched[:20])
                with connect() as c:c.execute("UPDATE auto_analysis_settings SET status='detections_ready' WHERE match_id=?",(match_id,))
            else:note=""
            with connect() as c:c.execute("UPDATE auto_analysis_settings SET status=? WHERE match_id=?",("tracking_error" if error else "detections_ready",match_id))
            if note:self.after(0,lambda n=note:self.auto_status.config(text=n,fg=GOLD))
        except Exception as e:
            error=str(e)
            try:
                with connect() as c:c.execute("UPDATE auto_analysis_settings SET status='tracking_error' WHERE match_id=?",(match_id,))
            except Exception:pass
        self.after(0,lambda:self._auto_tracking_finished(count,detections,error,total))

    def _auto_tracking_progress(self,count,total,detections):
        if not hasattr(self,"auto_progress"):return
        pct=min(99,int(100*count/max(1,total)))
        self.auto_progress.configure(value=pct)
        self.auto_track_percent_var.set(f"ردیابی و شناسایی: {pct}٪ | {count:,} از {total:,} فریم")
        self.auto_status.config(text=f"ردیابی: {count:,} از {total:,} فریم | {detections:,} تشخیص ذخیره‌شده",fg=GOLD)

    def _auto_tracking_finished(self,count,detections,error,total):
        self._auto_tracking_running=False
        if error:
            pct=min(99,int(100*count/max(1,total)))
            self.auto_progress.configure(value=pct)
            self.auto_track_percent_var.set(f"ردیابی و شناسایی: متوقف شد | {pct}٪")
            self.auto_status.config(text=f"ردیابی متوقف شد: {error[:180]}",fg=RED)
            messagebox.showerror("خطای ردیابی",error,parent=self)
        else:
            self.auto_progress.configure(value=100)
            self.auto_track_percent_var.set("ردیابی و شناسایی: تکمیل شد | ۱۰۰٪")
            self.auto_status.config(text=f"پردازش ویدیو تمام شد: {count:,} فریم بررسی و {detections:,} تشخیص ذخیره شد. تحلیل بعدی آغاز می‌شود.",fg=GREEN)
            self.start_auto_event_analysis(confirm=False)


    def start_auto_event_analysis(self,confirm=True):
        """Derive tentative team possession and pass/turnover candidates from local detections."""
        mid=self.active()
        if getattr(self,"_auto_tracking_running",False) or getattr(self,"_manual_tracking_running",False):
            messagebox.showwarning("پردازش فعال","تا پایان رهگیری فعلی، تحلیل رویدادها را شروع نکن.",parent=self); return
        if getattr(self,"_auto_event_analysis_running",False):
            messagebox.showinfo("تحلیل آفلاین","تحلیل رویدادها در حال اجراست.",parent=self); return
        settings=rows("SELECT * FROM auto_analysis_settings WHERE match_id=?",(mid,))
        if not settings or settings[0]["status"] not in ("detections_ready","events_ready"):
            messagebox.showwarning("ابتدا ردیابی","ابتدا ردیابی ویدیو را کامل کن؛ سپس این مرحله را اجرا کن.",parent=self); return
        detections=rows("""SELECT video_seconds,frame_number,class_id,class_name,track_id,confidence,x1,y1,x2,y2
                           FROM auto_detections WHERE match_id=? ORDER BY frame_number""",(mid,))
        if not detections:
            messagebox.showwarning("داده‌ای وجود ندارد","برای این مسابقه تشخیصی ذخیره نشده است.",parent=self); return
        if confirm and not messagebox.askyesno("تحلیل اولیه","از روی تشخیص‌های ذخیره‌شده، تیم‌ها را با رنگ لباس و راهنمایی‌های دستی تفکیک کنم و مالکیت/رویدادهای احتمالی را بسازم؟\n\nاین نتایج پیشنهادی‌اند و قبل از ثبت پاس در جدول اصلی باید بازبینی شوند.",parent=self):
            return
        self._auto_event_analysis_running=True
        self.auto_event_progress.configure(maximum=100,value=0)
        self.auto_event_percent_var.set("تحلیل تیم‌ها، مالکیت و رویدادها: شروع شد | ۰٪")
        self.auto_status.config(text="تحلیل مالکیت و رویدادهای احتمالی در حال انجام است…",fg=GOLD)
        threading.Thread(target=self._auto_event_analysis_worker,args=(mid,settings[0],detections),daemon=True).start()

    def _auto_event_analysis_progress(self,percent,label):
        if not hasattr(self,"auto_event_progress"):return
        pct=max(0,min(99,int(percent)))
        self.auto_event_progress.configure(value=pct)
        self.auto_event_percent_var.set(f"تحلیل تیم‌ها، مالکیت و رویدادها: {label} | {pct}٪")

    def _auto_event_analysis_worker(self,mid,settings,detections):
        """CPU-only heuristic. Team split uses person-box brightness; possession uses nearest player."""
        error=""
        try:
            import cv2
            import numpy as np
            video=settings["video_path"]
            cap=cv2.VideoCapture(video)
            if not cap.isOpened(): raise RuntimeError("ویدیو برای استخراج رنگ لباس باز نشد.")
            # Build one HSV brightness descriptor per tracked person, sampling only a few detections per track.
            samples={}
            sample_total=max(1,len(detections))
            for di,d in enumerate(detections):
                if int(d["class_id"])!=0 or int(d["track_id"] or -1)<0 or float(d["confidence"])<0.25: continue
                tid=int(d["track_id"])
                bucket=samples.setdefault(tid,[])
                if len(bucket)>=12: continue
                frame_no=int(d["frame_number"])
                cap.set(cv2.CAP_PROP_POS_FRAMES,frame_no)
                ok,frame=cap.read()
                if not ok: continue
                h,w=frame.shape[:2]
                x1=max(0,min(w-1,int(d["x1"]))); x2=max(x1+1,min(w,int(d["x2"])))
                y1=max(0,min(h-1,int(d["y1"]))); y2=max(y1+1,min(h,int(d["y2"])))
                # Upper torso, excluding most grass/background and head/legs.
                ya=y1+int((y2-y1)*0.20); yb=y1+int((y2-y1)*0.62)
                crop=frame[ya:max(ya+1,yb),x1:x2]
                if crop.size==0: continue
                hsv=cv2.cvtColor(crop,cv2.COLOR_BGR2HSV)
                # Ignore near-gray pixels when estimating hue; retain value as robust fallback.
                pix=hsv.reshape(-1,3)
                if len(pix)>500: pix=pix[::max(1,len(pix)//500)]
                bucket.append((float(np.median(pix[:,0])),float(np.median(pix[:,1])),float(np.median(pix[:,2]))))
                if di%100==0:self.after(0,lambda q=5+int(25*di/sample_total):self._auto_event_analysis_progress(q,"استخراج رنگ لباس"))
            cap.release()
            self.after(0,lambda:self._auto_event_analysis_progress(35,"تفکیک تیم‌ها"))
            track_desc={tid:np.median(np.array(vals),axis=0) for tid,vals in samples.items() if vals}
            # Manual labels are authoritative for the tracks the coach marked on multiple frames.
            manual_track_team={}
            for d in detections:
                if int(d["class_id"])==0 and "|MANUAL|" in str(d["class_name"]):
                    parts=str(d["class_name"]).split("|",4)
                    if len(parts)>=5 and int(d["track_id"] or -1)>=0 and parts[3] in ("A","B"):
                        manual_track_team[int(d["track_id"])]=parts[3]
            track_team=dict(manual_track_team)
            roster_lookup={}
            for rr in rows("SELECT r.team_key,p.id,p.name FROM auto_analysis_roster r JOIN players p ON p.id=r.player_id WHERE r.match_id=?",(mid,)):
                roster_lookup[(str(rr["team_key"]),str(rr["name"]).strip().casefold())]=int(rr["id"])
            manual_track_player={}
            for d in detections:
                if int(d["class_id"])!=0 or "|MANUAL|" not in str(d["class_name"]):continue
                parts=str(d["class_name"]).split("|",4)
                if len(parts)>=5 and int(d["track_id"] or -1)>=0:
                    pid=roster_lookup.get((parts[3],parts[4].strip().casefold()))
                    if pid is not None:manual_track_player[int(d["track_id"])]=pid
            unlabelled=[tid for tid in track_desc if tid not in track_team]
            if len(unlabelled)>=2:
                tids=unlabelled; feats=[]
                for tid in tids:
                    hue,sat,val=track_desc[tid]; feats.append([hue/180.0,sat/255.0,val/255.0])
                data=np.float32(feats)
                criteria=(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,0.01)
                _compact,labels,centers=cv2.kmeans(data,2,None,criteria,5,cv2.KMEANS_PP_CENTERS)
                centers=np.asarray(centers)
                light_a=any(x in (settings["team_a_color"] or "").lower() for x in ("روشن","سفید","زرد","light","white","yellow"))
                brighter=int(np.argmax(centers[:,2])); a_cluster=brighter if light_a else 1-brighter
                for i,tid in enumerate(tids):track_team[tid]="A" if int(labels[i][0])==a_cluster else "B"
            if not track_team:raise RuntimeError("بازیکن ردیابی‌شده کافی برای تفکیک دو تیم پیدا نشد؛ چند فریم راهنما اضافه کن یا رنگ لباس‌ها را بررسی کن.")
            # Build frame snapshots; associate ball to closest player's box/center within a conservative distance.
            by_frame={}
            for di,d in enumerate(detections):
                fr=int(d["frame_number"]); cid=int(d["class_id"]); tid=int(d["track_id"] or -1)
                if cid==0 and tid in track_team and float(d["confidence"])>=0.25:
                    x=(float(d["x1"])+float(d["x2"]))/2; y=(float(d["y1"])+float(d["y2"]))/2
                    by_frame.setdefault(fr,{"sec":float(d["video_seconds"]),"players":[],"balls":[]})["players"].append((tid,track_team[tid],x,y,float(d["x1"]),float(d["y1"]),float(d["x2"]),float(d["y2"])))
                elif cid==32 and float(d["confidence"])>=0.20:
                    x=(float(d["x1"])+float(d["x2"]))/2; y=(float(d["y1"])+float(d["y2"]))/2
                    by_frame.setdefault(fr,{"sec":float(d["video_seconds"]),"players":[],"balls":[]})["balls"].append((x,y))
                if di%200==0:self.after(0,lambda q=35+int(20*di/sample_total):self._auto_event_analysis_progress(q,"ساخت فریم‌های تحلیلی"))
            snapshots=[]
            frame_items=sorted(by_frame.items()); frame_total=max(1,len(frame_items))
            for fi,(fr,rec) in enumerate(frame_items):
                if not rec["players"] or not rec["balls"]: continue
                # Pick highest-confidence ball is not retained in DB; use first ball candidate.
                bx,by=rec["balls"][0]
                best=None; bestdist=1e18
                for pl in rec["players"]:
                    tid,team,px,py,x1,y1,x2,y2=pl
                    # Distance to player box (0 when ball center falls inside box).
                    dx=max(x1-bx,0,bx-x2); dy=max(y1-by,0,by-y2)
                    dist=(dx*dx+dy*dy)**0.5
                    if dist<bestdist: bestdist=dist; best=pl
                # Reject distant associations; normalized to frame diagonal.
                if best is not None:
                    snapshots.append((rec["sec"],best[0],best[1],bestdist))
                if fi%100==0:self.after(0,lambda q=55+int(20*fi/frame_total):self._auto_event_analysis_progress(q,"تخمین مالکیت توپ"))
            if not snapshots: raise RuntimeError("توپ به بازیکن قابل اتکایی نزدیک نشد؛ مالکیت قابل تخمین نیست.")
            self.after(0,lambda:self._auto_event_analysis_progress(78,"استخراج تغییرات مالکیت"))
            # Smooth short gaps by requiring stable ownership in adjacent sampled observations.
            stable=[]
            for i,item in enumerate(snapshots):
                sec,tid,team,dist=item
                window=snapshots[max(0,i-1):min(len(snapshots),i+2)]
                counts={}
                for q in window: counts[q[2]]=counts.get(q[2],0)+1
                stable_team=max(counts,key=counts.get)
                stable.append((sec,tid,stable_team,dist))
            # Collapse consecutive owner/team observations and estimate possession duration.
            transitions=[]
            previous=None
            for item in stable:
                sec,tid,team,dist=item
                if previous is None:
                    previous=(sec,tid,team,dist); continue
                psec,ptid,pteam,pdist=previous
                if team!=pteam or tid!=ptid:
                    gap=max(0.0,sec-psec)
                    if gap<=12:
                        if team==pteam:
                            ev="پاس احتمالی"
                        else:
                            ev="تغییر مالکیت احتمالی"
                        transitions.append((sec,ev,team,tid,manual_track_player.get(tid),manual_track_player.get(ptid),0.35 if gap>4 else 0.55,
                                            f"انتقال مالکیت تخمینی از شناسه {ptid} به {tid}؛ فاصله نمونه‌ها {gap:.1f} ثانیه"))
                    previous=(sec,tid,team,dist)
                elif sec-psec>0:
                    previous=(sec,tid,team,dist)
            # Estimate possession only across valid adjacent observations.
            # Long gaps are excluded rather than being misreported as possession time.
            poss={"A":0.0,"B":0.0}
            for i,item in enumerate(stable[:-1]):
                delta=float(stable[i+1][0])-float(item[0])
                if 0 < delta <= 12.0 and item[2] in poss:
                    poss[item[2]] += min(delta, 3.0)
            total=poss["A"]+poss["B"]
            if total > 0:
                pct_a=round(100.0*poss["A"]/total, 1)
                pct_b=round(100.0-pct_a, 1)
                possession_text=f"{settings['team_a_name']} {pct_a:.1f}% | {settings['team_b_name']} {pct_b:.1f}%"
            else:
                possession_text="درصد مالکیت قابل محاسبه نیست (نمونه معتبر کافی نیست)"
            # Track -> roster identity is deliberately not guessed; player_id stays NULL until coach maps it.
            with connect() as c:
                # Remove dependent rows from the previous auto-analysis run before replacing its events.
                c.execute("DELETE FROM passes WHERE match_id=? AND auto_event_id IN (SELECT id FROM auto_analysis_events WHERE match_id=?)",(mid,mid))
                c.execute("DELETE FROM match_events WHERE match_id=? AND auto_event_id IN (SELECT id FROM auto_analysis_events WHERE match_id=?)",(mid,mid))
                c.execute("DELETE FROM auto_analysis_events WHERE match_id=? AND event_type IN ('پاس احتمالی','تغییر مالکیت احتمالی')",(mid,))
                for sec,ev,team,tid,player_id,passer_id,conf,desc in transitions:
                    c.execute("""INSERT INTO auto_analysis_events(match_id,event_type,team_key,player_id,passer_id,video_seconds,confidence,description,review_status)
                                 VALUES(?,?,?,?,?,?,?,?,'pending')""",(mid,ev,team,player_id,passer_id,sec,conf,desc))
                c.execute("UPDATE auto_analysis_settings SET status='events_ready' WHERE match_id=?",(mid,))
            self.after(0,lambda:self._auto_event_analysis_progress(98,"آماده‌سازی گزارش"))
            summary=f"مالکیت تخمینی: {possession_text}   •   رویدادهای احتمالی: {len(transitions)}   •   بازیکنان تفکیک‌شده: {len(track_team)}"
            self.after(0,lambda:self._auto_event_analysis_finished(mid,summary,None))
        except Exception as e:
            error=str(e)
            self.after(0,lambda:self._auto_event_analysis_finished(mid,"",error))

    def _auto_event_analysis_finished(self,mid,summary,error):
        self._auto_event_analysis_running=False
        if error:
            current=int(self.auto_event_progress['value']) if hasattr(self,"auto_event_progress") else 0
            self.auto_event_percent_var.set(f"تحلیل تیم‌ها، مالکیت و رویدادها: خطا | {current}٪")
            self.auto_status.config(text=f"تحلیل اولیه انجام نشد: {error[:160]}",fg=RED)
            messagebox.showerror("تحلیل اولیه",error,parent=self)
            return
        self.auto_event_progress.configure(maximum=100, value=100)
        self.auto_event_percent_var.set("تحلیل تیم‌ها، مالکیت و رویدادها: تکمیل شد | ۱۰۰٪")
        self.auto_summary_var.set(summary+"\\nتوجه: این اعداد تخمینی‌اند؛ هنوز به جدول پاس‌های اصلی منتقل نشده‌اند.")
        self.load_auto_analysis_settings()
        self.auto_status.config(text="تحلیل اولیه تمام شد؛ رویدادها برای بازبینی ذخیره شدند.",fg=GREEN)
        messagebox.showinfo("تحلیل اولیه تمام شد",summary+"\\n\\nاین خروجی تخمینی است و پاس قطعی محسوب نمی‌شود.",parent=self)

    def add_auto_roster_player(self,team_key):
        """Add existing players assigned to the active match to the chosen auto-analysis team."""
        mid=self.active()
        active_players=self.match_players()
        team_name=self.auto_team_a.get().strip() if team_key=="A" else self.auto_team_b.get().strip()
        if not active_players:
            messagebox.showinfo(
                "فهرست بازیکنان مسابقه",
                "برای مسابقه فعال بازیکنی ثبت نشده است. ابتدا بازیکنان را از سربرگ «بازیکنان» به همین مسابقه اضافه کن.",
                parent=self
            )
            return
        existing={int(r["player_id"]) for r in rows(
            "SELECT player_id FROM auto_analysis_roster WHERE match_id=? AND team_key=?",(mid,team_key)
        )}
        available=[p for p in active_players if int(p["id"]) not in existing]
        if not available:
            messagebox.showinfo("فهرست کامل است","تمام بازیکنان فعال مسابقه از قبل در فهرست این تیم هستند.",parent=self)
            return
        win=tk.Toplevel(self)
        win.title("انتخاب از بازیکنان فعال مسابقه")
        win.configure(bg=PANEL)
        win.geometry("560x540")
        win.minsize(460,380)
        win.transient(self)
        win.grab_set()
        self.lbl(win,f"بازیکنان فعال مسابقه را برای «{team_name or 'تیم انتخاب‌شده'}» انتخاب کن",12,GOLD,True).pack(anchor="e",padx=16,pady=(14,5))
        self.lbl(win,"می‌توانی چند بازیکن را هم‌زمان انتخاب کنی؛ نام و شماره از فهرست بازیکنان برنامه خوانده می‌شود.",9,MUTED).pack(anchor="e",padx=16,pady=(0,8))
        search_var=tk.StringVar()
        search_row=tk.Frame(win,bg=PANEL); search_row.pack(fill="x",padx=14,pady=5)
        self.lbl(search_row,"جستجو",9,FG).pack(side="right",padx=6)
        search_entry=ttk.Entry(search_row,textvariable=search_var,justify="right")
        search_entry.pack(side="right",fill="x",expand=True)
        list_frame=tk.Frame(win,bg=PANEL); list_frame.pack(fill="both",expand=True,padx=14,pady=6)
        listbox=tk.Listbox(list_frame,selectmode="extended",bg="#101820",fg=FG,
                           selectbackground="#315B72",font=("Segoe UI",10),
                           justify="right",relief="flat",highlightthickness=0,
                           exportselection=False)
        sb=ttk.Scrollbar(list_frame,orient="vertical",command=listbox.yview)
        listbox.configure(yscrollcommand=sb.set)
        listbox.pack(side="right",fill="both",expand=True); sb.pack(side="left",fill="y")
        shown=[]
        def refill(*_):
            nonlocal shown
            term=search_var.get().strip().casefold()
            selected_ids={int(available[i]["id"]) for i in listbox.curselection() if i<len(available)} if shown==available else set()
            shown=[p for p in available if term in str(p["name"]).casefold() or term in str(p["number"]).casefold()]
            listbox.delete(0,"end")
            for p in shown:
                number=str(p["number"] or "بدون شماره")
                listbox.insert("end",f'{number}  |  {p["name"]}  |  {p["position"] or "تعیین نشده"}')
                if int(p["id"]) in selected_ids:listbox.selection_set("end")
        # Keep current selections stable while filtering.
        selected_ids=set()
        def update_filter(*_):
            nonlocal shown
            selected_ids.update(int(shown[i]["id"]) for i in listbox.curselection() if i<len(shown))
            term=search_var.get().strip().casefold()
            shown=[p for p in available if term in str(p["name"]).casefold() or term in str(p["number"]).casefold()]
            listbox.delete(0,"end")
            for p in shown:
                listbox.insert("end",f'{p["number"] or "—"}  |  {p["name"]}  |  {p["position"] or "تعیین نشده"}')
                if int(p["id"]) in selected_ids:listbox.selection_set("end")
        search_var.trace_add("write",update_filter)
        update_filter()
        def select_all():
            listbox.selection_set(0,"end")
        def save():
            chosen={int(shown[i]["id"]) for i in listbox.curselection() if i<len(shown)}
            if not chosen:
                messagebox.showwarning("انتخاب بازیکن","حداقل یک بازیکن را انتخاب کن.",parent=win);return
            try:
                with connect() as c:
                    for pid in chosen:
                        c.execute("INSERT OR IGNORE INTO auto_analysis_roster(match_id,team_key,player_id) VALUES(?,?,?)",(mid,team_key,pid))
                win.destroy()
                self.load_auto_analysis_settings()
                self.refresh()
            except Exception as e:
                messagebox.showerror("ثبت فهرست",str(e),parent=win)
        actions=tk.Frame(win,bg=PANEL); actions.pack(fill="x",padx=14,pady=(4,14))
        self.btn(actions,"انتخاب همه",select_all).pack(side="right",padx=4)
        self.btn(actions,"افزودن انتخاب‌شده‌ها",save,True).pack(side="right",padx=4)
        self.btn(actions,"انصراف",win.destroy).pack(side="left",padx=4)
        search_entry.focus_set()

    def remove_auto_roster_player(self):
        sel=self.auto_roster_tree.selection()
        if not sel:return
        vals=self.auto_roster_tree.item(sel[0],"values")
        if len(vals)<5:return
        try:
            with connect() as c:c.execute("DELETE FROM auto_analysis_roster WHERE match_id=? AND player_id=?",(self.active(),int(vals[4])))
            self.load_auto_analysis_settings()
        except Exception as e:messagebox.showerror("حذف بازیکن",str(e),parent=self)

    def save_auto_analysis_settings(self,quiet=False):
        mid=self.active()
        try:
            with connect() as c:
                c.execute("""INSERT INTO auto_analysis_settings(match_id,video_path,team_a_name,team_b_name,team_a_color,team_b_color,target_team,model_path,status)
                    VALUES(?,?,?,?,?,?,?,?, 'setup') ON CONFLICT(match_id) DO UPDATE SET video_path=excluded.video_path,
                    team_a_name=excluded.team_a_name,team_b_name=excluded.team_b_name,team_a_color=excluded.team_a_color,
                    team_b_color=excluded.team_b_color,target_team=excluded.target_team,model_path=excluded.model_path""",
                    (mid,self.auto_video_var.get().strip(),self.auto_team_a.get().strip() or "تیم خودی",self.auto_team_b.get().strip() or "تیم حریف",self.auto_color_a.get().strip(),self.auto_color_b.get().strip(),self.auto_target.get(),self.auto_model_var.get().strip()))
            self.auto_status.config(text="تنظیمات مسابقه ذخیره شد.",fg=GREEN)
            if not quiet: messagebox.showinfo("ذخیره تنظیمات","تنظیمات و ترکیب این مسابقه ذخیره شد.",parent=self)
        except Exception as e:messagebox.showerror("ذخیره تنظیمات",str(e),parent=self)

    def load_auto_analysis_settings(self):
        if not hasattr(self,"auto_roster_tree"):return
        mid=self.active()
        try:
            data=rows("SELECT * FROM auto_analysis_settings WHERE match_id=?",(mid,))
            if data:
                r=data[0];self.auto_video_var.set(r["video_path"] or "");self.auto_team_a.set(r["team_a_name"] or "تیم خودی");self.auto_team_b.set(r["team_b_name"] or "تیم حریف")
                self.auto_color_a.set(r["team_a_color"] or "روشن");self.auto_color_b.set(r["team_b_color"] or "تیره");self.auto_target.set(r["target_team"] or "A")
                self.auto_model_var.set(DEFAULT_MODEL_PATH if os.path.isfile(DEFAULT_MODEL_PATH) else "")
                self.manual_model_var.set(self.auto_model_var.get())
                if hasattr(self,"auto_model_info"):
                    self.auto_model_info.config(text=("مدل پیش‌فرض YOLOv8n به‌صورت خودکار بارگذاری می‌شود." if self.auto_model_var.get() else "مدل محلی هنوز انتخاب نشده است"))
                if r["video_path"] and os.path.isfile(r["video_path"]):self.update_auto_video_info(r["video_path"])
            else:
                self.auto_video_var.set("");self.auto_model_var.set(DEFAULT_MODEL_PATH if os.path.isfile(DEFAULT_MODEL_PATH) else "")
                self.manual_model_var.set(self.auto_model_var.get())
                if hasattr(self,"auto_model_info"):
                    self.auto_model_info.config(text=("مدل پیش‌فرض YOLOv8n به‌صورت خودکار بارگذاری می‌شود." if self.auto_model_var.get() else "مدل محلی هنوز انتخاب نشده است"))
            for tree in (self.auto_roster_tree,self.auto_event_tree):
                for item in tree.get_children():tree.delete(item)
            roster=rows("""SELECT r.team_key,p.number,p.name,p.position,p.id FROM auto_analysis_roster r JOIN players p ON p.id=r.player_id
                         WHERE r.match_id=? ORDER BY r.team_key,CAST(p.number AS INTEGER),p.name""",(mid,))
            for r in roster:
                team=self.auto_team_a.get() if r["team_key"]=="A" else self.auto_team_b.get()
                self.auto_roster_tree.insert("","end",values=(team,r["number"],r["name"],r["position"],r["id"]))
            events=rows("SELECT e.*,p.name,pp.name AS passer_name FROM auto_analysis_events e LEFT JOIN players p ON p.id=e.player_id LEFT JOIN players pp ON pp.id=e.passer_id WHERE e.match_id=? ORDER BY e.video_seconds",(mid,))
            for e in events:
                sec=float(e["video_seconds"] or 0);stamp=f"{int(sec//60):02d}:{sec%60:04.1f}"
                display_player=(f"{e['passer_name']} → {e['name']}" if e["passer_name"] and e["name"] else (e["name"] or "نامشخص"))
                self.auto_event_tree.insert("","end",iid=str(e["id"]),values=(stamp,e["event_type"],display_player, "تأییدشده" if e["review_status"]=="confirmed" else "نیازمند بررسی"))
        except Exception as e:
            self.auto_status.config(text=f"خطا در بارگذاری تنظیمات: {e}",fg=RED)

    def review_auto_event(self,event=None):
        selection=self.auto_event_tree.selection()
        if not selection:return
        try:
            event_id=int(selection[0]); mid=self.active()
            rec=rows("SELECT * FROM auto_analysis_events WHERE id=? AND match_id=?",(event_id,mid))
            if not rec:return
            ev=rec[0]; new_status="pending" if ev["review_status"]=="confirmed" else "confirmed"
            settings=rows("SELECT video_path FROM auto_analysis_settings WHERE match_id=?",(mid,))
            video_path=settings[0]["video_path"] if settings else ""
            sec=float(ev["video_seconds"] or 0); stamp=f"{int(sec//60):02d}:{sec%60:05.2f}"
            with connect() as c:
                c.execute("UPDATE auto_analysis_events SET review_status=? WHERE id=? AND match_id=?",(new_status,event_id,mid))
                if new_status=="confirmed":
                    c.execute("INSERT OR IGNORE INTO match_events(match_id,minute,title,description,video_time,video_path,created_at,auto_event_id) VALUES(?,?,?,?,?,?,?,?)",
                              (mid,int(sec//60),ev["event_type"],f"تأییدشده توسط مربی | {ev['description'] or ''}",stamp,video_path,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),event_id))
                    # A probable pass enters the regular pass statistics only if both players were explicitly identified.
                    if ev["event_type"]=="پاس احتمالی" and ev["passer_id"] and ev["player_id"] and int(ev["passer_id"])!=int(ev["player_id"]):
                        c.execute("INSERT OR IGNORE INTO passes(match_id,passer_id,receiver_id,outcome,length,created_at,pass_type,minute,video_time,video_path,quantity,auto_event_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                                  (mid,int(ev["passer_id"]),int(ev["player_id"]),"صحیح","نامشخص",datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"تشخیص خودکار - تأیید مربی",int(sec//60),stamp,video_path,1,event_id))
                else:
                    c.execute("DELETE FROM match_events WHERE match_id=? AND auto_event_id=?",(mid,event_id))
                    c.execute("DELETE FROM passes WHERE match_id=? AND auto_event_id=?",(mid,event_id))
            self.load_auto_analysis_settings(); self.refresh()
            if new_status=="confirmed":
                self.auto_status.config(text="رویداد تأیید شد و به خط زمانی مسابقه منتقل شد؛ اگر دو بازیکن مشخص باشند، پاس نیز وارد آمار، ماتریس و شبکه می‌شود.",fg=GREEN)
            else:self.auto_status.config(text="تأیید رویداد لغو شد و ورودی‌های متصل آن از خط زمانی و آمار پاس حذف شدند.",fg=GOLD)
        except Exception as e:
            messagebox.showerror("بازبینی رویداد",str(e),parent=self)

    def draw_pitch(self,canvas,w,h):
        canvas.delete("all"); m=18; canvas.create_rectangle(m,m,w-m,h-m,fill="#246447",outline="white",width=2)
        canvas.create_line(w/2,m,w/2,h-m,fill="white",width=2)
        canvas.create_oval(w/2-(h*.13),h/2-(h*.13),w/2+(h*.13),h/2+(h*.13),outline="white",width=2)
        for side in (0,1):
            x1=m if side==0 else w-m- w*.16; x2=m+w*.16 if side==0 else w-m
            canvas.create_rectangle(x1,h*.25,x2,h*.75,outline="white",width=2)
            sx=m if side==0 else w-m- w*.055; ex=m+w*.055 if side==0 else w-m
            canvas.create_rectangle(sx,h*.39,ex,h*.61,outline="white",width=2)

    def pick_pass_coordinates(self):
        win=tk.Toplevel(self); win.title("انتخاب موقعیت پاس روی زمین"); win.configure(bg=PANEL); win.geometry("820x500"); win.grab_set()
        self.lbl(win,"ابتدا نقطه شروع و سپس نقطه پایان پاس را انتخاب کن",12,GOLD,True).pack(pady=8)
        cv=tk.Canvas(win,bg="#246447",height=400,highlightthickness=0); cv.pack(fill="both",expand=True,padx=10,pady=8)
        state={"points":[]}
        def redraw():
            w=max(cv.winfo_width(),760); h=max(cv.winfo_height(),380); self.draw_pitch(cv,w,h)
            for i,(x,y) in enumerate(state["points"]):
                cv.create_oval(x-7,y-7,x+7,y+7,fill="#FFD166",outline="white",width=2)
                cv.create_text(x,y-17,text="شروع" if i==0 else "پایان",fill="white",font=(USER_FONT,10,"bold"))
            if len(state["points"])==2:
                (x1,y1),(x2,y2)=state["points"];cv.create_line(x1,y1,x2,y2,fill="#FFD166",width=3,arrow="last")
        def click(e):
            if len(state["points"])>=2: state["points"].clear()
            state["points"].append((e.x,e.y));redraw()
        cv.bind("<Button-1>",click);cv.bind("<Configure>",lambda e:redraw())
        def save():
            if len(state["points"])!=2: messagebox.showwarning("مختصات","هر دو نقطه شروع و پایان را انتخاب کن.",parent=win);return
            (x1,y1),(x2,y2)=state["points"];w=max(cv.winfo_width(),760);h=max(cv.winfo_height(),380);m=18
            self.pass_coords=((x1-m)/(w-2*m),(y1-m)/(h-2*m),(x2-m)/(w-2*m),(y2-m)/(h-2*m))
            self.pass_coords=tuple(max(0,min(1,v)) for v in self.pass_coords)
            self.coord_label.set("موقعیت پاس: مختصات شروع و پایان ثبت شد")
            win.destroy()
        self.btn(win,"تأیید موقعیت‌ها",save,True).pack(pady=8)

    def build_v3_pitch_tab(self):
        top=tk.Frame(self.v3_pitch_tab,bg=BG);top.pack(fill="x",pady=8)
        self.lbl(top,"نقشه حرارتی مناطق شروع و پایان پاس‌ها",13,GOLD,True).pack(side="right",padx=10)
        self.btn(top,"به‌روزرسانی تحلیل",self.refresh_pitch_analysis,True).pack(side="left",padx=8)
        body=tk.Frame(self.v3_pitch_tab,bg=BG);body.pack(fill="both",expand=True,padx=10,pady=8)
        self.pitch_heat=tk.Canvas(body,bg="#246447",height=480,highlightthickness=0);self.pitch_heat.pack(side="left",fill="both",expand=True)
        self.zone_text=tk.Text(body,width=30,bg=PANEL,fg=FG,relief="flat",font=(USER_FONT,10),wrap="word");self.pack_scrollable(body,self.zone_text,side="right",fill="y",padx=(8,0))
        self.pitch_heat.bind("<Configure>",lambda e:self.refresh_pitch_analysis())

    def refresh_pitch_analysis(self):
        if not hasattr(self,"pitch_heat"):return
        cv=self.pitch_heat;w=max(cv.winfo_width(),650);h=max(cv.winfo_height(),420);self.draw_pitch(cv,w,h)
        passes=rows("SELECT start_x,start_y,end_x,end_y,COALESCE(quantity,1) quantity FROM passes WHERE match_id=? AND start_x IS NOT NULL AND end_x IS NOT NULL",(self.active(),))
        # 3x3 pitch zones; points are normalized from the pitch drawing.
        grid=[[0]*3 for _ in range(3)]; endpoints=[]
        for r in passes:
            for x,y in ((r["start_x"],r["start_y"]),(r["end_x"],r["end_y"])):
                col=min(2,max(0,int(x*3)));row=min(2,max(0,int(y*3)));grid[row][col]+=r["quantity"];endpoints.append((x,y))
        maximum=max([v for line in grid for v in line]+[1]);m=18;pw=w-2*m;ph=h-2*m
        for ry in range(3):
            for cx in range(3):
                val=grid[ry][cx]
                if val:
                    x1=m+cx*pw/3;y1=m+ry*ph/3;x2=x1+pw/3;y2=y1+ph/3
                    color=self.heat_color(val,maximum)
                    cv.create_rectangle(x1,y1,x2,y2,fill=color,outline="",stipple="gray50")
                    cv.create_text((x1+x2)/2,(y1+y2)/2,text=str(val),fill="white",font=(USER_FONT,14,"bold"))
        self.zone_text.delete("1.0","end")
        self.zone_text.insert("end",f"تعداد پاس‌های دارای مختصات: {len(passes)}\n\n")
        for ry,line in enumerate(grid):
            for cx,val in enumerate(line):
                zone=["چپ","مرکز","راست"][cx]+" - "+["دفاعی","میانی","هجومی"][ry]
                self.zone_text.insert("end",f"{zone}: {val} واحد پاس (با احتساب تعداد)\n")
        if not passes:self.zone_text.insert("end","\nبرای نمایش نقشه، هنگام ثبت پاس مختصات شروع و پایان را انتخاب کن.")

    def build_v3_compare_tab(self):
        bar=tk.Frame(self.v3_compare_tab,bg=BG);bar.pack(fill="x",pady=12)
        self.lbl(bar,"برای مقایسه، چند بازیکن را با Ctrl یا Shift انتخاب کن",10,MUTED).pack(side="right",padx=8)
        self.compare_list=tk.Listbox(bar,selectmode="extended",height=5,width=45,bg=PANEL2,fg=FG,selectbackground="#3B596C",font=(USER_FONT,10),exportselection=False)
        self.compare_list.pack(side="right",padx=8)
        self.compare_list_ids=[]
        self.btn(bar,"مقایسه انتخاب‌شده‌ها",self.compare_players,True).pack(side="right",padx=10)
        self.compare_result=tk.Frame(self.v3_compare_tab,bg=BG)
        self.compare_result.pack(fill="both",expand=True,padx=14,pady=8)
        self.refresh_compare_players()

    def refresh_compare_players(self):
        if not hasattr(self,"compare_list"):return
        self.compare_list.delete(0,"end"); self.compare_list_ids=[]
        for p in self.match_players():
            self.compare_list.insert("end",f'{p["name"]}  #{p["number"] or "—"}')
            self.compare_list_ids.append(p["id"])

    def compare_players(self):
        ids=[self.compare_list_ids[i] for i in self.compare_list.curselection()]
        if len(ids)<2:
            messagebox.showwarning("مقایسه","حداقل دو بازیکن را انتخاب کن.");return
        placeholders=",".join("?" for _ in ids)
        data=rows(f"""SELECT p.id,p.name,p.number,COALESCE(SUM(COALESCE(x.quantity,1)),0) total,
            SUM(COALESCE(x.quantity,1)*(x.outcome='صحیح')) ok,SUM(COALESCE(x.quantity,1)*(x.outcome='غلط')) bad,
            SUM(COALESCE(x.quantity,1)*(x.pass_type='عمقی')) through_n,SUM(COALESCE(x.quantity,1)*(x.pass_type='عرضی')) lateral_n,
            SUM(COALESCE(x.quantity,1)*(x.pass_type='رو به جلو')) forward_n,SUM(COALESCE(x.quantity,1)*(x.pass_type='رو به عقب')) backward_n
            FROM players p LEFT JOIN passes x ON x.passer_id=p.id AND x.match_id=? WHERE p.id IN ({placeholders}) GROUP BY p.id""",(self.active(),*ids))
        byid={r["id"]:r for r in data}
        for child in self.compare_result.winfo_children(): child.destroy()
        palette=["#2E6F95","#397A5B","#8A5B9E","#B16A37","#3C7F85","#9B4E58","#657B3E","#6C6B9A","#C05B8E","#7B6D3E","#4B8E9D","#A34D2F","#5A8F42","#7652B8","#B07B28","#347C6C","#A34B69","#4866A8","#8C714F","#607D8B","#9A5DAD","#6B8E23"]
        metrics=[("total","کل پاس‌ها"),("ok","پاس صحیح"),("bad","پاس غلط"),("through_n","پاس عمقی"),("lateral_n","پاس عرضی"),("forward_n","رو به جلو"),("backward_n","رو به عقب"),("rate","درصد موفقیت")]
        for col,pid in enumerate(ids):
            if pid not in byid: continue
            r=byid[pid]; color=palette[col%len(palette)]
            card=tk.Frame(self.compare_result,bg=PANEL,highlightbackground=color,highlightthickness=2)
            card.grid(row=0,column=col,padx=7,pady=8,sticky="nsew")
            self.compare_result.grid_columnconfigure(col,weight=1,uniform="playercards")
            tk.Label(card,text=r["name"],bg=color,fg="white",font=(USER_FONT,12,"bold"),anchor="center",padx=10,pady=12,wraplength=170).pack(fill="x")
            tk.Label(card,text=f'شماره {r["number"] or "—"}',bg=PANEL,fg=MUTED,font=(USER_FONT,9)).pack(pady=(5,8))
            total=r["total"] or 0; ok=r["ok"] or 0
            for key,label in metrics:
                val=(f"{ok/total*100:.1f}%" if total else "—") if key=="rate" else (r[key] or 0)
                line=tk.Frame(card,bg=PANEL);line.pack(fill="x",padx=10,pady=5)
                tk.Label(line,text=label,bg=PANEL,fg=MUTED,font=(USER_FONT,9),anchor="e").pack(fill="x")
                tk.Label(line,text=str(val),bg=PANEL,fg=FG,font=(USER_FONT,13,"bold"),anchor="e").pack(fill="x")
                ttk.Separator(card,orient="horizontal").pack(fill="x",padx=10,pady=1)

    def build_v3_timeline_tab(self):
        panel=tk.Frame(self.v3_timeline_tab,bg=PANEL);panel.pack(fill="x",padx=10,pady=10)
        self.lbl(panel,"ثبت رویداد مسابقه و اتصال به ویدیو",13,GOLD,True).pack(anchor="e",padx=12,pady=8)
        row=tk.Frame(panel,bg=PANEL);row.pack(fill="x",padx=10,pady=6)
        self.event_minute=tk.StringVar(value="0");self.event_title=tk.StringVar();self.event_desc=tk.StringVar();self.event_vtime=tk.StringVar(value="00:00")
        for title,var,width in [("دقیقه",self.event_minute,7),("عنوان رویداد",self.event_title,22),("زمان ویدیو",self.event_vtime,10),("توضیح",self.event_desc,28)]:
            self.lbl(row,title,9,MUTED).pack(side="right",padx=3);tk.Entry(row,textvariable=var,width=width,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat").pack(side="right",padx=3,ipady=5)
        self.event_video_path=tk.StringVar(value="")
        self.btn(row,"انتخاب ویدیو",self.choose_event_video).pack(side="right",padx=4)
        self.btn(row,"ثبت رویداد",self.add_match_event,True).pack(side="right",padx=4)
        self.btn(row,"چسباندن رویدادها",self.import_events_from_excel).pack(side="right",padx=4)
        self.btn(row,"ورود فایل",lambda:self.import_excel_file("events")).pack(side="right",padx=4)
        self.event_tree=ttk.Treeview(self.v3_timeline_tab,columns=("minute","title","description","vtime","video"),show="headings")
        for col,title,width in [("minute","دقیقه",70),("title","رویداد",180),("description","توضیحات",300),("vtime","زمان ویدیو",100),("video","ویدیو متصل",220)]:
            self.event_tree.heading(col,text=title);self.event_tree.column(col,width=width,anchor="center")
        self.pack_scrollable(self.v3_timeline_tab,self.event_tree,fill="both",expand=True,padx=10,pady=8)
        actions=tk.Frame(self.v3_timeline_tab,bg=BG);actions.pack(fill="x",padx=10,pady=6)
        self.btn(actions,"ویرایش رویداد",self.edit_match_event,True).pack(side="right",padx=5)
        self.btn(actions,"بازکردن ویدیوی رویداد انتخاب‌شده",self.open_event_video).pack(side="right",padx=5)
        self.btn(actions,"حذف رویداد انتخاب‌شده",self.delete_match_event).pack(side="right",padx=5)
        self.refresh_timeline()

    def choose_event_video(self):
        path=filedialog.askopenfilename(filetypes=[("Video files","*.mp4 *.mkv *.avi *.mov"),("All files","*.*")])
        if path:self.event_video_path.set(path)

    def add_match_event(self):
        try:minute=int(self.event_minute.get())
        except:messagebox.showwarning("دقیقه","دقیقه باید عدد صحیح باشد.");return
        if minute<0 or minute>150 or not self.event_title.get().strip():messagebox.showwarning("رویداد","عنوان رویداد و دقیقه معتبر وارد کن.");return
        with connect() as c:c.execute("INSERT INTO match_events(match_id,minute,title,description,video_time,video_path,created_at) VALUES(?,?,?,?,?,?,?)",(self.active(),minute,self.event_title.get().strip(),self.event_desc.get().strip(),self.event_vtime.get().strip(),self.event_video_path.get(),datetime.now().isoformat(timespec="seconds")))
        self.event_title.set("");self.event_desc.set("");self.refresh_timeline()

    def refresh_timeline(self):
        if not hasattr(self,"event_tree"):return
        for i in self.event_tree.get_children():self.event_tree.delete(i)
        for r in rows("SELECT * FROM match_events WHERE match_id=? ORDER BY minute,id",(self.active(),)):
            self.event_tree.insert("","end",iid=str(r["id"]),values=(r["minute"],r["title"],r["description"],r["video_time"],os.path.basename(r["video_path"] or "")))

    def open_event_video(self):
        sel=self.event_tree.selection()
        if not sel:return
        r=rows("SELECT video_path,video_time FROM match_events WHERE id=?",(int(sel[0]),))
        if not r or not r[0]["video_path"] or not os.path.exists(r[0]["video_path"]):messagebox.showwarning("ویدیو","فایل ویدیوی متصل پیدا نشد.");return
        try:os.startfile(r[0]["video_path"])
        except Exception as e:messagebox.showerror("خطا",str(e));return
        messagebox.showinfo("زمان رویداد",f"ویدیو باز شد. زمان ثبت‌شده رویداد: {r[0]['video_time'] or 'ثبت نشده'}\nبرای رفتن به زمان دقیق، از کنترل پخش‌کننده استفاده کن.")

    def edit_match_event(self):
        sel=self.event_tree.selection()
        if not sel:
            messagebox.showinfo("ویرایش رویداد","ابتدا یک رویداد را انتخاب کن."); return
        rec=rows("SELECT * FROM match_events WHERE id=?",(int(sel[0]),))
        if not rec:return
        r=rec[0]; win=tk.Toplevel(self); win.title("ویرایش رویداد مسابقه"); win.configure(bg=PANEL); win.transient(self); win.grab_set()
        vars={}
        for key,label,width in [("minute","دقیقه",10),("title","عنوان رویداد",36),("video_time","زمان ویدیو",20),("description","توضیحات",48)]:
            self.lbl(win,label).pack(anchor="e",padx=12,pady=(8,2))
            v=tk.StringVar(value=str(r[key] or "")); vars[key]=v
            tk.Entry(win,textvariable=v,width=width,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat").pack(padx=12,ipady=5)
        pathvar=tk.StringVar(value=r["video_path"] or "")
        def choose():
            path=filedialog.askopenfilename(filetypes=[("Video files","*.mp4 *.mkv *.avi *.mov"),("All files","*.*")])
            if path:pathvar.set(path)
        self.btn(win,"تغییر فایل ویدیو",choose).pack(pady=6)
        self.lbl(win,"فایل فعلی: "+os.path.basename(pathvar.get()),9,MUTED).pack()
        def save():
            try: minute=int(vars["minute"].get())
            except: messagebox.showwarning("دقیقه","دقیقه باید عدد صحیح باشد.",parent=win);return
            if not 0<=minute<=150 or not vars["title"].get().strip():
                messagebox.showwarning("اطلاعات","عنوان و دقیقه معتبر وارد کن.",parent=win);return
            with connect() as c:c.execute("UPDATE match_events SET minute=?,title=?,description=?,video_time=?,video_path=? WHERE id=?",
                (minute,vars["title"].get().strip(),vars["description"].get().strip(),vars["video_time"].get().strip(),pathvar.get(),int(sel[0])))
            win.destroy();self.refresh_timeline()
        self.btn(win,"ذخیره تغییرات",save,True).pack(pady=12)

    def delete_match_event(self):
        sel=self.event_tree.selection()
        if not sel:return
        if messagebox.askyesno("حذف رویداد","رویداد انتخاب‌شده حذف شود؟"):
            with connect() as c:c.execute("DELETE FROM match_events WHERE id=?",(int(sel[0]),))
            self.refresh_timeline()

    def edit_match(self):
        sel=self.match_tree.selection()
        if not sel:
            messagebox.showinfo("ویرایش مسابقه","ابتدا مسابقه‌ای را از فهرست انتخاب کن.");return
        mid=int(sel[0]); rec=rows("SELECT * FROM matches WHERE id=?",(mid,))
        if not rec:return
        m=rec[0]; win=tk.Toplevel(self);win.title("ویرایش مسابقه");win.configure(bg=PANEL);win.transient(self);win.grab_set()
        vars={}
        for key,label,width,value in [("title","عنوان مسابقه",34,m["title"]),("opponent","حریف",30,m["opponent"]),("match_date","تاریخ شمسی یا میلادی",24,m["match_date"]),("notes","یادداشت",42,m["notes"])]:
            self.lbl(win,label).pack(anchor="e",padx=12,pady=(8,2));v=tk.StringVar(value=value or "");vars[key]=v
            tk.Entry(win,textvariable=v,width=width,justify="right",bg=PANEL2,fg=FG,insertbackground=FG,relief="flat").pack(padx=12,ipady=5)
        def save():
            if not vars["title"].get().strip():messagebox.showwarning("عنوان","عنوان مسابقه خالی نباشد.",parent=win);return
            try:dt=parse_match_date(vars["match_date"].get())
            except Exception:messagebox.showwarning("تاریخ","تاریخ شمسی یا میلادی معتبر وارد کن.",parent=win);return
            with connect() as c:c.execute("UPDATE matches SET title=?,opponent=?,match_date=?,notes=? WHERE id=?",
                (vars["title"].get().strip(),vars["opponent"].get().strip(),dt,vars["notes"].get().strip(),mid))
            win.destroy();self.load_matches()
        self.btn(win,"ذخیره تغییرات",save,True).pack(pady=12)

    def delete_match(self):
        mid=self.active()
        if not mid:
            messagebox.showinfo("حذف مسابقه","مسابقه‌ای برای حذف وجود ندارد.")
            return
        match=rows("SELECT title,match_date,opponent FROM matches WHERE id=?",(mid,))
        if not match:
            messagebox.showwarning("حذف مسابقه","مسابقه انتخاب‌شده پیدا نشد.")
            return
        m=match[0]
        label=f'{m["title"]} | {format_dual_date(m["match_date"])}' + (f' - {m["opponent"]}' if m["opponent"] else "")
        if not messagebox.askyesno(
            "تأیید حذف مسابقه",
            f'مسابقه «{label}» حذف شود؟\n\n'
            "تمام پاس‌ها و اطلاعات اتصال بازیکنان به این مسابقه نیز حذف خواهند شد.\n"
            "در صورت فعال‌بودن تاریخچه، می‌توانی بلافاصله با Ctrl+Z آن را برگردانی."
        ):
            return
        # Explicit cleanup also works with SQLite connections that have not enabled FK pragmas.
        with connect() as c:
            c.execute("DELETE FROM passes WHERE match_id=?",(mid,))
            c.execute("DELETE FROM match_events WHERE match_id=?",(mid,))
            c.execute("DELETE FROM player_positions WHERE match_id=?",(mid,))
            c.execute("DELETE FROM match_players WHERE match_id=?",(mid,))
            c.execute("DELETE FROM matches WHERE id=?",(mid,))
            remaining=c.execute("SELECT id FROM matches ORDER BY match_date DESC,id DESC").fetchall()
        self.active_match=remaining[0]["id"] if remaining else None
        # Keep the app usable if the last remaining match was deleted.
        if not remaining:
            with connect() as c:
                cur=c.execute(
                    "INSERT INTO matches(title,match_date,opponent,notes) VALUES(?,?,?,?)",
                    ("مسابقه اول",date.today().isoformat(),"","مسابقه پیش‌فرض")
                )
                self.active_match=cur.lastrowid
        self.load_matches()
        messagebox.showinfo("حذف مسابقه","مسابقه با موفقیت حذف شد.")

    def create_match(self):
        title=self.mtitle.get().strip();opp=self.mopp.get().strip();dt=self.mdate.get().strip()
        if not title:messagebox.showwarning("عنوان","عنوان مسابقه را وارد کن.");return
        try:
            dt = parse_match_date(dt)
        except (ValueError, OverflowError):
            messagebox.showwarning("تاریخ", "تاریخ را به‌صورت شمسی یا میلادی وارد کن؛ نمونه: 1405/08/30 یا 2026-11-21.")
            return
        with connect() as c:c.execute("INSERT INTO matches(title,match_date,opponent) VALUES(?,?,?)",(title,dt,opp))
        self.mtitle.delete(0,"end");self.mopp.delete(0,"end");self.load_matches()
    def export_excel(self):
        try:from openpyxl import Workbook
        except:messagebox.showerror("نیازمندی","برای خروجی Excel دستور زیر را اجرا کن:\npython -m pip install openpyxl");return
        path=filedialog.asksaveasfilename(defaultextension=".xlsx",filetypes=[("Excel","*.xlsx")],initialfile="football_pass_report.xlsx")
        if not path:return
        ps=self.match_players();d={(r["passer_id"],r["receiver_id"]):(r["ok"],r["bad"]) for r in self.matrix_values()}
        wb=Workbook();ws=wb.active;ws.title="ماتریس پاس";ws.append(["پاس‌دهنده / گیرنده"]+[p["name"] for p in ps])
        for a in ps:ws.append([a["name"]]+[f'{d.get((a["id"],b["id"]),(0,0))[0]} صحیح / {d.get((a["id"],b["id"]),(0,0))[1]} غلط' for b in ps])
        st=wb.create_sheet("آمار بازیکنان");st.append(["بازیکن","شماره","کل","صحیح","غلط","کوتاه","بلند","درصد موفقیت"])
        for r in self.stats_data():
            o=r["ok"] or 0;e=r["bad"] or 0;t=o+e;st.append([r["name"],r["number"],t,o,e,r["sh"] or 0,r["lo"] or 0,o/t if t else 0])
        for sh in wb:
            sh.freeze_panes="B2"
            for cell in sh[1]:cell.font=__import__("openpyxl").styles.Font(bold=True,color="FFFFFF");cell.fill=__import__("openpyxl").styles.PatternFill("solid",fgColor="203744")
            for col in sh.columns:
                sh.column_dimensions[col[0].column_letter].width=min(28,max(14,max(len(str(x.value or "")) for x in col)+2))
        for row in st.iter_rows(min_row=2,min_col=8,max_col=8):row[0].number_format="0.0%"
        try:
            wb.save(path)
            # Re-open the file to catch incomplete/corrupt exports before reporting success.
            from openpyxl import load_workbook
            check=load_workbook(path,read_only=True,data_only=True)
            if "ماتریس پاس" not in check.sheetnames or "آمار بازیکنان" not in check.sheetnames:
                raise ValueError("ساختار فایل خروجی کامل نیست.")
            if check["ماتریس پاس"].max_row != len(ps)+1:
                raise ValueError("تعداد سطرهای ماتریس با داده‌های مسابقه مطابقت ندارد.")
            check.close()
        except Exception as e:
            messagebox.showerror("خطا در خروجی Excel",f"فایل به‌درستی ذخیره یا بررسی نشد:\n{e}");return
        messagebox.showinfo("خروجی آماده شد",f"فایل Excel ذخیره و بررسی شد:\n{path}")
    def export_csv(self):
        """Export current match player statistics as UTF-8-with-BOM CSV for Excel."""
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="football_pass_stats.csv",parent=self)
        if not path:return "break"
        try:
            with open(path,"w",encoding="utf-8-sig",newline="") as f:
                writer=csv.writer(f)
                writer.writerow(["بازیکن","شماره","کل پاس","صحیح","ناموفق","کوتاه","بلند","درصد موفقیت"])
                for r in self.stats_data():
                    ok=r["ok"] or 0; bad=r["bad"] or 0; total=ok+bad
                    writer.writerow([r["name"],r["number"],total,ok,bad,r["sh"] or 0,r["lo"] or 0,(ok/total if total else 0)])
            messagebox.showinfo("خروجی CSV",f"فایل CSV ذخیره شد:\n{path}",parent=self)
        except Exception as e:messagebox.showerror("خروجی CSV",f"ذخیرهٔ CSV ناموفق بود:\n{e}",parent=self)
        return "break"

    def export_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4,landscape
            from reportlab.pdfgen import canvas
            from reportlab.lib import colors
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except Exception:
            messagebox.showerror("نیازمندی PDF","برای خروجی PDF دستور زیر را اجرا کن:\npython -m pip install reportlab");return
        path=filedialog.asksaveasfilename(defaultextension=".pdf",filetypes=[("PDF","*.pdf")],initialfile="football_pass_report_v3.pdf")
        if not path:return
        font_path=None
        candidates=[]
        if os.name=="nt":
            candidates += [os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts","tahoma.ttf"),os.path.join(os.environ.get("WINDIR",r"C:\Windows"),"Fonts","arial.ttf")]
        candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"]
        for f in candidates:
            if os.path.exists(f):font_path=f;break
        font_name="Helvetica"
        if font_path:
            try:pdfmetrics.registerFont(TTFont("PersianFont",font_path));font_name="PersianFont"
            except:pass
        shaping_available=True
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            shape=lambda x:get_display(arabic_reshaper.reshape(str(x)))
        except Exception:
            shaping_available=False
            shape=lambda x:str(x)
        W,H=landscape(A4);c=canvas.Canvas(path,pagesize=(W,H))
        c.setFillColor(colors.HexColor("#14232D"));c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(colors.HexColor("#E5B84B"));c.setFont("Helvetica-Bold",19);c.drawRightString(W-38,H-42,"FOOTBALL PASS ANALYZER PRO | V3")
        c.setFillColor(colors.white);c.setFont(font_name,11)
        match=rows("SELECT title,match_date,opponent FROM matches WHERE id=?",(self.active(),))
        if match:
            m=match[0];c.drawRightString(W-40,H-68,shape(f"مسابقه: {m['title']} | تاریخ میلادی و شمسی: {format_dual_date(m['match_date'])} | حریف: {m['opponent']}"))
        stats=self.stats_data();total=sum((r["ok"] or 0)+(r["bad"] or 0) for r in stats);ok=sum(r["ok"] or 0 for r in stats);bad=total-ok
        c.drawRightString(W-40,H-92,shape(f"کل پاس‌ها: {total} | صحیح: {ok} | ناموفق: {bad} | موفقیت: {ok/total*100:.1f}%" if total else "هنوز پاسی ثبت نشده است"))
        # Player table
        y=H-128;c.setFillColor(colors.HexColor("#E5B84B"));c.setFont(font_name,10)
        headers=[("بازیکن",W-45),("کل",W-260),("صحیح",W-320),("غلط",W-380),("کوتاه",W-440),("بلند",W-500),("موفقیت",W-570)]
        for label,x in headers:c.drawRightString(x,y,shape(label))
        y-=22;c.setFillColor(colors.white);c.setFont(font_name,9)
        for r in stats:
            o=r["ok"] or 0;e=r["bad"] or 0;t=o+e
            vals=[(r["name"],W-45),(t,W-260),(o,W-320),(e,W-380),(r["sh"] or 0,W-440),(r["lo"] or 0,W-500),(f"{o/t*100:.1f}%" if t else "—",W-570)]
            for val,x in vals:c.drawRightString(x,y,shape(val))
            y-=17
            if y<90:c.showPage();y=H-55;c.setFillColor(colors.white);c.setFont(font_name,9)
        # Simple bar chart for pass success by player
        chart_y=max(25,y-130);chart_x=65;chart_w=W-130;bar_h=10
        c.setFillColor(colors.HexColor("#E5B84B"));c.setFont(font_name,10);c.drawRightString(W-45,chart_y+65,shape("نمودار درصد موفقیت بازیکنان"))
        for i,r in enumerate(stats[:10]):
            yy=chart_y+45-i*14
            if yy<18:break
            o=r["ok"] or 0;e=r["bad"] or 0;t=o+e;pct=o/t if t else 0
            c.setFillColor(colors.HexColor("#2C4655"));c.rect(chart_x,yy,chart_w*.65,bar_h,fill=1,stroke=0)
            c.setFillColor(colors.HexColor("#35B47A"));c.rect(chart_x,yy,chart_w*.65*pct,bar_h,fill=1,stroke=0)
            c.setFillColor(colors.white);c.setFont(font_name,7);c.drawRightString(W-45,yy+1,shape(f"{r['name']}  {pct*100:.0f}%"))
        c.save()
        notices=[]
        if font_name=="Helvetica": notices.append("فونت فارسی مناسب پیدا نشد؛ ممکن است حروف فارسی درست نمایش داده نشوند.")
        if not shaping_available: notices.append("برای اتصال و راست‌چین‌شدن حروف فارسی، بسته‌های arabic-reshaper و python-bidi را نصب کن.")
        messagebox.showinfo("PDF آماده شد",f"گزارش PDF ذخیره شد:\n{path}"+("\n\n"+"\n".join(notices) if notices else ""),parent=self)

    def _sqlite_backup_to(self, path):
        src=sqlite3.connect(DB); dst=sqlite3.connect(path)
        try: src.backup(dst)
        finally: dst.close(); src.close()

    def backup(self):
        p=filedialog.asksaveasfilename(defaultextension=".db",filetypes=[("Database","*.db")],initialfile="football_pass_backup.db",parent=self)
        if not p:return
        try:
            self._sqlite_backup_to(p)
            messagebox.showinfo("پشتیبان",f"نسخهٔ پشتیبان ذخیره شد:\n{p}",parent=self)
        except Exception as e: messagebox.showerror("پشتیبان",f"ساخت پشتیبان ناموفق بود:\n{e}",parent=self)

    def restore_backup(self):
        p=filedialog.askopenfilename(title="انتخاب فایل پشتیبان",filetypes=[("SQLite database","*.db *.sqlite"),("All files","*.*")],parent=self)
        if not p:return
        if os.path.abspath(p)==os.path.abspath(DB):
            messagebox.showwarning("بازیابی", "فایل انتخاب‌شده همان دیتابیس فعال است.",parent=self);return
        try:
            test=sqlite3.connect(p)
            integrity=test.execute("PRAGMA integrity_check").fetchone()[0]
            tables={r[0] for r in test.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            required={"matches","players","match_players","passes"}
            missing=required-tables
            if integrity!="ok": raise ValueError("آزمون سلامت SQLite ناموفق بود.")
            if missing: raise ValueError("جدول‌های ضروری وجود ندارند: "+", ".join(sorted(missing)))
            # Confirm expected columns before touching the live database.
            expected={"matches":{"id","title","match_date"},"players":{"id","name"},"passes":{"id","match_id","passer_id","receiver_id"}}
            for table, columns in expected.items():
                actual={r[1] for r in test.execute(f"PRAGMA table_info({table})")}
                if not columns <= actual:
                    raise ValueError(f"ساختار جدول {table} با برنامه سازگار نیست.")
            test.close()
        except Exception as e:
            try: test.close()
            except Exception: pass
            messagebox.showerror("بازیابی",f"فایل پشتیبان معتبر نیست:\n{e}",parent=self);return
        if not messagebox.askyesno("تأیید بازیابی", "اطلاعات فعلی با این پشتیبان جایگزین می‌شود. پیش از بازیابی یک نسخهٔ پشتیبان خودکار ساخته می‌شود. ادامه می‌دهی؟",parent=self):return
        try:
            os.makedirs(os.path.join(APP_DIR,"backups"),exist_ok=True)
            safety=os.path.join(APP_DIR,"backups",f"before_restore_{datetime.now():%Y%m%d_%H%M%S}.db")
            self._sqlite_backup_to(safety)
            # Close app-managed connections before replacing the DB file contents.
            src=sqlite3.connect(p); dst=sqlite3.connect(DB)
            try: src.backup(dst)
            finally: dst.close();src.close()
            _UNDO_STACK.clear();_REDO_STACK.clear();_save_history()
            self.load_matches();self.refresh()
            messagebox.showinfo("بازیابی", "پشتیبان با موفقیت بازیابی شد.",parent=self)
        except Exception as e:messagebox.showerror("بازیابی",f"بازیابی انجام نشد:\n{e}",parent=self)

    def schedule_auto_backup(self):
        """Create a daily SQLite-consistent rolling backup, retaining the latest 30."""
        try:
            folder=os.path.join(APP_DIR,"backups");os.makedirs(folder,exist_ok=True)
            path=os.path.join(folder,f"auto_{date.today().isoformat()}.db")
            if not os.path.exists(path): self._sqlite_backup_to(path)
            files=sorted((os.path.join(folder,n) for n in os.listdir(folder) if n.startswith("auto_") and n.endswith(".db")),key=os.path.getmtime,reverse=True)
            for old in files[30:]:
                try:os.remove(old)
                except Exception:pass
        except Exception:pass
        self.after(6*60*60*1000,self.schedule_auto_backup)
if __name__=="__main__":App().mainloop()
