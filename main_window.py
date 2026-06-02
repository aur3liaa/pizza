import customtkinter as ctk
from tkinter import messagebox
from database import Database
from admin_panel import AdminPanel
from validation_app import ValidationApp

class MainWindow(ctk.CTk):
    def __init__(self, user_id, role, auth_instance):
        super().__init__()
        self.user_id = user_id
        self.role = role
        self.auth = auth_instance
        self.title("Два сеньора - Пиццерия")
        self.geometry("1100x650")
        self.minsize(900, 500)
        self.db = Database()
        self.setup_ui()
        self.load_dashboard()
    
    def setup_ui(self):
        self.header_frame = ctk.CTkFrame(self, height=80, corner_radius=0)
        self.header_frame.pack(fill="x")
        self.header_frame.pack_propagate(False)
        logo_label = ctk.CTkLabel(self.header_frame, text="🍕 Пиццерия 'Два сеньора'", font=("Arial", 28, "bold"))
        logo_label.pack(side="left", padx=20, pady=15)
        role_text = "Администратор" if self.role == "admin" else "Пользователь"
        role_label = ctk.CTkLabel(self.header_frame, text=f"Роль: {role_text}", font=("Arial", 14))
        role_label.pack(side="right", padx=20)
        
        self.nav_frame = ctk.CTkFrame(self, height=45, corner_radius=0)
        self.nav_frame.pack(fill="x")
        
        self.prod_btn = ctk.CTkButton(self.nav_frame, text="🍕 Пиццы", command=self.show_products, width=120)
        self.prod_btn.pack(side="left", padx=10, pady=5)
        
        self.materials_btn = ctk.CTkButton(self.nav_frame, text="🧀 Материалы", command=self.show_materials, width=120)
        self.materials_btn.pack(side="left", padx=10, pady=5)
        
        self.customers_btn = ctk.CTkButton(self.nav_frame, text="🏢 Заказчики", command=self.show_customers, width=120)
        self.customers_btn.pack(side="left", padx=10, pady=5)
        
        if self.role == "admin":
            self.admin_btn = ctk.CTkButton(self.nav_frame, text="👑 Управление пользователями", command=self.open_admin_panel, fg_color="#c0392b")
            self.admin_btn.pack(side="left", padx=10, pady=5)
        
        self.validate_btn = ctk.CTkButton(self.nav_frame, text="🪪 Валидация паспорта", command=self.open_validation, fg_color="#e67e22")
        self.validate_btn.pack(side="right", padx=10, pady=5)
        
        self.logout_btn = ctk.CTkButton(self.nav_frame, text="Выход", command=self.logout, fg_color="gray", width=100)
        self.logout_btn.pack(side="right", padx=10, pady=5)
        
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.status_frame = ctk.CTkFrame(self, height=30, corner_radius=0)
        self.status_frame.pack(fill="x", side="bottom")
        self.status_label = ctk.CTkLabel(self.status_frame, text="Готов к работе", font=("Arial", 11))
        self.status_label.pack(side="left", padx=10, pady=5)
    
    def load_dashboard(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(self.content_frame, text="🍕 Добро пожаловать в систему управления пиццерией 'Два сеньора'", font=("Arial", 22, "bold"))
        title.pack(pady=30)
        
        info_frame = ctk.CTkFrame(self.content_frame)
        info_frame.pack(pady=30)
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM products")
            products_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM customers")
            customers_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM orders")
            orders_count = cursor.fetchone()[0]
        
        prod_card = ctk.CTkFrame(info_frame, width=220, height=140, corner_radius=15, fg_color="#c0392b")
        prod_card.pack(side="left", padx=20)
        prod_card.pack_propagate(False)
        ctk.CTkLabel(prod_card, text="🍕", font=("Arial", 48)).pack(pady=(20,0))
        ctk.CTkLabel(prod_card, text=f"{products_count}", font=("Arial", 32, "bold"), text_color="white").pack()
        ctk.CTkLabel(prod_card, text="видов пиццы", font=("Arial", 14), text_color="white").pack()
        
        cust_card = ctk.CTkFrame(info_frame, width=220, height=140, corner_radius=15, fg_color="#e67e22")
        cust_card.pack(side="left", padx=20)
        cust_card.pack_propagate(False)
        ctk.CTkLabel(cust_card, text="🏢", font=("Arial", 48)).pack(pady=(20,0))
        ctk.CTkLabel(cust_card, text=f"{customers_count}", font=("Arial", 32, "bold"), text_color="white").pack()
        ctk.CTkLabel(cust_card, text="заказчиков", font=("Arial", 14), text_color="white").pack()
        
        order_card = ctk.CTkFrame(info_frame, width=220, height=140, corner_radius=15, fg_color="#27ae60")
        order_card.pack(side="left", padx=20)
        order_card.pack_propagate(False)
        ctk.CTkLabel(order_card, text="📋", font=("Arial", 48)).pack(pady=(20,0))
        ctk.CTkLabel(order_card, text=f"{orders_count}", font=("Arial", 32, "bold"), text_color="white").pack()
        ctk.CTkLabel(order_card, text="заказов", font=("Arial", 14), text_color="white").pack()
    
    def show_products(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(self.content_frame, text="🍕 Наши пиццы", font=("Arial", 22, "bold"))
        title.pack(pady=15)
        
        products_frame = ctk.CTkScrollableFrame(self.content_frame, height=450)
        products_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, unit, price FROM products")
            products = cursor.fetchall()
            for product in products:
                item_frame = ctk.CTkFrame(products_frame, corner_radius=10, border_width=1)
                item_frame.pack(fill="x", pady=5)
                ctk.CTkLabel(item_frame, text="🍕", font=("Arial", 28)).pack(side="left", padx=15, pady=10)
                ctk.CTkLabel(item_frame, text=product[0], font=("Arial", 16, "bold"), width=400, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(item_frame, text=product[1], width=100, anchor="w").pack(side="left", padx=5)
                ctk.CTkLabel(item_frame, text=f"{product[2]} руб.", font=("Arial", 18, "bold"), width=150, anchor="w", text_color="#e67e22").pack(side="right", padx=15)
    
    def show_materials(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(self.content_frame, text="🧀 Ингредиенты и материалы", font=("Arial", 22, "bold"))
        title.pack(pady=15)
        
        materials_frame = ctk.CTkScrollableFrame(self.content_frame, height=450)
        materials_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, unit, price FROM materials")
            materials = cursor.fetchall()
            for material in materials:
                item_frame = ctk.CTkFrame(materials_frame, corner_radius=10, border_width=1)
                item_frame.pack(fill="x", pady=5)
                ctk.CTkLabel(item_frame, text="🧀", font=("Arial", 28)).pack(side="left", padx=15, pady=10)
                ctk.CTkLabel(item_frame, text=material[0], font=("Arial", 16), width=400, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(item_frame, text=material[1], width=100, anchor="w").pack(side="left", padx=5)
                ctk.CTkLabel(item_frame, text=f"{material[2]} руб.", font=("Arial", 16, "bold"), width=150, anchor="w", text_color="#e67e22").pack(side="right", padx=15)
    
    def show_customers(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        title = ctk.CTkLabel(self.content_frame, text="🏢 Наши заказчики", font=("Arial", 22, "bold"))
        title.pack(pady=15)
        
        customers_frame = ctk.CTkScrollableFrame(self.content_frame, height=450)
        customers_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, inn, phone FROM customers")
            customers = cursor.fetchall()
            if not customers:
                ctk.CTkLabel(customers_frame, text="Нет заказчиков. Загрузите файл Заказчики.json", font=("Arial", 14), text_color="gray").pack(pady=50)
                return
            for customer in customers:
                item_frame = ctk.CTkFrame(customers_frame, corner_radius=10, border_width=1)
                item_frame.pack(fill="x", pady=5)
                ctk.CTkLabel(item_frame, text="🏢", font=("Arial", 28)).pack(side="left", padx=15, pady=10)
                ctk.CTkLabel(item_frame, text=customer[0], width=100, anchor="w").pack(side="left", padx=5)
                ctk.CTkLabel(item_frame, text=customer[1], font=("Arial", 14, "bold"), width=250, anchor="w").pack(side="left", padx=5)
                ctk.CTkLabel(item_frame, text=customer[2] or "-", width=150, anchor="w").pack(side="left", padx=5)
                ctk.CTkLabel(item_frame, text=customer[3] or "-", width=120, anchor="w").pack(side="left", padx=5)
    
    def open_admin_panel(self):
        if self.role == "admin":
            admin_panel = AdminPanel(self, self.auth)
            admin_panel.grab_set()
    
    def open_validation(self):
        validation_app = ValidationApp(self)
    
    def logout(self):
        if messagebox.askyesno("Выход", "Вы уверены?"):
            self.destroy()
            import main
            new_app = main.LoginApp()
            new_app.mainloop()
