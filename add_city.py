import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from models import City
import re

class AddCityPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        #  Ensure full window background is white
        self.configure(bg="white")
        self.grid(row=0, column=0, sticky="nsew")  # Fill entire space
        self.grid_rowconfigure(0, weight=1)  # Expand vertically
        self.grid_columnconfigure(0, weight=1)  # Expand horizontally

        # Main layout container (Ensures background fills full window)
        main_frame = tk.Frame(self, bg="white")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=300, pady=139)

        #main frame
        tk.Label(main_frame, text="Add a New City", font=("Arial", 18, "bold"), bg="white", fg="black").pack(pady=20)
        
        #content frame
        content_frame = tk.Frame(main_frame, bg="white")
        content_frame.pack(fill="both", expand=True, padx=50, pady=20)  # Adjusted padding

        # Left Side - Form
        form_frame = tk.Frame(content_frame, bg="white", padx=40, pady=10)
        form_frame.pack(side="left", padx=20, pady=10)

        # Form Fields
        self.entries = {}
        fields = [("City Name:", "name_entry"), 
                  ("Morning Price:", "morning_price_entry"), 
                  ("Afternoon Price:", "afternoon_price_entry"), 
                  ("Evening Price:", "evening_price_entry")]

        for i, (label_text, var_name) in enumerate(fields):
            tk.Label(form_frame, text=label_text, font=("Arial", 13, "bold"), bg="white").grid(row=i, column=0, sticky="w", padx=10, pady=20)  
            entry = tk.Entry(form_frame, font=("Arial", 13), width=25, relief="solid", bd=1)
            entry.grid(row=i, column=1, padx=10, pady=8)
            self.entries[var_name] = entry

        # Buttons Container
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=15)

        # Add City Button
        add_city_btn = tk.Button(
            button_frame, text="Add City", font=("Arial", 14, "bold"),
            bg="#007BFF", fg="white", padx=20, pady=8, relief="flat",
            command=self.add_city
        )
        add_city_btn.grid(row=0, column=0, padx=10, pady=5)

        # Back Button
        from add_cinema import AddCinemaPage
        back_btn = tk.Button(
            button_frame, text="Back", font=("Arial", 14, "bold"),
            bg="#6c757d", fg="white", padx=20, pady=8, relief="flat",
            command=lambda: self.app.show_page(AddCinemaPage)
        )
        back_btn.grid(row=0, column=1, padx=10, pady=5)

        # ======== IMAGE ON THE RIGHT ======== #
        try:
            image_path = "img3.webp"  # Make sure the path is correct
            img = Image.open(image_path)
            img = img.resize((300, 300), Image.Resampling.LANCZOS)
            self.img_tk = ImageTk.PhotoImage(img)

            image_label = tk.Label(content_frame, image=self.img_tk, bg="white")
            image_label.pack(side="right", padx=20, pady=20)  # Align to right
        except Exception as e:
            print(f"Error loading image: {e}")

    def add_city(self):
        name = self.entries["name_entry"].get().strip()
        morning_price = self.entries["morning_price_entry"].get().strip()
        afternoon_price = self.entries["afternoon_price_entry"].get().strip()
        evening_price = self.entries["evening_price_entry"].get().strip()

        if not name or not morning_price or not afternoon_price or not evening_price:
            messagebox.showerror("Error", "Please enter all details")
            return
        
        if len(name) > 20 or len(name) < 2:
            messagebox.showerror("Error", "City name must be between 2 and 20 characters")
            return
        
        if self.app.session.query(City).filter(City.name.ilike(name)).first():
            messagebox.showerror("Error", "This city already exists!")
            return

        price_pattern = r'^\d{1,2}(\.\d{1,2})?$'
        if not all(re.match(price_pattern, price) for price in [morning_price, afternoon_price, evening_price]):
            messagebox.showerror("Error", "Invalid price format (must be between 0.00 and 99.99)")
            return

        new_city = City(name=name, morning_price=morning_price, afternoon_price=afternoon_price, evening_price=evening_price)
        self.app.session.add(new_city)
        self.app.session.commit()
        messagebox.showinfo("Success", "City added successfully!")

        from add_cinema import AddCinema
