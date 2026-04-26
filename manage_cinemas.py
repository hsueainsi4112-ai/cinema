import tkinter as tk
from tkinter import Canvas, Scrollbar, Frame, Label, Button
from models import Cinema
from add_cinema import AddCinemaPage

class ManageCinemasPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        self.pack(fill="both", expand=True)  
        self.configure(bg="#F4F6F7")  

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        main_container = Frame(self, bg="white", padx=350, pady=150, width=1000)
        main_container.grid(row=0, column=0, sticky="nsew")  

        title = Label(main_container, text="🎬 Manage Cinemas", font=("Arial", 26, "bold"), 
                      bg="black", fg="white")
        title.pack(fill="x")

        list_frame = Frame(main_container, bg="white", bd=2, relief="ridge", width=900, height=300)
        list_frame.pack(pady=20, fill="both", expand=True)

        canvas = Canvas(list_frame, bg="white", width=880, height=280, highlightthickness=0)
        scrollbar = Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scroll_frame = Frame(canvas, bg="white")

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=880)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        cinemas = self.app.session.query(Cinema).all()

        if not cinemas:
            Label(scroll_frame, text="⚠️ No Cinemas Available! Add one below.", 
                  font=("Arial", 14, "italic"), bg="white", fg="red").pack(pady=20)
        else:
            for cinema in cinemas:
                if cinema.available:
                    cinema_details = f"🎦 Horizon Cinemas {cinema.city.name} {cinema.neighbourhood} | Available: ✅"
                else:
                    cinema_details = f"🎦 Horizon Cinemas {cinema.city.name} {cinema.neighbourhood} | Available: ❎"
                Label(scroll_frame, text=cinema_details, font=("Arial", 14), 
                      bg="white", fg="#333", anchor="w").pack(pady=8, padx=20, anchor="w")

        btn_frame = Frame(main_container, bg="white", pady=20)
        btn_frame.pack()

        # Add Cinema Button
        add_btn = Button(btn_frame, text="➕ Add a New Cinema", font=("Arial", 14, "bold"), 
                         bg="#1D72F3", fg="white", width=20, height=2, bd=0,
                         activebackground="#0B5ED7", activeforeground="white",
                         command=lambda: self.app.show_page(AddCinemaPage))
        add_btn.grid(row=0, column=0, padx=10, pady=10)
        self.style_button(add_btn)

        from main_menu import MainMenuPage

        back_btn = Button(btn_frame, text="⬅ Back", font=("Arial", 14, "bold"), 
                          bg="#D9534F", fg="white", width=18, height=2, bd=0,
                          activebackground="#C0392B", activeforeground="white",
                          command=lambda: self.app.show_page(MainMenuPage))
        back_btn.grid(row=0, column=1, padx=10, pady=10)
        self.style_button(back_btn)

    def style_button(self, button):
        """ Applies modern button styling with hover effects. """
        button.config(cursor="hand2", borderwidth=0, padx=5, pady=5)
        button.bind("<Enter>", lambda e: button.config(bg="#154360"))
        button.bind("<Leave>", lambda e: button.config(bg=button["activebackground"]))
