#payment page

#import here
import tkinter as tk
from tkinter import messagebox
from utils import is_valid_name, is_valid_email, is_valid_phone, is_valid_card, get_available_seats
from datetime import datetime
from models import Booking, BookingSeat
from PIL import Image, ImageTk

import re

def is_valid_phone(phone):
    """
    Validates a phone number based on the following criteria:
    - Length: 8 to 15 characters
    - Format: Digits, spaces, hyphens, and optional '+' for country code
    """
    # Define the regular expression pattern for a valid phone number
    pattern = re.compile(r'^\+?[0-9\s\-]{8,15}$')
    
    # Check if the phone number matches the pattern
    if pattern.match(phone):
        return True  # Valid phone number
    else:
        return False  # Invalid phone number

class PaymentPage(tk.Frame):
    def __init__(self, parent, app, showing_obj, ticket_type, total_price, ticket_count):
        super().__init__(parent)
        self.app = app
        self.showing_obj = showing_obj
        self.ticket_type = ticket_type
        self.total_price = total_price
        self.ticket_count = ticket_count
        self.configure(bg="white", padx=280, pady=70)
        
           # Open the image and resize it
        image = Image.open("img13.jpg")
        image = image.resize((600, 500))

# Convert image to Tkinter-compatible format
        self.photo = ImageTk.PhotoImage(image)

# Create a label with the image
        image_label = tk.Label(self, image=self.photo,bg="white")

# Use .pack() to place the image on the right side
        image_label.pack(side="right",anchor="ne", padx=70, pady=30)
        
         # Create a frame to hold the text section (background color for text area)
        text_frame = tk.Frame(self, bg="white")  # Background color for the text section
        text_frame.place( x=0,y=0,relwidth=0.25, relheight=1)  # Fill the entire area


        #frontend
        tk.Label(self, text="Payment",bg="white",font=("Arial", 30, "bold")).pack(pady=30)

       
        #payment form
        tk.Label(self, text="Full Name:",bg="white", font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.name_entry = tk.Entry(self, font=("Arial", 14),relief="solid", bd=1)
        self.name_entry.pack(padx=10,pady=5)

        tk.Label(self, text="Email Address:",bg="white", font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.email_entry = tk.Entry(self, font=("Arial", 14),relief="solid", bd=1)
        self.email_entry.pack(padx=10,pady=5)

        tk.Label(self, text="Phone Number:",bg="white", font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.phone_entry = tk.Entry(self, font=("Arial", 14),relief="solid", bd=1)
        self.phone_entry.pack(padx=10,pady=5)

        tk.Label(self, text="Card Number:",bg="white", font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.card_entry = tk.Entry(self, font=("Arial", 14),relief="solid", bd=1)
        self.card_entry.pack(padx=10,pady=5)

        tk.Label(self, text="Expiry Date (MM/YY):",bg="white", font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.expiry_entry = tk.Entry(self, font=("Arial", 14),relief="solid", bd=1)
        self.expiry_entry.pack(padx=10,pady=5)

        tk.Label(self, text="CVV:", bg="white",font=("Arial", 14)).pack(fill="x",anchor="w",padx=10,pady=10)
        self.cvv_entry = tk.Entry(self, font=("Arial", 14), show="*",relief="solid", bd=1)
        self.cvv_entry.pack(padx=10,pady=5)

        tk.Button(self, text="Book Now", font=("Arial", 14), command=self.book).pack(side="left",padx=10,pady=10)
        
         #import here to avoid circular import error
        from book_tickets import BookTicketsPage
        tk.Button(self, text="Back", font=("Arial", 14), command=lambda: self.app.show_page(BookTicketsPage)).pack(side="left",padx=10,pady=10)


    def book(self):
        #get form values
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        #sensitive - don't strip
        card_number = self.card_entry.get()
        expiry = self.expiry_entry.get()
        cvv = self.cvv_entry.get()

        #check if any of the details are missing
        if not all([name, email, phone, card_number, expiry, cvv]):
            messagebox.showerror("Error", "Please fill in all fields.")
            return
        
        #validation
        #name validation
        name_error = is_valid_name("Customer", name) #see utils.py
        if name_error:
            messagebox.showerror("Error", name_error)
            return

        #email validation
        email_error = is_valid_email(email, self.app.session) #see utils.py
        if email_error:
            messagebox.showerror("Error", email_error)
            return
        
        #phone validation
        phone_error = is_valid_phone(phone)
        if not phone_error:
            messagebox.showerror("Error", 'Please enter a valid phone number.')
            return
        
        #card validation
        card_error = is_valid_card(card_number, expiry, cvv)
        if card_error:
            messagebox.showerror("Error", card_error)
            return
        
        #if all checks pass make booking

        #values passed in through book tickets
        showing_id = self.showing_obj.showing_id
        booking_cost = self.total_price

        #create a new booking
        new_booking = Booking(
            customer_name=name,
            customer_email=email,
            customer_phone=phone,
            booking_date=datetime.now(),
            booking_cost=booking_cost,
            cancelled=False,
            showing_id=showing_id,
            staff_id=self.app.user.staff_id
        )

        #add booking to the session
        session = self.app.session
        session.add(new_booking)
        session.flush()  #flush to get booking_id

        #get available seats
        available_seats = get_available_seats(self.app.session, self.showing_obj, self.ticket_type)

        #add related BookingSeat entries
        for seat in available_seats[:self.ticket_count]: #select the first ticket_count available seats
            booking_seat = BookingSeat(
                booking_id=new_booking.booking_id,
                seat_id=seat.seat_id
            )
            session.add(booking_seat)
        
        #commit changes
        session.commit()
        
        #success message
        messagebox.showinfo("Success", "Booking completed successfully!")
        
        #go to receipt page
        from receipt import ReceiptPage
        self.app.show_page(ReceiptPage, booking=new_booking)
