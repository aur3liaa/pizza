import customtkinter as ctk
from tkinter import messagebox
import requests
import os
from docx import Document
from utils import validate_passport

class ValidationApp(ctk.CTkToplevel):
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Валидация данных - Проверка паспорта")
        self.geometry("650x600")
        self.resizable(False, False)
        self.current_passport = None
        self.setup_ui()
    
    def setup_ui(self):
        title = ctk.CTkLabel(self, text="Проверка паспортных данных", font=("Arial", 18, "bold"))
        title.pack(pady=15)
        info_text = "Приложение получает серию и номер паспорта от эмулятора TransferSimulator\nи проводит валидацию.\nМетод API: identityCard"
        info_label = ctk.CTkLabel(self, text=info_text, font=("Arial", 11), justify="left")
        info_label.pack(pady=10)
        data_frame = ctk.CTkFrame(self, corner_radius=10, border_width=1)
        data_frame.pack(pady=20, padx=40, fill="x")
        ctk.CTkLabel(data_frame, text="Полученные данные:", font=("Arial", 14, "bold")).pack(pady=(10,0))
        self.passport_label = ctk.CTkLabel(data_frame, text="Паспорт: ---", font=("Arial", 16), text_color="#e67e22")
        self.passport_label.pack(pady=10)
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(pady=10)
        self.get_btn = ctk.CTkButton(button_frame, text="Получить данные", command=self.get_data, width=160, fg_color="#c0392b")
        self.get_btn.pack(side="left", padx=10)
        self.send_btn = ctk.CTkButton(button_frame, text="Отправить результат", command=self.send_result, width=200, state="disabled", fg_color="#27ae60")
        self.send_btn.pack(side="left", padx=10)
        result_frame = ctk.CTkFrame(self, corner_radius=10, border_width=1)
        result_frame.pack(pady=20, padx=40, fill="both", expand=True)
        ctk.CTkLabel(result_frame, text="Результат проверки:", font=("Arial", 14, "bold")).pack(pady=(10,0))
        self.result_text = ctk.CTkTextbox(result_frame, height=180, width=500)
        self.result_text.pack(pady=10, padx=10, fill="both", expand=True)
        self.status_label = ctk.CTkLabel(self, text="Нажмите 'Получить данные'", font=("Arial", 11))
        self.status_label.pack(side="bottom", pady=10)
    
    def get_data(self):
        self.status_label.configure(text="Запрос...", text_color="orange")
        self.get_btn.configure(state="disabled")
        try:
            url = "http://localhost:4444/TransferSimulator/identityCard"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.current_passport = data.get("value", "")
                self.passport_label.configure(text=f"Паспорт: {self.current_passport}")
                self.status_label.configure(text="Данные получены", text_color="green")
                self.send_btn.configure(state="normal")
            else:
                url2 = "http://prb.sylas.ru/TransferSimulator/identityCard"
                response2 = requests.get(url2, timeout=5)
                if response2.status_code == 200:
                    data = response2.json()
                    self.current_passport = data.get("value", "")
                    self.passport_label.configure(text=f"Паспорт: {self.current_passport}")
                    self.status_label.configure(text="Данные получены (запасной)", text_color="green")
                    self.send_btn.configure(state="normal")
                else:
                    messagebox.showerror("Ошибка", f"Код ошибки: {response.status_code}")
                    self.status_label.configure(text="Ошибка", text_color="red")
                    self.get_btn.configure(state="normal")
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка", "Эмулятор не запущен\nhttp://localhost:4444")
            self.status_label.configure(text="Эмулятор не запущен", text_color="red")
            self.get_btn.configure(state="normal")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            self.status_label.configure(text="Ошибка", text_color="red")
            self.get_btn.configure(state="normal")
    
    def send_result(self):
        if not self.current_passport:
            messagebox.showwarning("Внимание", "Сначала получите данные")
            return
        is_valid, messages = validate_passport(self.current_passport)
        self.result_text.delete("1.0", "end")
        if is_valid:
            self.result_text.insert("1.0", f"✅ {messages[0]}\n\n")
            self.result_text.insert("end", f"Данные: {self.current_passport}\n")
            self.result_text.insert("end", "Валидация пройдена")
            self.status_label.configure(text="Валидация пройдена", text_color="green")
        else:
            self.result_text.insert("1.0", "❌ Валидация не пройдена\n\n")
            self.result_text.insert("end", f"Данные: {self.current_passport}\n")
            self.result_text.insert("end", "Ошибки:\n")
            for msg in messages:
                self.result_text.insert("end", f"  • {msg}\n")
            self.status_label.configure(text="Валидация не пройдена", text_color="red")
        self.update_testcase_doc(is_valid, messages)
    
    def update_testcase_doc(self, is_valid, messages):
        doc_path = "ТестКейс.docx"
        if not os.path.exists(doc_path):
            doc = Document()
            doc.add_heading('Проверка паспорта', level=1)
            table = doc.add_table(rows=4, cols=3)
            table.style = 'Table Grid'
            headers = ['Действие', 'Ожидаемый результат', 'Результат']
            for i, h in enumerate(headers):
                table.cell(0, i).text = h
            table.cell(1, 0).text = 'Проверка длины (10 символов)'
            table.cell(1, 1).text = '4 серия + 6 номер = 10 цифр'
            table.cell(2, 0).text = 'Проверка формата (только цифры)'
            table.cell(2, 1).text = 'Только цифры, нет букв'
            table.cell(3, 0).text = 'Общая проверка'
            table.cell(3, 1).text = 'Все критерии выполнены'
            doc.save(doc_path)
        doc = Document(doc_path)
        if doc.tables:
            table = doc.tables[0]
            result_text = 'Успешно' if is_valid else 'Не успешно'
            table.cell(1, 2).text = result_text
            table.cell(2, 2).text = result_text
            table.cell(3, 2).text = result_text
            doc.save(doc_path)
