import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import os

class CaptchaPuzzle(ctk.CTkToplevel):
    
    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.parent = parent
        self.on_success = on_success
        self.failed_attempts = 0
        
        self.title("Капча - соберите картинку")
        self.geometry("700x750")
        self.resizable(False, False)
        
        # Загружаем картинки
        self.pieces = []
        self.load_images()
        
        self.setup_ui()
        self.reset_puzzle()
    
    def load_images(self):
        for i in range(1, 5):
            # Пробуем разные варианты названий
            paths_to_try = [
                f"images/ing {i}.jpg",
                f"images/ing_{i}.jpg",
                f"images/{i}.jpg",
                f"images/ing {i}.png",
                f"images/{i}.png",
                f"images/photo{i}.jpg",
                f"images/piece_{i}.jpg"
            ]
            loaded = False
            for path in paths_to_try:
                if os.path.exists(path):
                    img = Image.open(path)
                    img = img.resize((130, 130), Image.Resampling.LANCZOS)
                    self.pieces.append(ImageTk.PhotoImage(img))
                    print(f"Загружена картинка: {path}")
                    loaded = True
                    break
            if not loaded:
                # Создаём цветную заглушку с номером
                from PIL import ImageDraw
                img = Image.new('RGB', (130, 130), color='#359A85')
                draw = ImageDraw.Draw(img)
                draw.text((55, 55), str(i), fill='white')
                self.pieces.append(ImageTk.PhotoImage(img))
                print(f"Создана заглушка для {i}")
        
        print(f"Всего загружено: {len(self.pieces)}")
    
    def setup_ui(self):
        self.main_scroll = ctk.CTkScrollableFrame(self, width=680, height=700)
        self.main_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(self.main_scroll, text="🍕 ПИЦЦЕРИЯ 'ДВА СЕНЬОРА'", font=("Arial", 18, "bold")).pack(pady=10)
        
        ctk.CTkLabel(self.main_scroll, text="Образец (как должно получиться):", font=("Arial", 14, "bold")).pack(pady=(10,5))
        
        sample_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        sample_frame.pack(pady=5)
        
        for i, piece in enumerate(self.pieces):
            row = i // 2
            col = i % 2
            label = ctk.CTkLabel(sample_frame, text="", image=piece, width=130, height=130)
            label.grid(row=row, column=col, padx=5, pady=5)
        
        ctk.CTkLabel(self.main_scroll, text="─" * 50, font=("Arial", 12)).pack(pady=10)
        
        ctk.CTkLabel(self.main_scroll, text="Соберите здесь (нажмите на фрагмент внизу, затем на клетку):", font=("Arial", 12, "bold")).pack(pady=(10,5))
        
        self.puzzle_frame = ctk.CTkFrame(self.main_scroll, width=280, height=280, fg_color="#2b2b2b", corner_radius=10)
        self.puzzle_frame.pack(pady=10)
        self.puzzle_frame.pack_propagate(False)
        
        self.puzzle_buttons = []
        for i in range(4):
            row = i // 2
            col = i % 2
            btn = ctk.CTkButton(
                self.puzzle_frame, text="❓", width=130, height=130,
                font=("Arial", 40, "bold"), fg_color="#c0392b", corner_radius=10,
                command=lambda idx=i: self.place_piece(idx)
            )
            btn.grid(row=row, column=col, padx=5, pady=5)
            self.puzzle_buttons.append(btn)
        
        ctk.CTkLabel(self.main_scroll, text="─" * 50, font=("Arial", 12)).pack(pady=10)
        
        ctk.CTkLabel(self.main_scroll, text="Доступные фрагменты (нажмите на нужный):", font=("Arial", 12, "bold")).pack(pady=(10,5))
        
        self.pieces_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        self.pieces_frame.pack(pady=10)
        
        self.available_buttons = []
        self.selected_index = None
        
        btn_frame = ctk.CTkFrame(self.main_scroll)
        btn_frame.pack(pady=15)
        
        reset_btn = ctk.CTkButton(btn_frame, text="🔄 Перемешать", command=self.reset_puzzle, width=130, height=35, fg_color="#359A85")
        reset_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="❌ Отмена", command=self.cancel, fg_color="gray", width=130, height=35)
        cancel_btn.pack(side="left", padx=10)
        
        submit_btn = ctk.CTkButton(btn_frame, text="✅ Подтвердить", command=self.check_puzzle, fg_color="#27ae60", width=150, height=35)
        submit_btn.pack(side="left", padx=10)
    
    def reset_puzzle(self):
        for btn in self.puzzle_buttons:
            btn.configure(text="❓", image="", fg_color="#c0392b")
            btn.piece_index = None
        
        for widget in self.pieces_frame.winfo_children():
            widget.destroy()
        self.available_buttons = []
        
        indices = list(range(4))
        random.shuffle(indices)
        
        for i, idx in enumerate(indices):
            btn = ctk.CTkButton(
                self.pieces_frame, text="", image=self.pieces[idx], width=130, height=130,
                fg_color="transparent", corner_radius=8,
                command=lambda piece_idx=idx: self.select_piece(piece_idx)
            )
            btn.grid(row=0, column=i, padx=8, pady=5)
            btn.piece_val = idx
            self.available_buttons.append(btn)
        
        self.selected_index = None
        for btn in self.available_buttons:
            btn.configure(border_width=0)
        
        self.title("Капча - соберите картинку")
    
    def select_piece(self, piece_idx):
        for btn in self.available_buttons:
            btn.configure(border_width=0)
        for btn in self.available_buttons:
            if btn.piece_val == piece_idx:
                btn.configure(border_width=3, border_color="#f1c40f")
                self.selected_index = piece_idx
                break
        self.title("✅ Фрагмент выбран! Нажмите на клетку в сетке")
    
    def place_piece(self, puzzle_idx):
        if self.selected_index is None:
            messagebox.showinfo("Подсказка", "Сначала нажмите на фрагмент внизу")
            return
        if self.puzzle_buttons[puzzle_idx].piece_index is not None:
            messagebox.showwarning("Внимание", "Эта клетка уже занята")
            return
        selected_btn = None
        for btn in self.available_buttons:
            if btn.piece_val == self.selected_index:
                selected_btn = btn
                break
        if selected_btn is None:
            return
        self.puzzle_buttons[puzzle_idx].configure(image=self.pieces[self.selected_index], text="", fg_color="transparent")
        self.puzzle_buttons[puzzle_idx].piece_index = self.selected_index
        selected_btn.destroy()
        self.available_buttons.remove(selected_btn)
        for i, btn in enumerate(self.available_buttons):
            btn.grid(row=0, column=i, padx=8, pady=5)
        self.selected_index = None
        self.title("Капча - соберите картинку")
        for btn in self.available_buttons:
            btn.configure(border_width=0)
    
    def check_puzzle(self):
        for i, btn in enumerate(self.puzzle_buttons):
            if btn.piece_index is None:
                self.failed_attempts += 1
                remaining = 3 - self.failed_attempts
                if self.failed_attempts >= 3:
                    messagebox.showerror("Ошибка", "❌ Вы 3 раза неверно собрали пазл.\nДоступ заблокирован.")
                    self.on_success(False)
                    self.destroy()
                else:
                    messagebox.showerror("Ошибка", f"Заполните все 4 клетки!\nОсталось попыток: {remaining}")
                return
        for i, btn in enumerate(self.puzzle_buttons):
            if btn.piece_index != i:
                self.failed_attempts += 1
                remaining = 3 - self.failed_attempts
                if self.failed_attempts >= 3:
                    messagebox.showerror("Ошибка", "❌ Вы 3 раза неверно собрали пазл.\nДоступ заблокирован.")
                    self.on_success(False)
                    self.destroy()
                else:
                    messagebox.showerror("Ошибка", f"Пазл собран неверно!\nПорядок: 1-2 вверху, 3-4 внизу\nОсталось попыток: {remaining}")
                return
        messagebox.showinfo("Успех", "✅ Пазл собран верно!")
        self.on_success(True)
        self.destroy()
    
    def cancel(self):
        self.destroy()
        self.on_success(False)
