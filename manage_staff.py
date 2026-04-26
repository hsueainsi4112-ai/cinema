#manage staff page

#import here
import tkinter as tk
from add_staff import AddStaffPage
from PIL import Image, ImageTk
import os

class ManageStaffPage(tk.Frame):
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
        #frontend
        tk.Label(card_frame, text="Manage Staff", font=("Arial", 16, "bold"), bg="#f5f7fa", fg="#333").pack(pady=(0, 20))

        # Buttons frame (Back + Cancel Booking side by side)
        button_frame = tk.Frame(card_frame, bg="#f5f7fa")
        button_frame.pack(fill="x", pady=10)

       
        tk.Button(button_frame, text="Add a New Staff Member", font=("Arial", 10, "bold"), bg="#FF3131", fg="white",
                  command=lambda:self.app.show_page(AddStaffPage),
                  relief="flat", padx=10, pady=8, cursor="hand2").pack(side="right", expand=True, fill="x", padx=(5, 0))

        
         #import here to avoid circular import error
        from main_menu import MainMenuPage
         # Back Button
        tk.Button(button_frame, text="Back", font=("Arial", 10, "bold"), bg="#1877F2", fg="white",
                  command=lambda: self.app.show_page(MainMenuPage),
                  relief="flat", padx=10, pady=8, cursor="hand2").pack(side="left", expand=True, fill="x", padx=(0, 5))
         # === Right image frame ===
        right_frame = tk.Frame(main_container, bg="white")
        right_frame.pack(side="right", padx=20, pady=20)
        

        try:
            image_path = os.path.join(os.path.dirname(__file__), "i10.jpg")  
            image = Image.open(image_path)
            image = image.resize((500, 480))
            self.photo = ImageTk.PhotoImage(image)
            image_label = tk.Label(right_frame, image=self.photo, bg="white")
            image_label.pack(pady=10)
        except Exception as e:
            print("Image load error:", e)
            image_label = tk.Label(right_frame, text="(Image Missing)", font=("Arial", 12, "italic"), bg="white", fg="gray")
            image_label.pack(pady=10)
