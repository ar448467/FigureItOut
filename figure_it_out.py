import tkinter as tk
from tkinter import messagebox
import random

# --- KONFIGURACJA KOLORÓW (Styl Zap-N) ---
COLOR_BG = "#8592CD"        # Główne tło (fioletowy błękit)
COLOR_PANEL = "#9FA8DA"     # Jaśniejsze tło paneli
COLOR_BTN = "#FFFFFF"       # Białe przyciski
COLOR_BTN_ACTIVE = "#FFD700" # Złoty dla wybranej opcji
COLOR_TEXT = "#FFFFFF"

# Definicje cech możliwych do wylosowania
ATTR_SHAPES = ["Square", "Circle", "Triangle"]
ATTR_COLORS = {"Blue": "#3F51B5", "Red": "#E53935", "Yellow": "#FFEB3B"}
ATTR_PATTERNS = ["Solid", "Stripes", "Grid"]
ATTR_BORDERS = ["None", "Black", "Thick"] # Dla wyższych rund
ATTR_SIZES = ["Medium", "Small", "Big"]   # Dla wyższych rund

class FigureItOutGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Test 7 - Figure It Out")
        self.root.geometry("550x750")
        self.root.configure(bg=COLOR_BG)

        # Stan gry
        self.round = 1
        self.max_rounds = 5
        self.attempts = 0
        
        # Definicja, jakie cechy są aktywne w danej rundzie
        # Runda 1: Kształt, Kolor
        # Runda 2: + Wzór
        # Runda 3: + Obramowanie
        # Runda 4: + Rozmiar
        # Runda 5: Wszystko (lub inne wariacje)
        self.active_attributes = [] 
        
        self.target_properties = {} # Co komputer wylosował
        self.current_selection = {} # Co użytkownik wybrał

        self._setup_ui()
        self.start_round()

    def _setup_ui(self):
        # 1. Nagłówek
        self.lbl_header = tk.Label(
            self.root, text="Figure It Out", font=("Arial", 20, "bold"),
            bg=COLOR_BG, fg=COLOR_TEXT
        )
        self.lbl_header.pack(pady=(15, 5))

        self.lbl_round_info = tk.Label(
            self.root, text="Round 1", font=("Arial", 12),
            bg=COLOR_BG, fg="#E0E0E0"
        )
        self.lbl_round_info.pack(pady=(0, 10))

        # 2. Obszar Historii (Previous Guesses)
        history_frame_container = tk.Frame(self.root, bg=COLOR_PANEL, bd=2, relief="sunken")
        history_frame_container.pack(fill="x", padx=20, pady=5)
        
        lbl_hist = tk.Label(history_frame_container, text="Previous Guesses", bg=COLOR_PANEL, font=("Arial", 10, "bold"))
        lbl_hist.pack(pady=2)

        # Canvas z scrollem byłby lepszy, ale dla uproszczenia damy statyczny frame,
        # który czyścimy lub pokazujemy ostatnie 3-4 próby.
        self.history_frame = tk.Frame(history_frame_container, bg=COLOR_PANEL)
        self.history_frame.pack(fill="both", expand=True, pady=5, padx=5)

        # 3. Obszar Wyboru (Your Guess)
        self.selection_frame = tk.Frame(self.root, bg=COLOR_BG)
        self.selection_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Podgląd aktualnego wyboru
        self.preview_canvas = tk.Canvas(self.selection_frame, width=100, height=100, bg="#FFFFFF", highlightthickness=0)
        self.preview_canvas.grid(row=0, column=2, rowspan=5, padx=20)
        
        # Przycisk Submit
        self.btn_submit = tk.Button(
            self.selection_frame, text="SUBMIT GUESS", 
            bg="#66BB6A", fg="white", font=("Arial", 12, "bold"),
            command=self.submit_guess
        )
        self.btn_submit.grid(row=6, column=0, columnspan=3, pady=20, sticky="ew")

        # Kontener na dynamiczne przyciski cech
        self.selectors_container = tk.Frame(self.selection_frame, bg=COLOR_BG)
        self.selectors_container.grid(row=0, column=0, columnspan=2, sticky="nsew")

    def start_round(self):
        self.attempts = 0
        self.lbl_round_info.config(text=f"Round {self.round} / {self.max_rounds}")
        
        # Wyczyść historię
        for widget in self.history_frame.winfo_children():
            widget.destroy()

        # Określ aktywne cechy dla rundy
        self.active_attributes = ["Shape", "Color"]
        if self.round >= 2: self.active_attributes.append("Pattern")
        if self.round >= 3: self.active_attributes.append("Border")
        if self.round >= 4: self.active_attributes.append("Size")
        if self.round >= 5: pass # Runda 5 to to samo co 4 ale może trudniej (tu zostawiam max cech)

        # Losuj cel
        self.target_properties = {}
        self.target_properties["Shape"] = random.choice(ATTR_SHAPES)
        self.target_properties["Color"] = random.choice(list(ATTR_COLORS.keys()))
        if "Pattern" in self.active_attributes:
            self.target_properties["Pattern"] = random.choice(ATTR_PATTERNS)
        else:
            self.target_properties["Pattern"] = "Solid" # Default

        if "Border" in self.active_attributes:
            self.target_properties["Border"] = random.choice(ATTR_BORDERS)
        else:
            self.target_properties["Border"] = "None"

        if "Size" in self.active_attributes:
            self.target_properties["Size"] = random.choice(ATTR_SIZES)
        else:
            self.target_properties["Size"] = "Medium"

        # Ustaw domyślne wybory użytkownika
        self.current_selection = self.target_properties.copy() 
        # (Cheating? Nie, to tylko inicjalizacja struktury, zaraz zresetujemy do pierwszych wartości)
        for k in self.target_properties.keys():
             # Ustaw na pierwszą opcję z listy, żeby user musiał zmienić
            if k == "Shape": self.current_selection[k] = ATTR_SHAPES[0]
            if k == "Color": self.current_selection[k] = list(ATTR_COLORS.keys())[0]
            if k == "Pattern": self.current_selection[k] = ATTR_PATTERNS[0]
            if k == "Border": self.current_selection[k] = ATTR_BORDERS[0]
            if k == "Size": self.current_selection[k] = ATTR_SIZES[0]

        self._build_selectors()
        self.update_preview()

    def _build_selectors(self):
        """Dynamicznie tworzy rzędy przycisków w zależności od aktywnych cech."""
        for widget in self.selectors_container.winfo_children():
            widget.destroy()

        self.btn_widgets = {} # Do zarządzania stanem (kolorami)

        for idx, attr in enumerate(self.active_attributes):
            # Etykieta (np. SHAPE)
            lbl = tk.Label(self.selectors_container, text=attr.upper(), bg=COLOR_BG, fg="white", font=("Arial", 10, "bold"), width=10, anchor="e")
            lbl.grid(row=idx, column=0, padx=5, pady=8)

            # Kontener na przyciski
            btns_row = tk.Frame(self.selectors_container, bg=COLOR_BG)
            btns_row.grid(row=idx, column=1, sticky="w")

            # Pobierz opcje dla danej cechy
            options = []
            if attr == "Shape": options = ATTR_SHAPES
            elif attr == "Color": options = list(ATTR_COLORS.keys())
            elif attr == "Pattern": options = ATTR_PATTERNS
            elif attr == "Border": options = ATTR_BORDERS
            elif attr == "Size": options = ATTR_SIZES

            self.btn_widgets[attr] = {}

            for opt in options:
                # Lambda fix
                cmd = lambda a=attr, o=opt: self.select_option(a, o)
                
                btn = tk.Button(
                    btns_row, text=opt, width=8, 
                    font=("Arial", 9),
                    command=cmd
                )
                btn.pack(side="left", padx=2)
                self.btn_widgets[attr][opt] = btn
        
        self._refresh_button_styles()

    def select_option(self, attribute, option):
        self.current_selection[attribute] = option
        self._refresh_button_styles()
        self.update_preview()

    def _refresh_button_styles(self):
        """Podświetla wybrany przycisk na złoto."""
        for attr, options_dict in self.btn_widgets.items():
            current_val = self.current_selection.get(attr)
            for opt_name, btn in options_dict.items():
                if opt_name == current_val:
                    btn.config(bg=COLOR_BTN_ACTIVE, relief="sunken")
                else:
                    btn.config(bg=COLOR_BTN, relief="raised")

    def update_preview(self):
        """Rysuje figurę na głównym podglądzie."""
        self.draw_figure(self.preview_canvas, self.current_selection, 100)

    def draw_figure(self, canvas, props, size_px):
        """
        Uniwersalna funkcja rysująca figurę na zadanym Canvas.
        props: słownik cech (Shape, Color, Pattern, etc.)
        size_px: rozmiar kwadratu, w którym rysujemy
        """
        canvas.delete("all")
        
        shape = props.get("Shape", "Square")
        color_name = props.get("Color", "Blue")
        fill_color = ATTR_COLORS.get(color_name, "#3F51B5")
        pattern = props.get("Pattern", "Solid")
        border = props.get("Border", "None")
        size_mod = props.get("Size", "Medium")

        # Obsługa skalowania (Size)
        scale = 0.6
        if size_mod == "Small": scale = 0.4
        if size_mod == "Big": scale = 0.8
        
        center = size_px / 2
        radius = (size_px * scale) / 2
        
        # Współrzędne bounding box
        x1, y1 = center - radius, center - radius
        x2, y2 = center + radius, center + radius

        # Obsługa obramowania
        outline_width = 1
        outline_color = "" # Pusty string = brak (w Tkinterze) lub kolor domyślny
        if border == "None":
            outline_width = 0
            outline_color = fill_color # Żeby nie było czarnej kreski
        elif border == "Black":
            outline_width = 2
            outline_color = "black"
        elif border == "Thick":
            outline_width = 5
            outline_color = "black"

        # 1. Rysowanie kształtu (Tło)
        tag = "fig"
        if shape == "Square":
            canvas.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline=outline_color, width=outline_width, tags=tag)
        elif shape == "Circle":
            canvas.create_oval(x1, y1, x2, y2, fill=fill_color, outline=outline_color, width=outline_width, tags=tag)
        elif shape == "Triangle":
            # Trójkąt równoboczny wpisany w prostokąt
            points = [center, y1, x1, y2, x2, y2]
            canvas.create_polygon(points, fill=fill_color, outline=outline_color, width=outline_width, tags=tag)

        # 2. Rysowanie wzoru (Overlay)
        # Uwaga: W Tkinterze trudno o "maskowanie" (clip), więc rysujemy paski tylko wewnątrz bounding boxa.
        # Dla koła i trójkąta paski mogą wystawać poza obrys w prostej implementacji, 
        # ale zrobimy proste paski tylko wewnątrz regionu x1,y1,x2,y2.
        
        if pattern != "Solid":
            line_color = "black"
            # Używamy stipple (tekstury) jako prostego sposobu na wzór, 
            # bo rysowanie linii idealnie wewnątrz koła wymaga matematyki.
            # Niestety standardowe stipple w Tkinterze są ograniczone (gray12, gray50 etc.)
            
            # Alternatywa: Rysujemy linie "nad" figurą.
            if pattern == "Stripes":
                step = 10
                for i in range(int(y1), int(y2), step):
                    canvas.create_line(x1, i, x2, i, fill="#000000", width=1, stipple="gray50")
            elif pattern == "Grid":
                step = 15
                for i in range(int(x1), int(x2), step):
                    canvas.create_line(i, y1, i, y2, fill="#000000", width=1, stipple="gray50")
                for i in range(int(y1), int(y2), step):
                    canvas.create_line(x1, i, x2, i, fill="#000000", width=1, stipple="gray50")

    def submit_guess(self):
        self.attempts += 1
        
        # 1. Oblicz ile cech się zgadza
        correct_count = 0
        total_active = len(self.active_attributes)
        
        for attr in self.active_attributes:
            if self.current_selection[attr] == self.target_properties[attr]:
                correct_count += 1

        # 2. Dodaj do historii
        self.add_to_history(correct_count)

        # 3. Sprawdź wygraną
        if correct_count == total_active:
            messagebox.showinfo("SUCCESS!", f"You figured it out in {self.attempts} attempts!")
            if self.round < self.max_rounds:
                self.round += 1
                self.start_round()
            else:
                messagebox.showinfo("VICTORY", "Congratulations! You completed all 5 rounds.")
                self.root.destroy()

    def add_to_history(self, correct_count):
        # Tworzymy wiersz w historii
        row_frame = tk.Frame(self.history_frame, bg=COLOR_PANEL, pady=2)
        row_frame.pack(side="bottom", fill="x") # Najnowsze na dole

        # Miniaturka
        mini_canvas = tk.Canvas(row_frame, width=40, height=40, bg=COLOR_PANEL, highlightthickness=0)
        mini_canvas.pack(side="left", padx=10)
        self.draw_figure(mini_canvas, self.current_selection, 40)

        # Wynik tekstowy (np. "2 / 3 Right")
        total = len(self.active_attributes)
        
        # Kolor tekstu: Zielony jeśli wszystko dobrze, Czerwony jeśli 0, Żółty inacezj
        fg_color = "white"
        if correct_count == total: fg_color = "#76FF03"
        elif correct_count == 0: fg_color = "#FF5252"

        lbl_res = tk.Label(
            row_frame, text=f"Matches: {correct_count} / {total}",
            bg=COLOR_PANEL, fg=fg_color, font=("Arial", 11, "bold")
        )
        lbl_res.pack(side="left", padx=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = FigureItOutGame(root)
    root.mainloop()