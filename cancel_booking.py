import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from models import Booking, Policy
from datetime import datetime, timedelta
from sqlalchemy import func
import os

class CancelBookingPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(bg="white", padx=230, pady=100)

        # Main container (card + image)
        main_container = tk.Frame(self, bg="white")
        main_container.pack(padx=20, pady=20, fill="both", expand=True)

        # === Left Card Frame ===
        card_frame = tk.Frame(main_container, bg="#f5f7fa", padx=30, pady=30, bd=0)
        card_frame.pack(side="left", padx=40, pady=20)
        card_frame.pack_propagate(False)
        card_frame.configure(width=400, height=400)

        # Title
        tk.Label(card_frame, text="Cancel a Booking", font=("Arial", 16, "bold"), bg="#f5f7fa", fg="#333").pack(pady=(0, 20))

        # Booking Reference
        tk.Label(card_frame, text="Booking Reference:", font=("Arial", 10), bg="#f5f7fa", fg="#333").pack(anchor="w", pady=(0, 5))
        self.reference_entry = tk.Entry(card_frame, font=("Arial", 11), relief="solid", bd=1)
        self.reference_entry.pack(fill="x", pady=(0, 15))

        # Booking Date
        tk.Label(card_frame, text="Booking Date (DD/MM/YY):", font=("Arial", 10), bg="#f5f7fa", fg="#333").pack(anchor="w", pady=(0, 5))
        self.date_entry = tk.Entry(card_frame, font=("Arial", 11), relief="solid", bd=1)
        self.date_entry.pack(fill="x", pady=(0, 20))

        # Buttons frame (Back + Cancel Booking side by side)
        button_frame = tk.Frame(card_frame, bg="#f5f7fa")
        button_frame.pack(fill="x", pady=10)

        # Import to avoid circular import error
        from main_menu import MainMenuPage

        # Back Button
        tk.Button(button_frame, text="Back", font=("Arial", 10, "bold"), bg="#1877F2", fg="white",
                  command=lambda: self.app.show_page(MainMenuPage),
                  relief="flat", padx=10, pady=8, cursor="hand2").pack(side="left", expand=True, fill="x", padx=(0, 5))

        # Cancel Booking Button
        tk.Button(button_frame, text="Cancel Booking", font=("Arial", 10, "bold"), bg="#FF3131", fg="white",
                  command=self.cancel_booking,
                  relief="flat", padx=10, pady=8, cursor="hand2").pack(side="right", expand=True, fill="x", padx=(5, 0))

        # === Right image frame ===
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side="right", padx=20, pady=20)

        try:
            image_path = os.path.join(os.path.dirname(__file__), "img9.webp")  
            image = Image.open(image_path)
            image = image.resize((500, 480))
            self.photo = ImageTk.PhotoImage(image)
            image_label = tk.Label(right_frame, image=self.photo, bg="white")
            image_label.pack(pady=10)
        except Exception as e:
            print("Image load error:", e)
            image_label = tk.Label(right_frame, text="(Image Missing)", font=("Arial", 12, "italic"), bg="white", fg="gray")
            image_label.pack(pady=10)

    def cancel_booking(self):
        reference_number = self.reference_entry.get().strip()
        date = self.date_entry.get().strip()

        if not all([reference_number, date]):
            messagebox.showerror("Error", "Please fill in all fields.")
            return

        try:
            booking_date = datetime.strptime(date, "%d/%m/%y").strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Please use DD/MM/YY.")
            return

        booking = self.app.session.query(Booking).filter(
            Booking.booking_id == reference_number,
            func.date(Booking.booking_date) == booking_date
        ).first()

        if not booking:
            messagebox.showerror("Error", "Booking not found.")
            return

        if booking.cancelled:
            messagebox.showerror("Error", "This booking has already been cancelled.")
            return

        policy = self.app.session.query(Policy).first()

        if not policy:
            messagebox.showerror("Error", "No policy found. Please contact the database administrator.")
            return

        refund_cutoff_date = booking.showing.start_time - timedelta(days=policy.min_days_for_refund)

        if datetime.now() > refund_cutoff_date:
            messagebox.showerror("Error", "The cancellation period has passed. No refund available.")
            return

        confirm = messagebox.askyesno("Confirm", "Are you sure you want to cancel this booking?")
        if not confirm:
            return

        booking.cancelled = True
        booking.refund_amount = (booking.booking_cost * policy.refund_percentage) / 100

        self.app.session.commit()

        messagebox.showinfo("Success", "Booking has been successfully cancelled.")
        from main_menu import MainMenuPage
        self.app.show_page(MainMenuPage)
