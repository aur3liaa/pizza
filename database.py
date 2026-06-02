import sqlite3
import bcrypt
import json
import os

class Database:
    def __init__(self, db_name="pizza_shop.db"):
        self.db_name = db_name
        self.init_db()
        self.import_customers_from_json()
        self.insert_sample_data()
        self.create_admin_user()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    failed_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP DEFAULT NULL,
                    blocked BOOLEAN DEFAULT 0
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS customers (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    inn TEXT,
                    address TEXT,
                    phone TEXT,
                    salesman BOOLEAN DEFAULT 0,
                    buyer BOOLEAN DEFAULT 0
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    unit TEXT DEFAULT 'шт',
                    price REAL NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS materials (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    unit TEXT DEFAULT 'кг',
                    price REAL NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS specifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    material_id INTEGER NOT NULL,
                    quantity REAL NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products(id),
                    FOREIGN KEY (material_id) REFERENCES materials(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id TEXT,
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total REAL,
                    FOREIGN KEY (customer_id) REFERENCES customers(id)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    price_at_time REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(id),
                    FOREIGN KEY (product_id) REFERENCES products(id)
                )
            ''')
            conn.commit()

    def import_customers_from_json(self):
        json_path = "Заказчики.json"
        if not os.path.exists(json_path):
            print("Файл Заказчики.json не найден")
            return
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM customers")
            if cursor.fetchone()[0] > 0:
                return
            with open(json_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip().startswith('['):
                    content = '[' + content + ']'
                customers = json.loads(content)
            for c in customers:
                cursor.execute('''
                    INSERT OR IGNORE INTO customers (id, name, inn, address, phone, salesman, buyer)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (c.get('id'), c.get('name'), c.get('inn'), c.get('address'), 
                      c.get('phone'), 1 if c.get('salesman') else 0, 1 if c.get('buyer') else 0))
            conn.commit()
            print(f"Импортировано {len(customers)} заказчиков")

    def insert_sample_data(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM products")
            if cursor.fetchone()[0] > 0:
                return
            products = [
                ("Пицца 'Пеперони' 33см", "шт", 850),
                ("Пицца 'Маргарита' 33см", "шт", 710),
                ("Пицца 'Гавайская' 30см", "шт", 420),
                ("Пицца 'Морская' 30см", "шт", 640),
            ]
            for p in products:
                cursor.execute("INSERT INTO products (name, unit, price) VALUES (?, ?, ?)", p)
            materials = [
                ("Тесто", "шт", 200), ("Сыр чеддер", "кг", 860), ("Сыр пармезан", "кг", 890),
                ("Бекон", "кг", 250), ("Куриное яйцо", "шт", 8), ("Майонез", "кг", 150),
                ("Томаты черри", "кг", 400),
            ]
            for m in materials:
                cursor.execute("INSERT INTO materials (name, unit, price) VALUES (?, ?, ?)", m)
            cursor.execute("SELECT id FROM products WHERE name LIKE '%Пеперони%'")
            product_id = cursor.fetchone()[0]
            materials_map = {}
            for name in ["Тесто", "Сыр чеддер", "Сыр пармезан", "Бекон", "Куриное яйцо", "Майонез", "Томаты черри"]:
                cursor.execute("SELECT id FROM materials WHERE name = ?", (name,))
                materials_map[name] = cursor.fetchone()[0]
            specifications = [
                (product_id, materials_map["Тесто"], 0.5), (product_id, materials_map["Сыр чеддер"], 0.15),
                (product_id, materials_map["Сыр пармезан"], 0.1), (product_id, materials_map["Бекон"], 0.2),
                (product_id, materials_map["Куриное яйцо"], 2), (product_id, materials_map["Майонез"], 0.03),
                (product_id, materials_map["Томаты черри"], 0.2),
            ]
            for spec in specifications:
                cursor.execute('''INSERT INTO specifications (product_id, material_id, quantity) VALUES (?, ?, ?)''', spec)
            conn.commit()
    
    def create_admin_user(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
            if cursor.fetchone()[0] == 0:
                hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt())
                cursor.execute('''INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')''', ("admin", hashed))
                conn.commit()
