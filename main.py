import sys
import customtkinter as ctk
from tkinter import messagebox
from auth import Auth
from database import Database
from main_window import MainWindow
from captcha_puzzle import CaptchaPuzzle

class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Два сеньора - Пиццерия")
        self.geometry("450x500")
        self.resizable(False, False)

        self.auth = Auth()
        self.db = Database()
        self.global_attempts = 0
        
        self.setup_ui()

    def setup_ui(self):
        title_label = ctk.CTkLabel(
            self, 
            text="🍕 Пиццерия 'Два сеньора'", 
            font=("Arial", 26, "bold")
        )
        title_label.pack(pady=20)
        
        subtitle = ctk.CTkLabel(
            self,
            text="Система управления производством",
            font=("Arial", 12)
        )
        subtitle.pack(pady=(0,20))
        
        self.username_entry = ctk.CTkEntry(self, placeholder_text="Логин", width=280)
        self.username_entry.pack(pady=5)
        
        self.password_entry = ctk.CTkEntry(self, placeholder_text="Пароль", show="*", width=280)
        self.password_entry.pack(pady=5)
        
        self.login_btn = ctk.CTkButton(self, text="Войти", command=self.start_login_with_captcha, width=280)
        self.login_btn.pack(pady=10)
        
        self.register_btn = ctk.CTkButton(self, text="Регистрация", command=self.open_register, 
                                         fg_color="gray", width=280)
        self.register_btn.pack(pady=5)

    def start_login_with_captcha(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return
        
        self.pending_username = username
        self.pending_password = password
        
        captcha_window = CaptchaPuzzle(self, self.on_captcha_result)
        captcha_window.grab_set()
    
    def on_captcha_result(self, success):
        if success:
            self.do_login()
        else:
            self.global_attempts += 1
            if self.global_attempts >= 3:
                messagebox.showerror("Блокировка", 
                    "Вы заблокированы. Обратитесь к администратору для разблокировки.")
                self.login_btn.configure(state="disabled")
            else:
                messagebox.showerror("Ошибка", "Капча не пройдена")
    
    def do_login(self):
        success, message, user_id, role = self.auth.login(self.pending_username, self.pending_password)
        
        if success:
            messagebox.showinfo("Успех", "Вы успешно авторизовались")
            self.withdraw()
            
            try:
                app = MainWindow(user_id, role, self.auth)
                app.mainloop()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть главное окно: {str(e)}")
            finally:
                self.destroy()
        else:
            self.global_attempts += 1
            messagebox.showerror("Ошибка", message)
            
            if "заблокированы" in message.lower():
                self.login_btn.configure(state="disabled")
    
    def open_register(self):
        register_window = ctk.CTkToplevel(self)
        register_window.title("Регистрация")
        register_window.geometry("350x300")
        register_window.resizable(False, False)
        
        ctk.CTkLabel(register_window, text="Создание нового аккаунта", 
                    font=("Arial", 16, "bold")).pack(pady=15)
        
        username_entry = ctk.CTkEntry(register_window, placeholder_text="Логин", width=250)
        username_entry.pack(pady=5)
        
        password_entry = ctk.CTkEntry(register_window, placeholder_text="Пароль", 
                                      show="*", width=250)
        password_entry.pack(pady=5)
        
        confirm_entry = ctk.CTkEntry(register_window, placeholder_text="Подтверждение пароля", 
                                     show="*", width=250)
        confirm_entry.pack(pady=5)
        
        def do_register():
            username = username_entry.get()
            password = password_entry.get()
            confirm = confirm_entry.get()
            
            if not username or not password:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            
            if password != confirm:
                messagebox.showerror("Ошибка", "Пароли не совпадают")
                return
            
            success, msg = self.auth.register(username, password)
            messagebox.showinfo("Регистрация", msg)
            
            if success:
                register_window.destroy()
        
        register_btn = ctk.CTkButton(register_window, text="Зарегистрироваться", 
                                     command=do_register, width=250)
        register_btn.pack(pady=15)

if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    app = LoginApp()
    app.mainloop()
