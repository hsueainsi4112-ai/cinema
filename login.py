import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from models import Staff
from main_menu import MainMenuPage
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import os

ph = PasswordHasher()

class LoginPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(bg="white", padx=120, pady=50)

        # Main container
        main_container = tk.Frame(self, bg="white")
        main_container.pack(padx=20, pady=20, fill="both", expand=True)

        # Left card frame (Form)
        card_frame = tk.Frame(main_container, bg="#E6E6FA", padx=30, pady=30, bd=0)
        card_frame.pack(side="left", padx=40, pady=20, ipadx=20, ipady=20)
        card_frame.pack_propagate(False)
        card_frame.configure(width=400, height=400)

        # Welcome title
        tk.Label(card_frame, text="WELCOME", font=("Arial", 18, "bold"), bg="#E6E6FA", fg="black").pack(pady=(10, 30))

        # Username label and entry
        tk.Label(card_frame, text="Username", font=("Arial", 10, "bold"), bg="#E6E6FA", fg="black").pack(anchor="w")
        self.username_entry = tk.Entry(card_frame, font=("Arial", 11), bd=0, bg="#E6E6FA", fg="#333", insertbackground="#333")
        self.username_entry.pack(fill="x", pady=(0, 10))
        tk.Frame(card_frame, bg="black", height=1).pack(fill="x", pady=(0, 15))

        # Password label and entry
        tk.Label(card_frame, text="Password", font=("Arial", 10, "bold"), bg="#E6E6FA", fg="black").pack(anchor="w")
        self.password_entry = tk.Entry(card_frame, font=("Arial", 11), bd=0, show="*", bg="#E6E6FA", fg="#333", insertbackground="#333")
        self.password_entry.pack(fill="x", pady=(0, 10))
        tk.Frame(card_frame, bg="black", height=1).pack(fill="x", pady=(0, 15))

        
        # Submit button
        tk.Button(card_frame, text="SUBMIT", font=("Arial", 11, "bold"), command=self.login,
                  bg="#1877F2", fg="white", relief="flat", height=2).pack(fill="x", pady=5)

        # Right side image frame
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side="right", padx=20, pady=20)

        try:
            image_path = os.path.join(os.path.dirname(__file__), "img1.jpg")  # Replace with your new modern image
            image = Image.open(image_path)
            image = image.resize((800, 600))
            self.photo = ImageTk.PhotoImage(image)
            image_label = tk.Label(right_frame, image=self.photo, bg="white")
            image_label.pack(pady=10)
        except FileNotFoundError:
            image_label = tk.Label(right_frame, text="(Image Missing)", font=("Arial", 12, "italic"), bg="white", fg="gray")
            image_label.pack(pady=10)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password.")
            return

        staff_member = self.app.session.query(Staff).filter_by(email=username).first()

        if staff_member:
            try:
                if ph.verify(staff_member.password, password):
                    self.app.user = staff_member
                    self.app.show_page(MainMenuPage)
            except VerifyMismatchError:
                messagebox.showerror("Error", "Incorrect username or password.")
        else:
            messagebox.showerror("Error", "Incorrect username or password.")
