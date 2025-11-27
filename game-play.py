import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

class GameNetManager:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 سیستم مدیریت گیم‌نت")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0a0e27")
        
        # رنگ‌های طرح - تم آبی و مشکی
        self.colors = {
            'bg_dark': '#000000',        # مشکی خالص
            'bg_medium': '#16213e',      # آبی تیره
            'bg_light': '#1f4068',       # آبی متوسط
            'accent_green': '#4488cc',   # آبی به جای سبز
            'accent_red': '#003366',     # آبی تیره به جای قرمز
            'accent_blue': '#4facfe',    # آبی روشن
            'accent_purple': '#5f27cd',  # بنفش کم رنگ
            'text_white': '#00ff00',     # سبز روشن
            'text_gray': '#00ff00'       # سبز روشن
        }
        
        # تنظیمات پیش‌فرض
        self.config_file = "gamenet_config.json"
        self.load_config()
        
        # لیست میزها
        self.tables = {}
        self.num_tables = 9  # 7 میز گیم‌نت + 2 میز بیلیارد
        self.table_names = [
            "بایرن", "رعال", "چلسی", "لیورپول",
            "بارسا", "میلان", "گیم پلی",
            "بیلیارد 1", "بیلیارد 2"
        ]
        # نوع میز: 'game' یا 'billiard'
        self.table_types = [
            'game', 'game', 'game', 'game',
            'game', 'game', 'game',
            'billiard', 'billiard'
        ]
        
        self.create_widgets()
        self.update_rate_display()  # به‌روزرسانی نرخ‌ها بعد از ساخت ویجت‌ها
        self.update_clock()
        
    def load_config(self):
        """بارگذاری تنظیمات از فایل"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                self.hourly_rate = config.get('hourly_rate', 70000)  # پیش‌فرض (دو دسته)
                self.billiard_rate = config.get('billiard_rate', 120000)     
           # نرخ‌های بر اساس تعداد دسته
                self.rates_by_players = config.get('rates_by_players', {
                    '1': 60000,  # تک دسته
                    '2': 70000,  # دو دسته
                    '3': 80000,  # سه دسته
                    '4': 90000   # چهار دسته
                })
                # محصولات سوپرمارکت
                self.supermarket_items = config.get('supermarket_items', [
                    {'name': 'نوشابه', 'price': 5000},
                    {'name': 'آب معدنی', 'price': 3000},
                    {'name': 'چیپس', 'price': 8000},
                    {'name': 'شکلات', 'price': 10000}
                ])
        else:
            self.hourly_rate = 70000
            self.billiard_rate = 120000
            self.rates_by_players = {
                '1': 60000,
                '2': 70000,
                '3': 80000,
                '4': 90000
            }
            self.supermarket_items = [
                {'name': 'نوشابه', 'price': 5000},
                {'name': 'آب معدنی', 'price': 3000},
                {'name': 'چیپس', 'price': 8000},
                {'name': 'شکلات', 'price': 10000}
            ]
            self.save_config()
    
    def save_config(self):
        """ذخیره تنظیمات در فایل"""
        config = {
            'hourly_rate': self.hourly_rate,
            'billiard_rate': self.billiard_rate,
            'rates_by_players': self.rates_by_players,
            'supermarket_items': self.supermarket_items
        }
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=4)
    
    def format_price(self, price):
        """فرمت کردن قیمت با ویرگول هر 3 رقم"""
        return f"{price:,}"
    
    def update_rate_display(self):
        """به‌روزرسانی نمایش نرخ‌ها"""
        # فعلا نیازی نیست چون نرخ‌ها مستقیم نوشته شدن
        pass
    
    def create_widgets(self):
        """ساخت رابط گرافیکی"""
        # هدر با گرادیانت شبیه‌سازی شده
        header_frame = tk.Frame(self.root, bg=self.colors['bg_medium'], height=60)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # عنوان اصلی
        title_label = tk.Label(
            header_frame, 
            text="🎮 سیستم مدیریت گیم‌نت 🎮",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['bg_medium'],
            fg=self.colors['accent_blue']
        )
        title_label.pack(pady=5)
        
        # ساعت و تاریخ
        self.clock_label = tk.Label(
            header_frame,
            text="",
            font=("Segoe UI", 9),
            bg=self.colors['bg_medium'],
            fg=self.colors['text_gray']
        )
        self.clock_label.pack()     
   
        # پنل اطلاعات و تنظیمات
        info_frame = tk.Frame(self.root, bg=self.colors['bg_light'], height=70)
        info_frame.pack(fill=tk.X, padx=15, pady=10)
        info_frame.pack_propagate(False)
        
        # سمت چپ - آمار
        stats_frame = tk.Frame(info_frame, bg=self.colors['bg_light'])
        stats_frame.pack(side=tk.LEFT, padx=15, pady=5)
        
        self.active_tables_label = tk.Label(
            stats_frame,
            text="میزهای فعال: 0",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['bg_light'],
            fg=self.colors['accent_blue']
        )
        self.active_tables_label.pack(anchor='w', pady=1)
        
        self.free_tables_label = tk.Label(
            stats_frame,
            text="میزهای آزاد: 7",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['bg_light'],
            fg=self.colors['accent_blue']
        )
        self.free_tables_label.pack(anchor='w', pady=1)
        
        # سمت راست - نرخ و دکمه
        rate_frame = tk.Frame(info_frame, bg=self.colors['bg_light'])
        rate_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # باکس نرخ‌ها کامپکت
        rates_box = tk.Frame(rate_frame, bg=self.colors['bg_dark'], relief=tk.RAISED, bd=2)
        rates_box.pack(side=tk.RIGHT, padx=5)
        
        # عنوان کوچکتر
        tk.Label(
            rates_box,
            text="💰 نرخ ساعتی",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=(3, 2))
        
        # همه نرخ‌ها در یک خط - کوچکتر
        rates_row = tk.Frame(rates_box, bg=self.colors['bg_dark'])
        rates_row.pack(padx=5, pady=(0, 3))   
     
        # تک دسته
        tk.Label(
            rates_row,
            text="تک: 60",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            padx=4,
            pady=2,
            relief=tk.GROOVE,
            bd=1
        ).pack(side=tk.LEFT, padx=1)
        
        # دو دسته
        tk.Label(
            rates_row,
            text="دو: 70",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            padx=4,
            pady=2,
            relief=tk.GROOVE,
            bd=1
        ).pack(side=tk.LEFT, padx=1)
        
        # سه دسته
        tk.Label(
            rates_row,
            text="سه: 80",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            padx=4,
            pady=2,
            relief=tk.GROOVE,
            bd=1
        ).pack(side=tk.LEFT, padx=1)
        
        # چهار دسته
        tk.Label(
            rates_row,
            text="چهار: 90",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            padx=4,
            pady=2,
            relief=tk.GROOVE,
            bd=1
        ).pack(side=tk.LEFT, padx=1)
        
        # بیلیارد
        tk.Label(
            rates_row,
            text="🎱 بیلیارد: 120K",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            padx=4,
            pady=2,
            relief=tk.GROOVE,
            bd=1
        ).pack(side=tk.LEFT, padx=1) 
       
        change_rate_btn = tk.Button(
            rate_frame,
            text="⚙️ تغییر نرخ",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['accent_purple'],
            fg=self.colors['text_white'],
            command=self.change_rate,
            cursor="hand2",
            relief=tk.FLAT,
            padx=15,
            pady=6,
            activebackground=self.colors['accent_blue'],
            activeforeground=self.colors['text_white']
        )
        change_rate_btn.pack(side=tk.RIGHT, padx=3)
        
        # دکمه مدیریت سوپرمارکت
        supermarket_btn = tk.Button(
            rate_frame,
            text="🛒 سوپرمارکت",
            font=("Segoe UI", 9, "bold"),
            bg=self.colors['accent_green'],
            fg=self.colors['text_white'],
            command=self.manage_supermarket,
            cursor="hand2",
            relief=tk.FLAT,
            padx=15,
            pady=6,
            activebackground=self.colors['accent_blue'],
            activeforeground=self.colors['text_white']
        )
        supermarket_btn.pack(side=tk.RIGHT, padx=3)
        
        # فریم میزها با اسکرول
        canvas_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        
        self.tables_container = tk.Frame(self.canvas, bg=self.colors['bg_dark'])
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.tables_container, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ساخت میزها در یک گرید (3 ردیف × 4 ستون)
        for i in range(self.num_tables):
            row = i // 4
            col = i % 4
            table_num = i + 1
            table_name = self.table_names[i]
            table_type = self.table_types[i]
            
            self.create_table_widget(self.tables_container, table_num, table_name, table_type, row, col)
        
        # به‌روزرسانی اسکرول
        self.tables_container.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # اسکرول با ماوس ویل
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # تنظیم عرض canvas برای responsive بودن
        self.canvas.bind('<Configure>', self._on_canvas_configure)    

    def create_table_widget(self, parent, table_num, table_name, table_type, row, col):
        """ساخت ویجت برای هر میز"""
        # تعیین رنگ و آیکون بر اساس نوع میز
        if table_type == 'billiard':
            icon = "🎱"
            accent_color = self.colors['accent_blue']
        else:
            icon = "⚽"
            accent_color = self.colors['accent_blue']  # همه آبی
        
        # فریم خارجی با سایه
        outer_frame = tk.Frame(
            parent,
            bg=self.colors['bg_dark'],
            relief=tk.FLAT
        )
        outer_frame.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        
        # تنظیم وزن ستون‌ها و ردیف‌ها - responsive
        parent.grid_columnconfigure(col, weight=1, minsize=280, uniform="tables")
        parent.grid_rowconfigure(row, weight=1, minsize=260)
        
        # فریم اصلی میز
        table_frame = tk.Frame(
            outer_frame,
            bg=self.colors['bg_medium'],
            relief=tk.RAISED,
            borderwidth=0,
            highlightthickness=3,
            highlightbackground=accent_color,
            highlightcolor=accent_color
        )
        table_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # هدر میز با آیکون
        header_frame = tk.Frame(table_frame, bg=self.colors['bg_light'], height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        table_label = tk.Label(
            header_frame,
            text=f"{icon} {table_name}",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors['bg_light'],
            fg=accent_color
        )
        table_label.pack(pady=12)
        
        # بدنه میز
        body_frame = tk.Frame(table_frame, bg=self.colors['bg_medium'])
        body_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)        

        # وضعیت با آیکون
        status_container = tk.Frame(body_frame, bg=self.colors['bg_medium'])
        status_container.pack(pady=10)
        
        status_label = tk.Label(
            status_container,
            text="✓ آزاد",
            font=("Segoe UI", 17, "bold"),
            bg=self.colors['bg_medium'],
            fg=accent_color
        )
        status_label.pack()
        
        # زمان شروع
        time_container = tk.Frame(body_frame, bg=self.colors['bg_dark'])
        time_container.pack(pady=10, fill=tk.X)
        
        time_label = tk.Label(
            time_container,
            text="⏱️ --:--",
            font=("Segoe UI", 14),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_gray'],
            pady=10
        )
        time_label.pack()
        
        # مدت زمان بازی (مخفی در ابتدا)
        duration_label = tk.Label(
            body_frame,
            text="",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['bg_medium'],
            fg=self.colors['accent_blue']
        )
        duration_label.pack(pady=5)
        
        # دکمه باز/بسته کردن با استایل بهتر
        action_btn = tk.Button(
            body_frame,
            text="▶ باز کردن میز",
            font=("Segoe UI", 14, "bold"),
            bg=accent_color,
            fg=self.colors['bg_dark'],
            command=lambda: self.toggle_table(table_num, table_name),
            cursor="hand2",
            relief=tk.FLAT,
            padx=25,
            pady=15,
            activebackground=self.colors['accent_blue'],
            activeforeground=self.colors['text_white']
        )
        action_btn.pack(pady=18, fill=tk.X, padx=12)
        
        # ذخیره اطلاعات میز
        self.tables[table_num] = {
            'name': table_name,
            'type': table_type,
            'icon': icon,
            'accent_color': accent_color,
            'outer_frame': outer_frame,
            'frame': table_frame,
            'header_frame': header_frame,
            'table_label': table_label,
            'status_label': status_label,
            'time_label': time_label,
            'duration_label': duration_label,
            'action_btn': action_btn,
            'is_open': False,
            'start_time': None
        }

    def toggle_table(self, table_num, table_name):
        """باز یا بسته کردن میز"""
        table = self.tables[table_num]
        
        if not table['is_open']:
            # اگر میز گیم‌نت است، ابتدا تعداد دسته را بپرس
            if table['type'] == 'game':
                self.show_player_selection_dialog(table_num, table_name)
            else:
                # برای بیلیارد مستقیم باز کن
                self.open_table(table_num, table_name, None)
        else:
            # بستن میز و محاسبه هزینه
            self.close_table(table_num)
    
    def open_table(self, table_num, table_name, num_players):
        """باز کردن میز"""
        table = self.tables[table_num]
        
        table['is_open'] = True
        table['start_time'] = datetime.now()
        table['num_players'] = num_players  # ذخیره تعداد دسته
        
        # تغییر ظاهر به حالت فعال
        table['frame'].configure(
            bg=self.colors['bg_medium'],
            highlightbackground=self.colors['accent_red'],
            highlightthickness=5
        )
        table['header_frame'].configure(bg=self.colors['accent_red'])
        
        # نمایش تعداد دسته در عنوان
        if num_players:
            player_text = f" ({num_players} دسته)"
        else:
            player_text = ""
        
        table['table_label'].configure(
            text=f"🎮 {table_name}{player_text}",
            bg=self.colors['accent_red'],
            fg=self.colors['text_white']
        )
        table['status_label'].configure(
            text="● در حال بازی",
            fg=self.colors['accent_red']
        )
        table['time_label'].configure(
            text=f"⏱️ شروع: {table['start_time'].strftime('%H:%M')}",
            fg=self.colors['text_white']
        )
        table['action_btn'].configure(
            text="■ بستن و محاسبه",
            bg=self.colors['accent_red'],
            fg=self.colors['text_white'],
            activebackground=self.colors['accent_purple']
        )
        
        # شروع به‌روزرسانی مدت زمان
        self.update_duration(table_num)
        self.update_stats() 
   
    def close_table(self, table_num):
        """بستن میز و محاسبه هزینه"""
        table = self.tables[table_num]
        
        if table['start_time']:
            end_time = datetime.now()
            duration = end_time - table['start_time']
            
            # محاسبه ساعت با نرخ مناسب
            hours = duration.total_seconds() / 3600
            
            if table['type'] == 'billiard':
                rate = self.billiard_rate
            else:
                # برای گیم‌نت، نرخ بر اساس تعداد دسته
                num_players = table.get('num_players', '2')
                rate = self.rates_by_players.get(num_players, self.hourly_rate)
            
            cost = int(hours * rate)
            
            # نمایش اطلاعات
            hours_display = int(hours)
            minutes_display = int((hours - hours_display) * 60)
            seconds_display = int(duration.total_seconds() % 60)
            
            # ابتدا پرسیدن از سوپرمارکت
            self.ask_supermarket_items(table_num, hours_display, minutes_display, seconds_display, cost, rate)
            
            # بازگشت به حالت اولیه
            table['is_open'] = False
            table['start_time'] = None
            
            accent_color = table['accent_color']
            icon = table['icon']
            
            table['frame'].configure(
                highlightbackground=accent_color,
                highlightthickness=3
            )
            table['header_frame'].configure(bg=self.colors['bg_light'])
            table['table_label'].configure(
                text=f"{icon} {table['name']}",
                bg=self.colors['bg_light'],
                fg=accent_color
            )
            table['status_label'].configure(
                text="✓ آزاد",
                fg=accent_color
            )
            table['time_label'].configure(
                text="⏱️ --:--",
                fg=self.colors['text_gray']
            )
            table['duration_label'].configure(text="")
            table['action_btn'].configure(
                text="▶ باز کردن میز",
                bg=accent_color,
                fg=self.colors['bg_dark'],
                activebackground=self.colors['accent_blue']
            )
            
            self.update_stats() 
   
    def show_player_selection_dialog(self, table_num, table_name):
        """نمایش پنجره انتخاب تعداد دسته"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🎮 انتخاب تعداد دسته")
        dialog.geometry("600x700")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(True, True)
        dialog.minsize(500, 600)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        # غیرفعال کردن اسکرول اصلی موقتا
        self.canvas.unbind_all("<MouseWheel>")
        
        # تابع برای بازگردانی اسکرول وقتی dialog بسته میشه
        def on_dialog_close():
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
            dialog.destroy()
        
        dialog.protocol("WM_DELETE_WINDOW", on_dialog_close)
        
        # هدر
        header = tk.Frame(dialog, bg=self.colors['accent_blue'])
        header.pack(fill=tk.X)
        
        tk.Label(
            header,
            text=f"⚽ {table_name}",
            font=("Segoe UI", 26, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['bg_dark']
        ).pack(pady=30)
        
        # فریم اسکرول
        canvas_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # محتوای اسکرول
        tk.Label(
            scrollable_frame,
            text="چند دسته بازی می‌کنند؟",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white']
        ).pack(pady=(20, 30))
        
        def select_players(num):
            dialog.destroy()
            # بازگردانی اسکرول اصلی
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
            self.open_table(table_num, table_name, num)
        
        # دکمه‌های تعداد دسته
        for num in ['1', '2', '3', '4']:
            rate = self.rates_by_players[num]
            
            btn_container = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], relief=tk.RAISED, bd=3)
            btn_container.pack(pady=12, padx=40, fill=tk.X)
            
            btn = tk.Button(
                btn_container,
                text=f"{'🎮 تک دسته' if num == '1' else f'🎮 {num} دسته'}\n💰 {self.format_price(rate)} تومان/ساعت",
                font=("Segoe UI", 16, "bold"),
                bg=self.colors['bg_medium'],
                fg=self.colors['accent_blue'],
                command=lambda n=num: select_players(n),
                cursor="hand2",
                relief=tk.FLAT,
                padx=50,
                pady=25,
                activebackground=self.colors['accent_blue'],
                activeforeground=self.colors['text_white']
            )
            btn.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)        

        # دکمه انصراف
        def cancel_dialog():
            dialog.destroy()
            # بازگردانی اسکرول اصلی
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        tk.Button(
            scrollable_frame,
            text="✕ انصراف",
            font=("Segoe UI", 15, "bold"),
            bg=self.colors['accent_red'],
            fg=self.colors['text_white'],
            command=cancel_dialog,
            cursor="hand2",
            relief=tk.FLAT,
            padx=50,
            pady=15
        ).pack(pady=30)
        
        # به‌روزرسانی اسکرول
        scrollable_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
        
        # اسکرول با ماوس ویل برای کل پنجره
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        # bind کردن اسکرول برای همه المان‌های پنجره
        dialog.bind("<MouseWheel>", _on_mousewheel)
        canvas.bind("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        canvas_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # bind کردن برای همه فرزندان scrollable_frame
        def bind_mousewheel_recursive(widget):
            widget.bind("<MouseWheel>", _on_mousewheel)
            for child in widget.winfo_children():
                bind_mousewheel_recursive(child)
        
        bind_mousewheel_recursive(scrollable_frame)
        
        # تنظیم عرض canvas
        def _on_canvas_configure(event):
            canvas.itemconfig(canvas.create_window((0, 0), window=scrollable_frame, anchor="nw"), width=event.width)
        
        canvas.bind('<Configure>', _on_canvas_configure)
    
    def show_payment_dialog(self, table_num, hours, minutes, seconds, cost, rate, extra_cost=0, purchased_items=[]):
        """نمایش پنجره محاسبه هزینه"""
        dialog = tk.Toplevel(self.root)
        dialog.title("💰 محاسبه هزینه")
        dialog.geometry("650x750")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        # هدر
        header = tk.Frame(dialog, bg=self.colors['accent_blue'])
        header.pack(fill=tk.X)
        
        table_name = self.tables[table_num]['name']
        
        tk.Label(
            header,
            text=f"⚽ میز {table_name} ⚽",
            font=("Segoe UI", 26, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['bg_dark'],
            wraplength=550,
            justify="center"
        ).pack(pady=20, padx=20) 
       
        # بدنه
        body = tk.Frame(dialog, bg=self.colors['bg_dark'])
        body.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # مدت زمان
        duration_frame = tk.Frame(body, bg=self.colors['bg_medium'], relief=tk.FLAT)
        duration_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            duration_frame,
            text="⏱️ مدت بازی",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['bg_medium'],
            fg=self.colors['text_gray']
        ).pack(pady=8)
        
        tk.Label(
            duration_frame,
            text=f"{hours} ساعت و {minutes} دقیقه و {seconds} ثانیه",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_medium'],
            fg=self.colors['accent_blue']
        ).pack(pady=8)
        
        # نرخ و هزینه بازی
        tk.Label(
            body,
            text=f"نرخ ساعتی: {self.format_price(rate)} تومان",
            font=("Segoe UI", 12),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_gray']
        ).pack(pady=5)
        
        tk.Label(
            body,
            text=f"هزینه بازی: {self.format_price(cost)} تومان",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=5)
        
        # محصولات سوپرمارکت
        if purchased_items:
            tk.Label(
                body,
                text="🛒 خریدهای سوپرمارکت:",
                font=("Segoe UI", 13, "bold"),
                bg=self.colors['bg_dark'],
                fg=self.colors['accent_green']
            ).pack(pady=(15, 5))
            
            items_frame = tk.Frame(body, bg=self.colors['bg_medium'], relief=tk.SUNKEN, bd=2)
            items_frame.pack(fill=tk.X, pady=5)
            
            for item_text in purchased_items:
                tk.Label(
                    items_frame,
                    text=f"• {item_text}",
                    font=("Segoe UI", 11),
                    bg=self.colors['bg_medium'],
                    fg=self.colors['text_white'],
                    anchor='w'
                ).pack(anchor='w', padx=15, pady=3)
            
            tk.Label(
                body,
                text=f"هزینه سوپرمارکت: {self.format_price(extra_cost)} تومان",
                font=("Segoe UI", 13, "bold"),
                bg=self.colors['bg_dark'],
                fg=self.colors['accent_green']
            ).pack(pady=5)
        
        # خط جدا کننده
        separator = tk.Frame(body, bg=self.colors['accent_blue'], height=3)
        separator.pack(fill=tk.X, pady=15)
        
        # مبلغ نهایی
        total_cost = cost + extra_cost
        
        cost_frame = tk.Frame(body, bg=self.colors['accent_red'], relief=tk.RAISED, bd=3)
        cost_frame.pack(fill=tk.BOTH, expand=True, pady=15, ipady=15)
        
        tk.Label(
            cost_frame,
            text="💰 مبلغ قابل پرداخت 💰",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['accent_red'],
            fg=self.colors['text_white']
        ).pack(pady=(15, 8))
        
        # قیمت با پس‌زمینه تیره برای تضاد بیشتر
        price_container = tk.Frame(cost_frame, bg=self.colors['bg_dark'])
        price_container.pack(pady=8, padx=30, fill=tk.X)
        
        tk.Label(
            price_container,
            text=self.format_price(total_cost),
            font=("Segoe UI", 42, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue'],
            pady=15
        ).pack()
        
        tk.Label(
            price_container,
            text="تومان",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_white'],
            pady=3
        ).pack()
        
        # دکمه بستن
        tk.Button(
            body,
            text="✓ تایید و بستن",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['bg_dark'],
            command=dialog.destroy,
            cursor="hand2",
            relief=tk.FLAT,
            padx=40,
            pady=15
        ).pack(pady=20) 
   
    def change_rate(self):
        """تغییر نرخ ساعتی"""
        dialog = tk.Toplevel(self.root)
        dialog.title("⚙️ تنظیمات نرخ")
        dialog.geometry("550x700")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        # هدر
        header = tk.Frame(dialog, bg=self.colors['accent_purple'])
        header.pack(fill=tk.X)
        
        tk.Label(
            header,
            text="⚙️ تنظیمات نرخ",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors['accent_purple'],
            fg=self.colors['text_white']
        ).pack(pady=20)
        
        # بدنه با اسکرول
        body = tk.Frame(dialog, bg=self.colors['bg_dark'])
        body.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # نرخ‌های گیم‌نت بر اساس تعداد دسته
        tk.Label(
            body,
            text="🎮 نرخ گیم‌نت (تومان/ساعت)",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=(10, 15))
        
        player_entries = {}
        player_labels = {
            '1': 'تک دسته',
            '2': 'دو دسته',
            '3': 'سه دسته',
            '4': 'چهار دسته'
        }
        
        for num in ['1', '2', '3', '4']:
            frame = tk.Frame(body, bg=self.colors['bg_dark'])
            frame.pack(pady=5)
            
            tk.Label(
                frame,
                text=f"{player_labels[num]}:",
                font=("Segoe UI", 13),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_gray'],
                width=12,
                anchor='e'
            ).pack(side=tk.LEFT, padx=5)
            
            entry = tk.Entry(
                frame,
                font=("Segoe UI", 14),
                justify="center",
                width=15,
                bg=self.colors['bg_medium'],
                fg=self.colors['text_white'],
                insertbackground=self.colors['accent_blue'],
                relief=tk.FLAT,
                bd=3
            )
            entry.insert(0, str(self.rates_by_players[num]))
            entry.pack(side=tk.LEFT, padx=5, ipady=5)
            player_entries[num] = entry
        
        # خط جدا کننده
        tk.Frame(body, bg=self.colors['accent_purple'], height=2).pack(fill=tk.X, pady=20)
        
        # نرخ بیلیارد
        tk.Label(
            body,
            text="🎱 نرخ بیلیارد (تومان/ساعت)",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=(10, 15))
        
        billiard_frame = tk.Frame(body, bg=self.colors['bg_dark'])
        billiard_frame.pack(pady=5)
        
        billiard_entry = tk.Entry(
            billiard_frame,
            font=("Segoe UI", 14),
            justify="center",
            width=15,
            bg=self.colors['bg_medium'],
            fg=self.colors['text_white'],
            insertbackground=self.colors['accent_blue'],
            relief=tk.FLAT,
            bd=3
        )
        billiard_entry.insert(0, str(self.billiard_rate))
        billiard_entry.pack(ipady=5)
        
        player_entries['1'].focus()
        player_entries['1'].select_range(0, tk.END)  
      
        def save_new_rates():
            try:
                new_rates = {}
                for num in ['1', '2', '3', '4']:
                    rate = int(player_entries[num].get().replace(',', ''))
                    if rate <= 0:
                        messagebox.showerror("خطا", "همه نرخ‌ها باید بیشتر از صفر باشند")
                        return
                    new_rates[num] = rate
                
                new_billiard_rate = int(billiard_entry.get().replace(',', ''))
                if new_billiard_rate <= 0:
                    messagebox.showerror("خطا", "نرخ بیلیارد باید بیشتر از صفر باشد")
                    return
                
                # ذخیره نرخ‌های جدید
                self.rates_by_players = new_rates
                self.hourly_rate = new_rates['2']  # پیش‌فرض دو دسته
                self.billiard_rate = new_billiard_rate
                self.save_config()
                
                # به‌روزرسانی نمایش
                self.update_rate_display()
                
                dialog.destroy()
                messagebox.showinfo("✓ موفق", "نرخ‌های جدید با موفقیت ثبت شد")
                
            except ValueError:
                messagebox.showerror("خطا", "لطفا اعداد معتبر وارد کنید")
        
        btn_frame = tk.Frame(body, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=25)
        
        tk.Button(
            btn_frame,
            text="✓ ذخیره",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['bg_dark'],
            command=save_new_rates,
            cursor="hand2",
            relief=tk.FLAT,
            padx=40,
            pady=12
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="✕ انصراف",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['accent_red'],
            fg=self.colors['text_white'],
            command=dialog.destroy,
            cursor="hand2",
            relief=tk.FLAT,
            padx=40,
            pady=12
        ).pack(side=tk.LEFT, padx=5)
        
        dialog.bind('<Escape>', lambda e: dialog.destroy())
    
    def manage_supermarket(self):
        """مدیریت محصولات سوپرمارکت"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🛒 مدیریت سوپرمارکت")
        dialog.geometry("700x750")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(True, True)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        # غیرفعال کردن اسکرول پنجره اصلی
        self.canvas.unbind_all("<MouseWheel>")
        
        # بازگردانی اسکرول پنجره اصلی هنگام بستن
        def on_dialog_close():
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
            dialog.destroy()
        
        dialog.protocol("WM_DELETE_WINDOW", on_dialog_close)
        
        # هدر
        header = tk.Frame(dialog, bg=self.colors['accent_green'])
        header.pack(fill=tk.X)
        
        tk.Label(
            header,
            text="🛒 مدیریت سوپرمارکت",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors['accent_green'],
            fg=self.colors['text_white']
        ).pack(pady=20)
        
        # بدنه
        body = tk.Frame(dialog, bg=self.colors['bg_dark'])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # لیست محصولات
        tk.Label(
            body,
            text="📦 لیست محصولات",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=(10, 15))
        
        # فریم اسکرول برای لیست
        list_frame = tk.Frame(body, bg=self.colors['bg_medium'], relief=tk.SUNKEN, bd=2)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        canvas = tk.Canvas(list_frame, bg=self.colors['bg_medium'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        items_container = tk.Frame(canvas, bg=self.colors['bg_medium'])
        
        canvas.create_window((0, 0), window=items_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # تابع اسکرول با ماوس ویل
        def _on_list_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def refresh_items_list():
            # پاک کردن لیست فعلی
            for widget in items_container.winfo_children():
                widget.destroy()
            
            # نمایش محصولات
            for idx, item in enumerate(self.supermarket_items):
                item_frame = tk.Frame(items_container, bg=self.colors['bg_dark'], relief=tk.RAISED, bd=2)
                item_frame.pack(fill=tk.X, padx=10, pady=5)
                
                info_frame = tk.Frame(item_frame, bg=self.colors['bg_dark'])
                info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                tk.Label(
                    info_frame,
                    text=item['name'],
                    font=("Segoe UI", 13, "bold"),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_white'],
                    anchor='w'
                ).pack(anchor='w')
                
                tk.Label(
                    info_frame,
                    text=f"💰 {self.format_price(item['price'])} تومان",
                    font=("Segoe UI", 11),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['accent_blue'],
                    anchor='w'
                ).pack(anchor='w')
                
                # دکمه حذف
                tk.Button(
                    item_frame,
                    text="🗑️",
                    font=("Segoe UI", 12),
                    bg=self.colors['accent_red'],
                    fg=self.colors['text_white'],
                    command=lambda i=idx: delete_item(i),
                    cursor="hand2",
                    relief=tk.FLAT,
                    padx=15,
                    pady=5
                ).pack(side=tk.RIGHT, padx=5)
            
            items_container.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
            
            # bind مجدد اسکرول برای المان‌های جدید
            def bind_mousewheel_to_children(widget):
                widget.bind("<MouseWheel>", _on_list_mousewheel)
                for child in widget.winfo_children():
                    bind_mousewheel_to_children(child)
            
            bind_mousewheel_to_children(items_container)
        
        def delete_item(idx):
            if messagebox.askyesno("تایید حذف", f"آیا از حذف '{self.supermarket_items[idx]['name']}' مطمئن هستید؟"):
                self.supermarket_items.pop(idx)
                self.save_config()
                refresh_items_list()
        
        # اسکرول با ماوس ویل برای لیست محصولات
        canvas.bind("<MouseWheel>", _on_list_mousewheel)
        list_frame.bind("<MouseWheel>", _on_list_mousewheel)
        
        refresh_items_list()
        
        # فرم افزودن محصول جدید
        tk.Label(
            body,
            text="➕ افزودن محصول جدید",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['accent_blue']
        ).pack(pady=(20, 10))
        
        add_frame = tk.Frame(body, bg=self.colors['bg_dark'])
        add_frame.pack(pady=10)
        
        tk.Label(
            add_frame,
            text="نام:",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_gray']
        ).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        
        name_entry = tk.Entry(
            add_frame,
            font=("Segoe UI", 11),
            width=20,
            bg=self.colors['bg_medium'],
            fg=self.colors['text_white'],
            insertbackground=self.colors['accent_blue'],
            relief=tk.FLAT,
            bd=2
        )
        name_entry.grid(row=0, column=1, padx=5, pady=5, ipady=3)
        
        tk.Label(
            add_frame,
            text="قیمت:",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_gray']
        ).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        
        price_entry = tk.Entry(
            add_frame,
            font=("Segoe UI", 11),
            width=20,
            bg=self.colors['bg_medium'],
            fg=self.colors['text_white'],
            insertbackground=self.colors['accent_blue'],
            relief=tk.FLAT,
            bd=2
        )
        price_entry.grid(row=1, column=1, padx=5, pady=5, ipady=3)
        
        def add_item():
            name = name_entry.get().strip()
            price_str = price_entry.get().strip()
            
            if not name:
                messagebox.showerror("خطا", "لطفا نام محصول را وارد کنید")
                return
            
            try:
                price = int(price_str.replace(',', ''))
                if price <= 0:
                    messagebox.showerror("خطا", "قیمت باید بیشتر از صفر باشد")
                    return
                
                self.supermarket_items.append({'name': name, 'price': price})
                self.save_config()
                refresh_items_list()
                
                name_entry.delete(0, tk.END)
                price_entry.delete(0, tk.END)
                name_entry.focus()
                
            except ValueError:
                messagebox.showerror("خطا", "لطفا قیمت معتبر وارد کنید")
        
        tk.Button(
            add_frame,
            text="➕ افزودن",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['text_white'],
            command=add_item,
            cursor="hand2",
            relief=tk.FLAT,
            padx=20,
            pady=8
        ).grid(row=2, column=0, columnspan=2, pady=15)
        
        # دکمه بستن
        tk.Button(
            body,
            text="✓ بستن",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['accent_purple'],
            fg=self.colors['text_white'],
            command=on_dialog_close,
            cursor="hand2",
            relief=tk.FLAT,
            padx=40,
            pady=12
        ).pack(pady=15)
        
        name_entry.focus()
    
    def ask_supermarket_items(self, table_num, hours, minutes, seconds, base_cost, rate):
        """پرسیدن از کاربر برای خرید از سوپرمارکت"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🛒 سوپرمارکت")
        dialog.geometry("650x700")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(True, True)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        # غیرفعال کردن اسکرول پنجره اصلی
        self.canvas.unbind_all("<MouseWheel>")
        
        # بازگردانی اسکرول پنجره اصلی هنگام بستن
        def restore_main_scroll():
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        dialog.protocol("WM_DELETE_WINDOW", lambda: (restore_main_scroll(), dialog.destroy()))
        
        # هدر
        header = tk.Frame(dialog, bg=self.colors['accent_green'])
        header.pack(fill=tk.X)
        
        tk.Label(
            header,
            text="🛒 آیا چیزی از سوپرمارکت داشتید؟",
            font=("Segoe UI", 20, "bold"),
            bg=self.colors['accent_green'],
            fg=self.colors['text_white']
        ).pack(pady=20)
        
        # بدنه
        body = tk.Frame(dialog, bg=self.colors['bg_dark'])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # لیست محصولات با چک باکس
        selected_items = {}  # {index: quantity}
        
        if not self.supermarket_items:
            tk.Label(
                body,
                text="⚠️ هیچ محصولی در سوپرمارکت ثبت نشده است",
                font=("Segoe UI", 14),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_gray']
            ).pack(pady=50)
        else:
            # فریم اسکرول
            canvas_frame = tk.Frame(body, bg=self.colors['bg_dark'])
            canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_dark'], highlightthickness=0)
            scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            items_container = tk.Frame(canvas, bg=self.colors['bg_dark'])
            
            canvas.create_window((0, 0), window=items_container, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            for idx, item in enumerate(self.supermarket_items):
                item_frame = tk.Frame(items_container, bg=self.colors['bg_medium'], relief=tk.RAISED, bd=2)
                item_frame.pack(fill=tk.X, padx=10, pady=8)
                
                # چک باکس و اطلاعات
                check_var = tk.IntVar(value=0)
                
                left_frame = tk.Frame(item_frame, bg=self.colors['bg_medium'])
                left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                check = tk.Checkbutton(
                    left_frame,
                    text=item['name'],
                    variable=check_var,
                    font=("Segoe UI", 13, "bold"),
                    bg=self.colors['bg_medium'],
                    fg=self.colors['text_white'],
                    selectcolor=self.colors['bg_dark'],
                    activebackground=self.colors['bg_medium'],
                    activeforeground=self.colors['accent_blue'],
                    cursor="hand2"
                )
                check.pack(anchor='w')
                
                tk.Label(
                    left_frame,
                    text=f"💰 {self.format_price(item['price'])} تومان",
                    font=("Segoe UI", 11),
                    bg=self.colors['bg_medium'],
                    fg=self.colors['accent_blue']
                ).pack(anchor='w')
                
                # تعداد
                qty_frame = tk.Frame(item_frame, bg=self.colors['bg_medium'])
                qty_frame.pack(side=tk.RIGHT, padx=10)
                
                tk.Label(
                    qty_frame,
                    text="تعداد:",
                    font=("Segoe UI", 10),
                    bg=self.colors['bg_medium'],
                    fg=self.colors['text_gray']
                ).pack()
                
                qty_spinbox = tk.Spinbox(
                    qty_frame,
                    from_=1,
                    to=99,
                    width=5,
                    font=("Segoe UI", 11),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_white'],
                    buttonbackground=self.colors['accent_blue'],
                    relief=tk.FLAT,
                    bd=2
                )
                qty_spinbox.pack()
                
                selected_items[idx] = {'var': check_var, 'qty': qty_spinbox}
            
            items_container.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
            
            # اسکرول با ماوس ویل
            def _on_items_mousewheel(event):
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            
            canvas.bind("<MouseWheel>", _on_items_mousewheel)
            canvas_frame.bind("<MouseWheel>", _on_items_mousewheel)
            items_container.bind("<MouseWheel>", _on_items_mousewheel)
            
            # bind برای همه فرزندان
            def bind_mousewheel_to_children(widget):
                widget.bind("<MouseWheel>", _on_items_mousewheel)
                for child in widget.winfo_children():
                    bind_mousewheel_to_children(child)
            
            bind_mousewheel_to_children(items_container)
        
        # دکمه‌ها
        btn_frame = tk.Frame(body, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20)
        
        def calculate_with_items():
            extra_cost = 0
            purchased_items = []
            
            for idx, widgets in selected_items.items():
                if widgets['var'].get() == 1:
                    qty = int(widgets['qty'].get())
                    item = self.supermarket_items[idx]
                    item_cost = item['price'] * qty
                    extra_cost += item_cost
                    purchased_items.append(f"{item['name']} × {qty}")
            
            restore_main_scroll()
            dialog.destroy()
            self.show_payment_dialog(table_num, hours, minutes, seconds, base_cost, rate, extra_cost, purchased_items)
        
        def skip_supermarket():
            restore_main_scroll()
            dialog.destroy()
            self.show_payment_dialog(table_num, hours, minutes, seconds, base_cost, rate, 0, [])
        
        tk.Button(
            btn_frame,
            text="✓ محاسبه با سوپرمارکت",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['text_white'],
            command=calculate_with_items,
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=12
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            btn_frame,
            text="⏭️ بدون سوپرمارکت",
            font=("Segoe UI", 13, "bold"),
            bg=self.colors['accent_red'],
            fg=self.colors['text_white'],
            command=skip_supermarket,
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=12
        ).pack(side=tk.LEFT, padx=10)
    
    def update_duration(self, table_num):
        """به‌روزرسانی مدت زمان بازی"""
        table = self.tables[table_num]
        
        if table['is_open'] and table['start_time']:
            duration = datetime.now() - table['start_time']
            hours = int(duration.total_seconds() // 3600)
            minutes = int((duration.total_seconds() % 3600) // 60)
            seconds = int(duration.total_seconds() % 60)
            
            table['duration_label'].configure(
                text=f"⏳ {hours:02d}:{minutes:02d}:{seconds:02d}"
            )
            
            # به‌روزرسانی هر ثانیه
            self.root.after(1000, lambda: self.update_duration(table_num))
    
    def update_stats(self):
        """به‌روزرسانی آمار میزها"""
        active = sum(1 for t in self.tables.values() if t['is_open'])
        free = self.num_tables - active
        
        self.active_tables_label.configure(text=f"میزهای فعال: {active}")
        self.free_tables_label.configure(text=f"میزهای آزاد: {free}")
    
    def update_clock(self):
        """به‌روزرسانی ساعت"""
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y/%m/%d")
        
        self.clock_label.configure(text=f"📅 {date_str}  🕐 {time_str}")
        self.root.after(1000, self.update_clock)
    
    def _on_mousewheel(self, event):
        """اسکرول با ماوس ویل"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _on_canvas_configure(self, event):
        """تنظیم عرض canvas برای responsive بودن"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_window, width=canvas_width)

def main():
    root = tk.Tk()
    app = GameNetManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()