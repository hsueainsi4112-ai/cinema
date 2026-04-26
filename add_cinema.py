import tkinter as tk
from tkinter import ttk
from models import Policy, SeatPricing, City, Cinema, Screen, Seat
from tkinter import messagebox
from add_city import AddCityPage
from PIL import Image, ImageTk  # Import for handling images

class AddCinemaPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(bg="white")

        # Main Container (Holds Left and Right Sections)
        main_container = tk.Frame(self, bg="white")
        main_container.pack(padx=350, pady=20, fill="both", expand=True)
        
        left_frame = tk.Frame(main_container, bg="white")
        left_frame.pack(side="left", padx=20, pady=10, anchor="n")  #  anchor added
        
        # Load and Display Image
        try:
            import os
            image_path = os.path.join(os.path.dirname(__file__), "img2.webp")
            img = Image.open(image_path)
            img = img.resize((350, 350), Image.Resampling.LANCZOS)
            self.cinema_img = ImageTk.PhotoImage(img)

            image_label = tk.Label(left_frame, image=self.cinema_img, bg="white")
            image_label.image = self.cinema_img  # prevent garbage collection
            image_label.pack(pady=10)
        except Exception as e:
            print(f"Error loading image: {e}")
            image_label = tk.Label(left_frame, text="(Image Missing)", font=("Arial", 12), bg="white", fg="gray")
            image_label.pack(pady=10)

        # Right Frame (For Form)
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side="right", padx=20, pady=10)

        # Title
        tk.Label(right_frame, text="Add a New Cinema", font=("Arial", 18, "bold"), bg="white").grid(row=0, column=0, columnspan=2, pady=10)

        # Back Button
        from manage_cinemas import ManageCinemasPage
        ttk.Button(right_frame, text="⬅ Back", command=lambda: self.app.show_page(ManageCinemasPage)).grid(row=1, column=0, sticky="w", pady=10)

        # City Selection
        tk.Label(right_frame, text="City:", font=("Arial", 14), bg="white").grid(row=2, column=0, sticky="w", pady=5)
        city_options = [city.name for city in self.app.session.query(City).all()]
        self.city_dropdown = ttk.Combobox(right_frame, values=city_options, font=("Arial", 12), state="readonly")
        self.city_dropdown.grid(row=2, column=1, pady=5, padx=10, sticky="w")

        # Add New City Button
        ttk.Button(right_frame, text="➕ Add New City", command=lambda: self.app.show_page(AddCityPage)).grid(row=3, column=0, columnspan=2, pady=10)

        # Neighbourhood Entry
        tk.Label(right_frame, text="Neighbourhood:", font=("Arial", 14), bg="white").grid(row=4, column=0, sticky="w", pady=5)
        self.neighbourhood_entry = ttk.Entry(right_frame, font=("Arial", 12))
        self.neighbourhood_entry.grid(row=4, column=1, pady=5, padx=10, sticky="w")

        # Availability Status
        tk.Label(right_frame, text="Availability Status:", font=("Arial", 14), bg="white").grid(row=5, column=0, sticky="w", pady=5)
        availability_options = ["Available", "Unavailable"]
        self.availability_dropdown = ttk.Combobox(right_frame, values=availability_options, font=("Arial", 12), state="readonly")
        self.availability_dropdown.grid(row=5, column=1, pady=5, padx=10, sticky="w")

        # Screen Info Title
        tk.Label(right_frame, text="Screen Information:", font=("Arial", 14, "bold"), bg="white").grid(row=6, column=0, columnspan=2, pady=10)

        # Add Screen Button
        ttk.Button(right_frame, text="➕ Add Screen", command=self.add_screen_form).grid(row=7, column=0, columnspan=2, pady=10)

        #  Screen Form Container (dynamic screen entries go here)
        self.screen_form_container = tk.Frame(right_frame, bg="white")
        self.screen_form_container.grid(row=8, column=0, columnspan=2, pady=(0, 20), sticky="ew")

        # Submit Button stays at the bottom
        ttk.Button(right_frame, text="✅ Add Cinema", command=self.add_cinema).grid(row=9, column=0, columnspan=2, pady=20)

        # Get policy for validation
        policy = self.app.session.query(Policy).first()
        if not policy:
            messagebox.showerror("Error", "Current policy not found. Please contact the database administrator.")
            return
        else:
            self.policy = policy

        self.screen_forms = []

    def add_screen_form(self):
        if len(self.screen_forms) < self.policy.max_screens_per_cinema:
            screen_form = tk.Frame(self.screen_form_container, bg="white", relief="ridge", bd=2)
            screen_form.pack(pady=10, padx=5, fill="x")

            tk.Label(screen_form, text=f"Screen {len(self.screen_forms) + 1}", font=("Arial", 14, "bold"), bg="white").grid(row=0, columnspan=2, pady=5)

            seat_types = [seat.seat_type for seat in self.app.session.query(SeatPricing).all()]
            seat_entries = {}

            for row, seat_type in enumerate(seat_types, start=1):
                tk.Label(screen_form, text=f"{seat_type} Seats:", font=("Arial", 12), bg="white").grid(row=row, column=0, padx=5, pady=5, sticky="w")
                entry = ttk.Entry(screen_form, font=("Arial", 12), width=10)
                entry.grid(row=row, column=1, padx=5, pady=5)
                seat_entries[seat_type] = entry

            tk.Label(screen_form, text="Availability:", font=("Arial", 12), bg="white").grid(row=len(seat_types) + 1, column=0, padx=5, pady=5, sticky="w")
            availability_options = ["Available", "Unavailable"]
            availability_dropdown = ttk.Combobox(screen_form, values=availability_options, font=("Arial", 12), state="readonly")
            availability_dropdown.grid(row=len(seat_types) + 1, column=1, padx=5, pady=5)

            self.screen_forms.append({
                "seat_entries": seat_entries,
                "availability_dropdown": availability_dropdown
            })
        else:
            messagebox.showerror("Error", "The maximum number of screens per cinema has been reached.")

    def add_cinema(self):
        city = self.city_dropdown.get().strip()
        neighbourhood = self.neighbourhood_entry.get().strip()
        availability = self.availability_dropdown.get().strip()

        if not city or not neighbourhood or not availability:
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        if len(self.screen_forms) < self.policy.min_screens_per_cinema:
            messagebox.showerror("Error", f"You must add at least {self.policy.min_screens_per_cinema} screens.")
            return

        new_cinema = Cinema(
            neighbourhood=neighbourhood,
            available=(availability == "Available"),
            city=self.app.session.query(City).filter(City.name.ilike(city)).one()
        )
        self.app.session.add(new_cinema)
        self.app.session.commit()

        messagebox.showinfo("Success", "Cinema added successfully.")

        from manage_cinemas import ManageCinemasPage
        self.app.show_page(ManageCinemasPage)