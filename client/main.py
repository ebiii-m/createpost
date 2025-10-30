import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import queue
import threading
import os
from get_response import APIClient, APIResponse
from createdoc import DocxGenerator

class TextProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("پردازشگر پیشرفته متن")
        self.root.geometry("800x700")
        
        # صف برای ارتباط بین threadها
        self.message_queue = queue.Queue()
        
        # ایجاد نمونه APIClient
        self.api_client = APIClient(base_url="http://127.0.0.1:8000", timeout=300)  # URL را جایگزین کنید
        
        # ایجاد رابط کاربری
        self.create_widgets()
        
        # بررسی پیام‌های دریافتی از threadهای دیگر
        self.check_queue()
    
    def create_widgets(self):
        """ایجاد تمام المان‌های رابط کاربری"""
        self.create_input_section()
        self.create_output_section()
        self.create_progress_section()
        self.create_action_buttons()
    
    def create_input_section(self):
        """بخش ورودی متن/فایل"""
        frame = ttk.LabelFrame(self.root, text="ورودی", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.notebook = ttk.Notebook(frame)
        
        # تب متن مستقیم
        tab_text = ttk.Frame(self.notebook)
        self.text_input = tk.Text(tab_text, height=15, wrap=tk.WORD)
        self.text_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # تب فایل
        tab_file = ttk.Frame(self.notebook)
        self.file_entry = ttk.Entry(tab_file)
        self.file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(
            tab_file, 
            text="انتخاب فایل",
            command=self.browse_file
        ).pack(side=tk.LEFT, padx=5)
        
        self.notebook.add(tab_text, text="متن مستقیم")
        self.notebook.add(tab_file, text="ورود از فایل")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_output_section(self):
        """بخش تنظیمات خروجی"""
        frame = ttk.LabelFrame(self.root, text="تنظیمات خروجی", padding=10)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # مسیر ذخیره‌سازی
        ttk.Label(frame, text="مسیر ذخیره:").grid(row=0, column=0, sticky="w")
        self.path_entry = ttk.Entry(frame)
        self.path_entry.grid(row=0, column=1, sticky="ew", padx=5)
        ttk.Button(
            frame,
            text="انتخاب مسیر",
            command=self.browse_path
        ).grid(row=0, column=2)
        
        # نام فایل
        ttk.Label(frame, text="نام فایل:").grid(row=1, column=0, sticky="w", pady=5)
        self.filename_entry = ttk.Entry(frame)
        self.filename_entry.grid(row=1, column=1, sticky="ew", padx=5)
        
        # زبان API
        ttk.Label(frame, text="زبان:").grid(row=2, column=0, sticky="w", pady=5)
        self.language_var = tk.StringVar(value="persian")  # مقدار پیش‌فرض
        self.language_combobox = ttk.Combobox(
            frame,
            textvariable=self.language_var,
            values=["persian", "english", "arabic", "italian"],  # گزینه‌های زبان
            state="readonly"  # فقط انتخاب از لیست
        )
        self.language_combobox.grid(row=2, column=1, sticky="ew", padx=5)
        
        frame.columnconfigure(1, weight=1)
    
    def create_progress_section(self):
        """بخش نمایش پیشرفت"""
        self.progress_frame = ttk.LabelFrame(self.root, text="پیشرفت", padding=10)
        self.progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.progress_label = ttk.Label(self.progress_frame, text="آماده")
        self.progress_label.pack(anchor="w")
        
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            orient=tk.HORIZONTAL,
            mode='determinate'
        )
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        self.log_text = tk.Text(
            self.progress_frame,
            height=8,
            state=tk.DISABLED,
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def create_action_buttons(self):
        """دکمه‌های عملیاتی"""
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.process_btn = ttk.Button(
            btn_frame,
            text="پردازش",
            command=self.start_processing,
            state=tk.NORMAL
        )
        self.process_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="خروج",
            command=self.root.quit
        ).pack(side=tk.RIGHT, padx=5)
    
    def browse_file(self):
        """انتخاب فایل ورودی"""
        filepath = filedialog.askopenfilename(filetypes=[("فایل متنی", "*.txt")])
        if filepath:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, filepath)
            self.log("فایل انتخاب شد: " + os.path.basename(filepath))
    
    def browse_path(self):
        """انتخاب مسیر ذخیره‌سازی"""
        path = filedialog.askdirectory()
        if path:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, path)
            self.log("مسیر ذخیره تنظیم شد: " + path)
    
    def start_processing(self):
        """شروع پردازش در thread جداگانه"""
        input_data = self.get_input_data()
        output_path = self.path_entry.get()
        filename = self.filename_entry.get()
        language = self.language_var.get()  # دریافت زبان انتخاب‌شده
        
        if not self.validate_inputs(input_data, output_path, filename):
            return
        
        # غیرفعال کردن UI در حین پردازش
        self.toggle_ui_state(False)
        self.progress_bar["value"] = 0
        self.log("شروع پردازش...")
        
        # ایجاد thread پردازش
        processing_thread = threading.Thread(
            target=self.process_data,
            args=(input_data, output_path, filename, language),
            daemon=True
        )
        processing_thread.start()
    
    def process_data(self, input_data, output_path, filename, language):
        """پردازش اصلی (در thread جداگانه اجرا می‌شود)"""
        try:
            if isinstance(input_data, str):
                self.process_single_text(input_data, output_path, filename, language)
            else:
                self.process_text_file(input_data, output_path, filename, language)
            
            self.queue_message(("success", "پردازش با موفقیت انجام شد"))
        except Exception as e:
            self.queue_message(("error", f"خطا در پردازش: {str(e)}"))
        finally:
            self.queue_message(("ui_state", True))
    
    def process_single_text(self, text, output_path, filename, language):
        """پردازش متن واحد با استفاده از API و تولید سند"""
        self.queue_message(("progress", 10))
        self.queue_message(("log", "در حال ارسال درخواست به API..."))
        
        # ارسال درخواست به API با زبان انتخاب‌شده
        api_response = self.api_client.get_content(query=text, lang=language)
        
        if not api_response.success:
            self.queue_message(("error", f"خطا در دریافت پاسخ API: {api_response.error}"))
            return
        
        self.queue_message(("progress", 50))
        self.queue_message(("log", "در حال تولید سند..."))
        
        # تولید سند با استفاده از DocxGenerator
        doc_generator = DocxGenerator(output_path=output_path, filename=filename)
        success = doc_generator.generate_from_api_response(api_response.data)
        
        if not success:
            self.queue_message(("error", "خطا در تولید سند"))
            return
        
        # ذخیره سند
        saved_path = doc_generator.save()
        if saved_path:
            self.queue_message(("progress", 100))
            self.queue_message(("log", f"سند ذخیره شد: {os.path.basename(saved_path)}"))
        else:
            self.queue_message(("error", "خطا در ذخیره سند"))
    
    def process_text_file(self, lines, output_path, base_filename, language):
        """پردازش فایل متنی خط به خط با استفاده از API و تولید سند"""
        total_lines = len(lines)
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
                
            progress = int((i / total_lines) * 100)
            self.queue_message(("progress", progress))
            self.queue_message(("log", f"در حال پردازش خط {i} از {total_lines}"))
            
            # ارسال درخواست به API با زبان انتخاب‌شده
            api_response = self.api_client.get_content(query=line, lang=language)
            
            if not api_response.success:
                self.queue_message(("error", f"خطا در پردازش خط {i}: {api_response.error}"))
                continue
            
            # تولید سند برای هر خط
            doc_generator = DocxGenerator(
                output_path=output_path,
                filename=f"{base_filename}_part{i}"
            )
            success = doc_generator.generate_from_api_response(api_response.data)
            
            if not success:
                self.queue_message(("error", f"خطا در تولید سند برای خط {i}"))
                continue
            
            # ذخیره سند
            saved_path = doc_generator.save()
            if saved_path:
                self.queue_message(("log", f"خط {i} پردازش و ذخیره شد: {os.path.basename(saved_path)}"))
            else:
                self.queue_message(("error", f"خطا در ذخیره سند برای خط {i}"))
        
        self.queue_message(("progress", 100))
    
    def check_queue(self):
        """بررسی پیام‌های دریافتی از threadهای دیگر"""
        try:
            while True:
                msg_type, msg_content = self.message_queue.get_nowait()
                
                if msg_type == "log":
                    self.log(msg_content)
                elif msg_type == "progress":
                    self.progress_bar["value"] = msg_content
                elif msg_type == "error":
                    messagebox.showerror("خطا", msg_content)
                elif msg_type == "success":
                    messagebox.showinfo("موفقیت", msg_content)
                elif msg_type == "ui_state":
                    self.toggle_ui_state(msg_content)
                
                self.root.update_idletasks()
        except queue.Empty:
            pass
        
        self.root.after(100, self.check_queue)
    
    def queue_message(self, message):
        """ارسال پیام به صف برای پردازش در thread اصلی"""
        self.message_queue.put(message)
    
    def log(self, message):
        """ثبت پیام در بخش گزارش"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()
    
    def toggle_ui_state(self, enabled):
        """غیرفعال/فعال کردن المان‌های UI"""
        state = tk.NORMAL if enabled else tk.DISABLED
        
        for widget in [self.text_input, self.file_entry, 
                      self.path_entry, self.filename_entry,
                      self.language_combobox, self.process_btn]:
            widget.config(state=state)
    
    def get_input_data(self):
        """دریافت داده ورودی"""
        current_tab = self.notebook.index(self.notebook.select())
        
        if current_tab == 0:  # تب متن مستقیم
            return self.text_input.get("1.0", tk.END).strip()
        else:  # تب فایل
            filepath = self.file_entry.get()
            if not filepath:
                return None
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return [line.strip() for line in f if line.strip()]
            except Exception as e:
                self.queue_message(("error", f"خطا در خواندن فایل: {str(e)}"))
                return None
    
    def validate_inputs(self, input_data, output_path, filename):
        """اعتبارسنجی ورودی‌ها"""
        if not input_data:
            self.queue_message(("error", "لطفاً متن را وارد یا فایل انتخاب کنید"))
            return False
            
        if not output_path:
            self.queue_message(("error", "لطفاً مسیر ذخیره‌سازی را انتخاب کنید"))
            return False
            
        if not filename:
            self.queue_message(("error", "لطفاً نام فایل خروجی را وارد کنید"))
            return False
            
        if not self.language_var.get():
            self.queue_message(("error", "لطفاً زبان را انتخاب کنید"))
            return False
            
        return True

if __name__ == "__main__":
    root = tk.Tk()
    app = TextProcessorApp(root)
    root.mainloop()