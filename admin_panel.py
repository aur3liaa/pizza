import customtkinter as ctk
from tkinter import messagebox

class AdminPanel(ctk.CTkToplevel):
    def __init__(self, parent, auth_instance):
        super().__init__(parent)
        self.auth = auth_instance
        self.title("Панель администратора")
        self.geometry("750x550")
        self.resizable(False, False)
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        title = ctk.CTkLabel(self, text="👑 Панель администратора", font=("Arial", 20, "bold"))
        title.pack(pady=15)
        add_btn = ctk.CTkButton(self, text="➕ Добавить пользователя", command=self.add_user, fg_color="#c0392b", width=250)
        add_btn.pack(pady=10)
        users_frame = ctk.CTkFrame(self)
        users_frame.pack(fill="both", expand=True, padx=20, pady=10)
        headers_frame = ctk.CTkFrame(users_frame)
        headers_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(headers_frame, text="ID", font=("Arial", 13, "bold"), width=50).pack(side="left", padx=5)
        ctk.CTkLabel(headers_frame, text="Логин", font=("Arial", 13, "bold"), width=180).pack(side="left", padx=5)
        ctk.CTkLabel(headers_frame, text="Роль", font=("Arial", 13, "bold"), width=100).pack(side="left", padx=5)
        ctk.CTkLabel(headers_frame, text="Статус", font=("Arial", 13, "bold"), width=100).pack(side="left", padx=5)
        ctk.CTkLabel(headers_frame, text="Действия", font=("Arial", 13, "bold"), width=180).pack(side="left", padx=5)
        self.users_list = ctk.CTkScrollableFrame(users_frame, height=380)
        self.users_list.pack(fill="both", expand=True)
    
    def load_users(self):
        for widget in self.users_list.winfo_children():
            widget.destroy()
        users = self.auth.get_all_users()
        for user in users:
            user_id, username, role, blocked = user
            row_frame = ctk.CTkFrame(self.users_list)
            row_frame.pack(fill="x", pady=2)
            ctk.CTkLabel(row_frame, text=str(user_id), width=50).pack(side="left", padx=5)
            ctk.CTkLabel(row_frame, text=username, width=180, anchor="w").pack(side="left", padx=5)
            ctk.CTkLabel(row_frame, text=role, width=100).pack(side="left", padx=5)
            status_text = "Заблокирован" if blocked else "Активен"
            status_color = "red" if blocked else "green"
            ctk.CTkLabel(row_frame, text=status_text, width=100, text_color=status_color).pack(side="left", padx=5)
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            actions_frame.pack(side="left", padx=5)
            if blocked:
                unblock_btn = ctk.CTkButton(actions_frame, text="Разблокировать", width=120, fg_color="#27ae60", command=lambda uid=user_id: self.unblock_user(uid))
                unblock_btn.pack(side="left", padx=2)
            edit_btn = ctk.CTkButton(actions_frame, text="Редактировать", width=120, fg_color="#e67e22", command=lambda uid=user_id, uname=username, urole=role: self.edit_user(uid, uname, urole))
            edit_btn.pack(side="left", padx=2)
    
    def add_user(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Добавление пользователя")
        dialog.geometry("380x400")
        dialog.resizable(False, False)
        ctk.CTkLabel(dialog, text="Новый пользователь", font=("Arial", 18, "bold")).pack(pady=15)
        username_entry = ctk.CTkEntry(dialog, placeholder_text="Логин", width=280)
        username_entry.pack(pady=5)
        password_entry = ctk.CTkEntry(dialog, placeholder_text="Пароль", show="*", width=280)
        password_entry.pack(pady=5)
        confirm_entry = ctk.CTkEntry(dialog, placeholder_text="Подтверждение пароля", show="*", width=280)
        confirm_entry.pack(pady=5)
        role_var = ctk.StringVar(value="user")
        role_frame = ctk.CTkFrame(dialog)
        role_frame.pack(pady=15)
        ctk.CTkLabel(role_frame, text="Роль:", font=("Arial", 13)).pack(side="left", padx=10)
        ctk.CTkRadioButton(role_frame, text="Пользователь", variable=role_var, value="user").pack(side="left", padx=10)
        ctk.CTkRadioButton(role_frame, text="Администратор", variable=role_var, value="admin").pack(side="left", padx=10)
        def do_add():
            username = username_entry.get()
            password = password_entry.get()
            confirm = confirm_entry.get()
            role = role_var.get()
            if not username or not password:
                messagebox.showerror("Ошибка", "Заполните все поля")
                return
            if password != confirm:
                messagebox.showerror("Ошибка", "Пароли не совпадают")
                return
            success, msg = self.auth.add_user(username, password, role)
            messagebox.showinfo("Результат", msg)
            if success:
                dialog.destroy()
                self.load_users()
        add_btn = ctk.CTkButton(dialog, text="Создать", command=do_add, width=200, fg_color="#27ae60")
        add_btn.pack(pady=15)
    
    def edit_user(self, user_id, username, role):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Редактирование пользователя")
        dialog.geometry("380x350")
        dialog.resizable(False, False)
        ctk.CTkLabel(dialog, text=f"Редактирование: {username}", font=("Arial", 18, "bold")).pack(pady=15)
        username_entry = ctk.CTkEntry(dialog, placeholder_text="Логин", width=280)
        username_entry.insert(0, username)
        username_entry.pack(pady=5)
        role_var = ctk.StringVar(value=role)
        role_frame = ctk.CTkFrame(dialog)
        role_frame.pack(pady=15)
        ctk.CTkLabel(role_frame, text="Роль:", font=("Arial", 13)).pack(side="left", padx=10)
        ctk.CTkRadioButton(role_frame, text="Пользователь", variable=role_var, value="user").pack(side="left", padx=10)
        ctk.CTkRadioButton(role_frame, text="Администратор", variable=role_var, value="admin").pack(side="left", padx=10)
        def do_update():
            new_username = username_entry.get()
            new_role = role_var.get()
            if not new_username:
                messagebox.showerror("Ошибка", "Логин не может быть пустым")
                return
            users = self.auth.get_all_users()
            blocked = False
            for u in users:
                if u[0] == user_id:
                    blocked = u[3]
                    break
            self.auth.update_user(user_id, new_username, new_role, blocked)
            messagebox.showinfo("Успех", "Данные пользователя обновлены")
            dialog.destroy()
            self.load_users()
        save_btn = ctk.CTkButton(dialog, text="Сохранить", command=do_update, width=200, fg_color="#27ae60")
        save_btn.pack(pady=15)
    
    def unblock_user(self, user_id):
        self.auth.unblock_user(user_id)
        messagebox.showinfo("Успех", "Пользователь разблокирован")
        self.load_users()
