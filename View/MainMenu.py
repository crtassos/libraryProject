import tkinter as tk
from tkinter import messagebox, simpledialog

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Library System")
        
        # Shared data
        self.books = []
        self.borrowers = []

        # Container for all frames
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.frames = {}

        # Initialize frames
        for F in (HomeScreen, BooksScreen, BorrowersScreen):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(HomeScreen)

    def show_frame(self, frame_class):
        frame = self.frames[frame_class]
        frame.tkraise()


# ---------------- HOME SCREEN ---------------- #
'''
class HomeScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        # Top bar
        top_bar = tk.Frame(self, bg="#ddd", height=50)
        top_bar.pack(fill="x")

        tk.Button(top_bar, text="Borrowers", width=15,
                  command=lambda: controller.show_frame(BorrowersScreen)).pack(side="left", padx=10, pady=10)

        tk.Button(top_bar, text="Books", width=15,
                  command=lambda: controller.show_frame(BooksScreen)).pack(side="left", padx=10, pady=10)

        # Home content
        tk.Label(self, text="Welcome to the Library System",
                 font=("Arial", 18)).pack(pady=80)
'''

class HomeScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        top = TopBar(self, controller)
        top.pack(fill="x")

        tk.Label(self, text="Welcome to the Library System",
                 font=("Arial", 20)).pack(pady=80)

# ============================================================
# TOP BAR (reusable)
# ============================================================

class TopBar(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ddd")

        tk.Button(self, text="Home", width=15,
                  command=lambda: controller.show_frame(HomeScreen)).pack(side="left", padx=10, pady=10)

        tk.Button(self, text="Borrowers", width=15,
                  command=lambda: controller.show_frame(BorrowersScreen)).pack(side="left", padx=10, pady=10)

        tk.Button(self, text="Books", width=15,
                  command=lambda: controller.show_frame(BooksScreen)).pack(side="left", padx=10, pady=10)



# ---------------- BORROWERS SCREEN (placeholder) ---------------- #

class BorrowersScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        TopBar(self, controller).pack(fill="x")

        content = tk.Frame(self)
        content.pack(pady=20)

        # Listbox
        self.listbox = tk.Listbox(content, width=40, height=10)
        self.listbox.grid(row=0, column=0, columnspan=2, pady=10)

        # Buttons
        tk.Button(content, text="Add Borrower", width=15,
                  command=self.add_borrower).grid(row=1, column=0)

        tk.Button(content, text="View Details", width=15,
                  command=self.open_borrower_details).grid(row=1, column=1)

        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        for b in self.controller.borrowers:
            self.listbox.insert(tk.END, b["name"])

    def add_borrower(self):
        name = simpledialog.askstring("Borrower", "Enter borrower name:")
        if not name:
            return

        self.controller.borrowers.append({"name": name, "borrowed": []})
        self.refresh()

    def open_borrower_details(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Select a borrower.")
            return

        index = selection[0]
        borrower = self.controller.borrowers[index]

        details_screen = self.controller.frames[BorrowerDetailsScreen]
        details_screen.set_borrower(borrower)
        self.controller.show_frame(BorrowerDetailsScreen)


# ============================================================
# BORROWER DETAILS SCREEN
# ============================================================

class BorrowerDetailsScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.borrower = None

        TopBar(self, controller).pack(fill="x")

        content = tk.Frame(self)
        content.pack(pady=20)

        self.label = tk.Label(content, text="", font=("Arial", 16))
        self.label.pack()

        self.listbox = tk.Listbox(content, width=40, height=10)
        self.listbox.pack(pady=10)

        tk.Button(content, text="Return Book", width=15,
                  command=self.return_book).pack()

    def set_borrower(self, borrower):
        self.borrower = borrower
        self.label.config(text=f"Borrower: {borrower['name']}")

        self.listbox.delete(0, tk.END)
        for book in borrower["borrowed"]:
            self.listbox.insert(tk.END, book)

    def return_book(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Select a book to return.")
            return

        index = selection[0]
        book_title = self.borrower["borrowed"][index]

        # Mark book as available
        book = next(b for b in self.controller.books if b["title"] == book_title)
        book["borrowed"] = False

        # Remove from borrower
        self.borrower["borrowed"].remove(book_title)

        messagebox.showinfo("Returned", f"Returned '{book_title}'")

        self.set_borrower(self.borrower)

# ---------------- BOOKS SCREEN ---------------- #

class BooksScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        TopBar(self, controller).pack(fill="x")

        content = tk.Frame(self)
        content.pack(pady=20)

        # Search bar
        tk.Label(content, text="Search:").grid(row=0, column=0)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.update_search)
        self.search_entry = tk.Entry(content, textvariable=self.search_var, width=40)
        self.search_entry.grid(row=0, column=1, columnspan=2)
        self.search_entry.bind("<Return>", self.search_exact)

        # Listbox
        self.listbox = tk.Listbox(content, width=50, height=10)
        self.listbox.grid(row=1, column=0, columnspan=3, pady=10)

        # Buttons
        tk.Button(content, text="Add Book", width=15, command=self.add_book).grid(row=2, column=0)
        tk.Button(content, text="Borrow Book", width=15, command=self.borrow_book).grid(row=2, column=1)
        tk.Button(content, text="Refresh", width=15, command=self.refresh_list).grid(row=2, column=2)
    # ---------------- BOOK FUNCTIONS ---------------- #

    def add_book(self):
      title = simpledialog.askstring("Add Book", "Enter book title:")
      if title:
        self.controller.books.append({"title": title, "borrowed": False})
        self.refresh_list()

    def borrow_book(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Select a book first.")
            return

        index = selection[0]
        book = self.get_filtered_books()[index]

        if book["borrowed"]:
            messagebox.showinfo("Unavailable", "This book is already borrowed.")
            return

        # Choose borrower
        borrowers = [b["name"] for b in self.controller.borrowers]
        if not borrowers:
            messagebox.showwarning("No Borrowers", "Register a borrower first.")
            return

        borrower_name = simpledialog.askstring("Borrower", "Enter borrower name:")
        if borrower_name not in borrowers:
            messagebox.showerror("Not Found", "Borrower not registered.")
            return

        # Assign book
        book["borrowed"] = True
        borrower = next(b for b in self.controller.borrowers if b["name"] == borrower_name)
        borrower["borrowed"].append(book["title"])

        messagebox.showinfo("Success", f"{borrower_name} borrowed '{book['title']}'")
        self.refresh_list()

    def refresh_list(self):
        self.update_search()

    def update_search(self, *args):
        query = self.search_var.get().lower()
        self.listbox.delete(0, tk.END)

        for book in self.get_filtered_books():
            status = " (Borrowed)" if book["borrowed"] else " (Available)"
            self.listbox.insert(tk.END, book["title"] + status)

    def get_filtered_books(self):
        query = self.search_var.get().lower()
        return [b for b in self.controller.books if query in b["title"].lower()]

    def search_exact(self, event=None):
        query = self.search_var.get().strip().lower()
        filtered = self.get_filtered_books()

        for i, book in enumerate(filtered):
            if book["title"].lower() == query:
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(i)
                self.listbox.activate(i)
                return

        messagebox.showerror("Not Found", f"No book titled '{query}'")

# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    app = App()
    app.mainloop()


