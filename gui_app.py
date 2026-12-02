import tkinter as tk
from tkinter import messagebox, ttk
import threading

# ✅ Import backend functions
from voice_based_email_for_blind import (
    choose_language,
    get_or_create_user,
    compose_mail,
    check_inbox,
    speak_text,
    listen
)

def gui_main():
    root = tk.Tk()
    root.title("Voice-Based Email Assistant")
    root.geometry("800x500")
    root.configure(bg="#1e1e2f")

    # ✅ Initialize after root
    language = tk.StringVar()
    creds = {'email': None, 'password': None}

    style = ttk.Style()
    style.theme_use("clam")

    style.configure("TButton",
                    font=("Arial", 12, "bold"),
                    padding=10,
                    relief="flat",
                    background="#2a2a40",
                    foreground="#ffffff")

    style.map("TButton", background=[("active", "#3a3a5c")])

    tk.Label(root, text="Voice-Based Email Assistant",
             font=("Arial", 22, "bold"),
             fg="#00ffc3", bg="#1e1e2f").pack(pady=20)

    loading_label = tk.Label(root, text="", font=("Arial", 12), fg="#00ffcc", bg="#1e1e2f")
    loading_label.pack(pady=10)

    button_frame = tk.Frame(root, bg="#1e1e2f")
    button_frame.pack(pady=20)

    def show_loading(text="Listening..."):
        loading_label.config(text=text)
        root.update_idletasks()

    def hide_loading():
        loading_label.config(text="")
        root.update_idletasks()

    def threaded_function(func):
        threading.Thread(target=func).start()

    def on_start():
        def task():
            try:
                show_loading("Choosing language and logging in...")
                lang = choose_language()
                email_id, password = get_or_create_user(lang)
                language.set(lang)
                creds['email'] = email_id
                creds['password'] = password
                hide_loading()
                messagebox.showinfo("Login", "Login successful")
            except Exception as e:
                hide_loading()
                messagebox.showerror("Error", f"Error: {str(e)}")
        threaded_function(task)

    def on_compose():
        if not creds['email']:
            messagebox.showwarning("Not logged in", "Please start and login first.")
            return
        threaded_function(lambda: compose_mail(language.get(), creds['email'], creds['password']))

    def on_inbox():
        if not creds['email']:
            messagebox.showwarning("Not logged in", "Please start and login first.")
            return
        threaded_function(lambda: check_inbox(language.get(), creds['email'], creds['password']))

    def on_voice_mode():
        def task():
            if not creds['email']:
                messagebox.showwarning("Not logged in", "Please start and login first.")
                return
            for _ in range(10):
                show_loading("Listening for command...")
                speak_text("What would you like to do? Say 'Compose', 'Inbox', or 'Exit'", language.get())
                option = listen(duration=5)
                hide_loading()

                if option is None:
                    speak_text("I couldn't understand. Please try again.", language.get())
                    continue
                if 'compose' in option:
                    compose_mail(language.get(), creds['email'], creds['password'])
                elif 'inbox' in option or 'check inbox' in option:
                    check_inbox(language.get(), creds['email'], creds['password'])
                elif 'exit' in option:
                    speak_text("Exiting the program. Goodbye!", language.get())
                    break
                else:
                    speak_text("Invalid option. Please say Compose, Inbox, or Exit.", language.get())
        threaded_function(task)

    def make_button(text, command):
        return ttk.Button(button_frame, text=text, command=command)

    make_button("Start (Login)", on_start).pack(pady=10, fill="x", padx=200)
    make_button("Compose Email", on_compose).pack(pady=10, fill="x", padx=200)
    make_button("Check Inbox", on_inbox).pack(pady=10, fill="x", padx=200)
    make_button("Start Voice Mode", on_voice_mode).pack(pady=10, fill="x", padx=200)
    make_button("Exit", root.quit).pack(pady=10, fill="x", padx=200)

    tk.Label(root, text="Built with ❤️ using Python",
             font=("Arial", 10),
             bg="#1e1e2f", fg="#888888").pack(side="bottom", pady=10)

    root.mainloop()

# ✅ Run the GUI
if __name__ == "__main__":
    gui_main()
