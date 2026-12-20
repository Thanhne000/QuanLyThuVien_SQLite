import sqlite3
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phần Mềm Quản Lý Thư Viện - Nhóm 05 | Nguyễn Tiến Thành")

        # Mở toàn màn hình (Maximized)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.attributes("-zoomed", True)
        self.root.minsize(1024, 650)

        # Bảng màu Trà Sữa ấm áp (Milk Tea Palette)
        self.BG_MILK_TEA = "#F3E5D8"      # Nền trà sữa nhạt
        self.BG_CARD = "#FAF3EB"          # Nền khung nhập liệu kem sữa
        self.BG_HEADER = "#8D6E63"        # Nâu trân châu đậm
        self.TEXT_DARK = "#4E342E"        # Chữ nâu đậm
        self.BTN_GREEN = "#2E7D32"        # Xanh lá (Thêm / Mượn / Xuất Excel)
        self.BTN_BLUE = "#1565C0"         # Xanh dương (Cập nhật / Tìm / Trả sách)
        self.BTN_RED = "#C62828"          # Đỏ (Xóa)
        self.BTN_BROWN = "#6D4C41"        # Nâu đậm (Làm mới / Xóa trắng)

        self.root.configure(bg=self.BG_MILK_TEA)
        self.conn = sqlite3.connect("library.db")
        self.create_tables()
        self.seed_sample_data()
        self.setup_styles()
        self.setup_ui()
        self.refresh_all()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TNotebook", background=self.BG_MILK_TEA, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background="#D7CCC8",
                        foreground=self.TEXT_DARK,
                        font=("Segoe UI", 11, "bold"),
                        padding=[18, 8])
        style.map("TNotebook.Tab",
                  background=[("selected", self.BG_HEADER)],
                  foreground=[("selected", "#FFFFFF")])

        style.configure("MilkTea.TFrame", background=self.BG_MILK_TEA)
        style.configure("Card.TLabelframe",
                        background=self.BG_CARD,
                        bordercolor="#BCAAA4",
                        relief="solid")
        style.configure("Card.TLabelframe.Label",
                        background=self.BG_CARD,
                        foreground=self.TEXT_DARK,
                        font=("Segoe UI", 11, "bold"))
        style.configure("Card.TLabel",
                        background=self.BG_CARD,
                        foreground=self.TEXT_DARK,
                        font=("Segoe UI", 10))
        style.configure("MilkTea.TLabel",
                        background=self.BG_MILK_TEA,
                        foreground=self.TEXT_DARK,
                        font=("Segoe UI", 10, "bold"))

        style.configure("Treeview",
                        background="#FFFDFB",
                        foreground=self.TEXT_DARK,
                        fieldbackground="#FFFDFB",
                        rowheight=30,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background=self.BG_HEADER,
                        foreground="#FFFFFF",
                        font=("Segoe UI", 10, "bold"),
                        relief="flat")
        style.map("Treeview.Heading", background=[("active", "#6D4C41")])
        style.map("Treeview", background=[("selected", "#D7CCC8")], foreground=[("selected", "#3E2723")])

    def make_button(self, parent, text, bg_color, command, width=None):
        btn = tk.Button(
            parent,
            text=text,
            bg=bg_color,
            fg="#FFFFFF",
            activebackground="#3E2723",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=6,
            command=command
        )
        if width:
            btn.configure(width=width)
        return btn

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                category TEXT,
                quantity INTEGER DEFAULT 1
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS readers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS borrows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reader_id TEXT NOT NULL,
                book_id TEXT NOT NULL,
                borrow_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT DEFAULT 'Đang mượn',
                FOREIGN KEY(reader_id) REFERENCES readers(id),
                FOREIGN KEY(book_id) REFERENCES books(id)
            )
        """)
        self.conn.commit()

    def seed_sample_data(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM books")
        if cur.fetchone()[0] == 0:
            sample_books = [
                ("S001", "Lập Trình Python Cơ Bản & Nâng Cao", "Nguyễn Văn An", "Công nghệ thông tin", 10),
                ("S002", "Cấu Trúc Dữ Liệu Và Giải Thuật", "Trần Minh Tuấn", "Công nghệ thông tin", 7),
                ("S003", "Nhập Môn Trí Tuệ Nhân Tạo", "Lê Hoàng Nam", "Trí tuệ nhân tạo", 5),
                ("S004", "Đắc Nhân Tâm", "Dale Carnegie", "Kỹ năng sống", 12),
                ("S005", "Nhà Giả Kim", "Paulo Coelho", "Văn học", 8)
            ]
            cur.executemany("INSERT INTO books VALUES (?, ?, ?, ?, ?)", sample_books)

        cur.execute("SELECT COUNT(*) FROM readers")
        if cur.fetchone()[0] == 0:
            sample_readers = [
                ("DG001", "Nguyễn Tiến Thành", "0987654321", "thanhnt.b26dctn156@stu.ptit.edu.vn"),
                ("DG002", "Trần Thị Thu Hà", "0912345678", "hattt@gmail.com"),
                ("DG003", "Lê Văn Hoàng", "0905112233", "hoanglv@gmail.com")
            ]
            cur.executemany("INSERT INTO readers VALUES (?, ?, ?, ?)", sample_readers)
        self.conn.commit()

    def setup_ui(self):
        # Banner tiêu đề
        banner = tk.Frame(self.root, bg=self.BG_HEADER, pady=12)
        banner.pack(fill=tk.X)
        tk.Label(
            banner,
            text="HỆ THỐNG QUẢN LÝ THƯ VIỆN - NHÓM 05",
            bg=self.BG_HEADER,
            fg="#FFF8E1",
            font=("Segoe UI", 16, "bold")
        ).pack()
        tk.Label(
            banner,
            text="Sinh viên thực hiện: Nguyễn Tiến Thành - MSV: B26DCTN156 - Lớp: T26CQHT01-B",
            bg=self.BG_HEADER,
            fg="#EFEBE9",
            font=("Segoe UI", 10)
        ).pack()

        # 4 Thẻ thống kê nhanh (Dashboard Cards)
        self.stats_frame = tk.Frame(self.root, bg=self.BG_MILK_TEA)
        self.stats_frame.pack(fill=tk.X, padx=16, pady=(10, 4))

        self.lbl_stat_books = self.create_stat_card(self.stats_frame, "TỔNG SỐ SÁCH TRONG KHO", "0", "#6D4C41")
        self.lbl_stat_readers = self.create_stat_card(self.stats_frame, "TỔNG SỐ ĐỘC GIẢ", "0", "#1565C0")
        self.lbl_stat_borrowing = self.create_stat_card(self.stats_frame, "SÁCH ĐANG CHO MƯỢN", "0", "#2E7D32")
        self.lbl_stat_overdue = self.create_stat_card(self.stats_frame, "PHIẾU QUÁ HẠN TRẢ", "0", "#C62828")

        # Các Tab chức năng
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)

        self.tab_books = ttk.Frame(notebook, style="MilkTea.TFrame")
        notebook.add(self.tab_books, text="  Quản Lý Sách  ")
        self.build_books_tab()

        self.tab_readers = ttk.Frame(notebook, style="MilkTea.TFrame")
        notebook.add(self.tab_readers, text="  Quản Lý Độc Giả  ")
        self.build_readers_tab()

        self.tab_borrows = ttk.Frame(notebook, style="MilkTea.TFrame")
        notebook.add(self.tab_borrows, text="  Mượn / Trả Sách  ")
        self.build_borrows_tab()

        # Thanh trạng thái dưới cùng (Footer)
        footer = tk.Frame(self.root, bg="#D7CCC8", pady=4)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        self.lbl_clock = tk.Label(footer, text="", bg="#D7CCC8", fg=self.TEXT_DARK, font=("Segoe UI", 9, "bold"))
        self.lbl_clock.pack(side=tk.RIGHT, padx=16)
        tk.Label(footer, text="Trạng thái: Đã kết nối CSDL SQLite (library.db)", bg="#D7CCC8", fg=self.TEXT_DARK, font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=16)
        self.update_clock()

    def create_stat_card(self, parent, title, value, accent_color):
        card = tk.Frame(parent, bg=self.BG_CARD, highlightbackground="#BCAAA4", highlightthickness=1, padx=15, pady=8)
        card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        tk.Label(card, text=title, bg=self.BG_CARD, fg="#6D4C41", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)
        lbl_val = tk.Label(card, text=value, bg=self.BG_CARD, fg=accent_color, font=("Segoe UI", 18, "bold"))
        lbl_val.pack(anchor=tk.W)
        return lbl_val

    def update_clock(self):
        now_str = datetime.now().strftime("Thời gian hệ thống: %d/%m/%Y - %H:%M:%S")
        self.lbl_clock.config(text=now_str)
        self.root.after(1000, self.update_clock)

    def update_stats(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COALESCE(SUM(quantity), 0) FROM books")
        total_books = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM readers")
        total_readers = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM borrows WHERE status='Đang mượn'")
        total_borrowing = cur.fetchone()[0]

        today_str = datetime.now().strftime("%Y-%m-%d")
        cur.execute("SELECT COUNT(*) FROM borrows WHERE status='Đang mượn' AND due_date < ?", (today_str,))
        total_overdue = cur.fetchone()[0]

        self.lbl_stat_books.config(text=f"{total_books} cuốn")
        self.lbl_stat_readers.config(text=f"{total_readers} thẻ")
        self.lbl_stat_borrowing.config(text=f"{total_borrowing} phiếu")
        self.lbl_stat_overdue.config(text=f"{total_overdue} phiếu")

    def refresh_all(self):
        self.load_books()
        self.load_readers()
        self.load_borrows()
        self.update_stats()
        self.update_borrow_combos()

    # ---------------- TAB 1: QUẢN LÝ SÁCH ----------------
    def build_books_tab(self):
        frame_form = ttk.LabelFrame(self.tab_books, text="Thông tin sách", padding=12, style="Card.TLabelframe")
        frame_form.pack(fill=tk.X, padx=10, pady=8)

        ttk.Label(frame_form, text="Mã sách:", style="Card.TLabel").grid(row=0, column=0, padx=6, pady=6, sticky=tk.W)
        self.ent_book_id = ttk.Entry(frame_form, width=22, font=("Segoe UI", 10))
        self.ent_book_id.grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(frame_form, text="Tên sách:", style="Card.TLabel").grid(row=0, column=2, padx=12, pady=6, sticky=tk.W)
        self.ent_book_title = ttk.Entry(frame_form, width=38, font=("Segoe UI", 10))
        self.ent_book_title.grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame_form, text="Tác giả:", style="Card.TLabel").grid(row=1, column=0, padx=6, pady=6, sticky=tk.W)
        self.ent_book_author = ttk.Entry(frame_form, width=22, font=("Segoe UI", 10))
        self.ent_book_author.grid(row=1, column=1, padx=6, pady=6)

        ttk.Label(frame_form, text="Thể loại:", style="Card.TLabel").grid(row=1, column=2, padx=12, pady=6, sticky=tk.W)
        self.ent_book_cat = ttk.Combobox(
            frame_form,
            values=["Công nghệ thông tin", "Trí tuệ nhân tạo", "Kinh tế - Quản trị", "Văn học", "Kỹ năng sống", "Ngoại ngữ"],
            width=24,
            font=("Segoe UI", 10)
        )
        self.ent_book_cat.grid(row=1, column=3, padx=6, pady=6, sticky=tk.W)

        ttk.Label(frame_form, text="Số lượng:", style="Card.TLabel").grid(row=1, column=4, padx=12, pady=6, sticky=tk.W)
        self.ent_book_qty = ttk.Entry(frame_form, width=12, font=("Segoe UI", 10))
        self.ent_book_qty.grid(row=1, column=5, padx=6, pady=6)

        frame_btn = ttk.Frame(self.tab_books, style="MilkTea.TFrame")
        frame_btn.pack(fill=tk.X, padx=10, pady=6)

        self.make_button(frame_btn, "Thêm Sách", self.BTN_GREEN, self.add_book).pack(side=tk.LEFT, padx=4)
        self.make_button(frame_btn, "Cập Nhật", self.BTN_BLUE, self.update_book).pack(side=tk.LEFT, padx=4)
        self.make_button(frame_btn, "Xóa Sách", self.BTN_RED, self.delete_book).pack(side=tk.LEFT, padx=4)
        self.make_button(frame_btn, "Xóa Trắng Ô", self.BTN_BROWN, self.clear_book_form).pack(side=tk.LEFT, padx=4)
        self.make_button(frame_btn, "Xuất CSV / Excel", self.BTN_GREEN, self.export_books_csv).pack(side=tk.LEFT, padx=4)

        ttk.Label(frame_btn, text="Tìm nhanh:", style="MilkTea.TLabel").pack(side=tk.LEFT, padx=(20, 5))
        self.ent_search_book = ttk.Entry(frame_btn, width=25, font=("Segoe UI", 10))
        self.ent_search_book.pack(side=tk.LEFT, padx=4)
        self.ent_search_book.bind("<KeyRelease>", lambda e: self.search_books())
        self.make_button(frame_btn, "Làm mới", self.BTN_BROWN, self.reset_book_search).pack(side=tk.LEFT, padx=4)

        cols = ("Mã sách", "Tên sách", "Tác giả", "Thể loại", "Số lượng")
        self.tree_books = ttk.Treeview(self.tab_books, columns=cols, show="headings")
        for col in cols:
            self.tree_books.heading(col, text=col)
            self.tree_books.column(col, width=180)
        self.tree_books.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.tree_books.bind("<<TreeviewSelect>>", self.on_select_book)

    def clear_book_form(self):
        self.ent_book_id.delete(0, tk.END)
        self.ent_book_title.delete(0, tk.END)
        self.ent_book_author.delete(0, tk.END)
        self.ent_book_cat.set("")
        self.ent_book_qty.delete(0, tk.END)
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM books")
        next_num = cur.fetchone()[0] + 1
        self.ent_book_id.insert(0, f"S{next_num:03d}")

    def reset_book_search(self):
        self.ent_search_book.delete(0, tk.END)
        self.refresh_all()

    def load_books(self):
        for row in self.tree_books.get_children():
            self.tree_books.delete(row)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM books")
        for r in cur.fetchall():
            self.tree_books.insert("", tk.END, values=r)

    def search_books(self):
        kw = f"%{self.ent_search_book.get().strip()}%"
        for row in self.tree_books.get_children():
            self.tree_books.delete(row)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM books WHERE id LIKE ? OR title LIKE ? OR author LIKE ? OR category LIKE ?", (kw, kw, kw, kw))
        for r in cur.fetchall():
            self.tree_books.insert("", tk.END, values=r)

    def add_book(self):
        bid = self.ent_book_id.get().strip()
        title = self.ent_book_title.get().strip()
        author = self.ent_book_author.get().strip()
        cat = self.ent_book_cat.get().strip()
        try:
            qty = int(self.ent_book_qty.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Số lượng phải là số nguyên!")
            return
        if not bid or not title or not author:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã sách, Tên sách và Tác giả!")
            return
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO books VALUES (?, ?, ?, ?, ?)", (bid, title, author, cat, qty))
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Thành công", "Đã thêm sách mới!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Lỗi", "Mã sách đã tồn tại!")

    def update_book(self):
        bid = self.ent_book_id.get().strip()
        title = self.ent_book_title.get().strip()
        author = self.ent_book_author.get().strip()
        cat = self.ent_book_cat.get().strip()
        try:
            qty = int(self.ent_book_qty.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Số lượng phải là số nguyên!")
            return
        cur = self.conn.cursor()
        cur.execute("UPDATE books SET title=?, author=?, category=?, quantity=? WHERE id=?", (title, author, cat, qty, bid))
        self.conn.commit()
        self.refresh_all()
        messagebox.showinfo("Thành công", "Đã cập nhật thông tin sách!")

    def delete_book(self):
        selected = self.tree_books.selection()
        if not selected:
            messagebox.showwarning("Chú ý", "Vui lòng chọn một cuốn sách trong bảng để xóa!")
            return
        bid = self.tree_books.item(selected[0])["values"][0]
        if messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc chắn muốn xóa sách mã {bid}?"):
            cur = self.conn.cursor()
            cur.execute("DELETE FROM books WHERE id=?", (bid,))
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Thành công", "Đã xóa sách!")

    def export_books_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="DanhSach_ThuVien.csv"
        )
        if not filepath:
            return
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM books")
        rows = cur.fetchall()
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Mã Sách", "Tên Sách", "Tác Giả", "Thể Loại", "Số Lượng"])
            writer.writerows(rows)
        messagebox.showinfo("Xuất dữ liệu thành công", "Đã xuất danh sách sách ra tệp:\n" + filepath)

    def on_select_book(self, event):
        selected = self.tree_books.selection()
        if not selected:
            return
        vals = self.tree_books.item(selected[0])["values"]
        self.ent_book_id.delete(0, tk.END)
        self.ent_book_id.insert(0, vals[0])
        self.ent_book_title.delete(0, tk.END)
        self.ent_book_title.insert(0, vals[1])
        self.ent_book_author.delete(0, tk.END)
        self.ent_book_author.insert(0, vals[2])
        self.ent_book_cat.set(vals[3])
        self.ent_book_qty.delete(0, tk.END)
        self.ent_book_qty.insert(0, vals[4])

    # ---------------- TAB 2: QUẢN LÝ ĐỘC GIẢ ----------------
    def build_readers_tab(self):
        frame_form = ttk.LabelFrame(self.tab_readers, text="Thông tin độc giả", padding=12, style="Card.TLabelframe")
        frame_form.pack(fill=tk.X, padx=10, pady=8)

        ttk.Label(frame_form, text="Mã độc giả:", style="Card.TLabel").grid(row=0, column=0, padx=6, pady=6, sticky=tk.W)
        self.ent_reader_id = ttk.Entry(frame_form, width=25, font=("Segoe UI", 10))
        self.ent_reader_id.grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(frame_form, text="Họ và tên:", style="Card.TLabel").grid(row=0, column=2, padx=12, pady=6, sticky=tk.W)
        self.ent_reader_name = ttk.Entry(frame_form, width=35, font=("Segoe UI", 10))
        self.ent_reader_name.grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame_form, text="Số điện thoại:", style="Card.TLabel").grid(row=1, column=0, padx=6, pady=6, sticky=tk.W)
        self.ent_reader_phone = ttk.Entry(frame_form, width=25, font=("Segoe UI", 10))
        self.ent_reader_phone.grid(row=1, column=1, padx=6, pady=6)

        ttk.Label(frame_form, text="Email:", style="Card.TLabel").grid(row=1, column=2, padx=12, pady=6, sticky=tk.W)
        self.ent_reader_email = ttk.Entry(frame_form, width=35, font=("Segoe UI", 10))
        self.ent_reader_email.grid(row=1, column=3, padx=6, pady=6)

        frame_btn = ttk.Frame(self.tab_readers, style="MilkTea.TFrame")
        frame_btn.pack(fill=tk.X, padx=10, pady=6)
        self.make_button(frame_btn, "Thêm Độc Giả", self.BTN_GREEN, self.add_reader).pack(side=tk.LEFT, padx=5)
        self.make_button(frame_btn, "Cập Nhật ĐG", self.BTN_BLUE, self.update_reader).pack(side=tk.LEFT, padx=5)
        self.make_button(frame_btn, "Xóa Độc Giả", self.BTN_RED, self.delete_reader).pack(side=tk.LEFT, padx=5)
        self.make_button(frame_btn, "Xóa Trắng Ô", self.BTN_BROWN, self.clear_reader_form).pack(side=tk.LEFT, padx=5)

        cols = ("Mã ĐG", "Họ và tên", "Số điện thoại", "Email")
        self.tree_readers = ttk.Treeview(self.tab_readers, columns=cols, show="headings")
        for col in cols:
            self.tree_readers.heading(col, text=col)
            self.tree_readers.column(col, width=220)
        self.tree_readers.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.tree_readers.bind("<<TreeviewSelect>>", self.on_select_reader)

    def clear_reader_form(self):
        self.ent_reader_id.delete(0, tk.END)
        self.ent_reader_name.delete(0, tk.END)
        self.ent_reader_phone.delete(0, tk.END)
        self.ent_reader_email.delete(0, tk.END)
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM readers")
        next_num = cur.fetchone()[0] + 1
        self.ent_reader_id.insert(0, f"DG{next_num:03d}")

    def on_select_reader(self, event):
        selected = self.tree_readers.selection()
        if not selected:
            return
        vals = self.tree_readers.item(selected[0])["values"]
        self.ent_reader_id.delete(0, tk.END)
        self.ent_reader_id.insert(0, vals[0])
        self.ent_reader_name.delete(0, tk.END)
        self.ent_reader_name.insert(0, vals[1])
        self.ent_reader_phone.delete(0, tk.END)
        self.ent_reader_phone.insert(0, f"0{vals[2]}" if str(vals[2]).isdigit() and not str(vals[2]).startswith("0") else vals[2])
        self.ent_reader_email.delete(0, tk.END)
        self.ent_reader_email.insert(0, vals[3])

    def load_readers(self):
        for row in self.tree_readers.get_children():
            self.tree_readers.delete(row)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM readers")
        for r in cur.fetchall():
            self.tree_readers.insert("", tk.END, values=r)

    def add_reader(self):
        rid = self.ent_reader_id.get().strip()
        name = self.ent_reader_name.get().strip()
        phone = self.ent_reader_phone.get().strip()
        email = self.ent_reader_email.get().strip()
        if not rid or not name:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Mã độc giả và Họ tên!")
            return
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO readers VALUES (?, ?, ?, ?)", (rid, name, phone, email))
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Thành công", "Đã thêm độc giả!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Lỗi", "Mã độc giả đã tồn tại!")

    def update_reader(self):
        rid = self.ent_reader_id.get().strip()
        name = self.ent_reader_name.get().strip()
        phone = self.ent_reader_phone.get().strip()
        email = self.ent_reader_email.get().strip()
        cur = self.conn.cursor()
        cur.execute("UPDATE readers SET name=?, phone=?, email=? WHERE id=?", (name, phone, email, rid))
        self.conn.commit()
        self.refresh_all()
        messagebox.showinfo("Thành công", "Đã cập nhật thông tin độc giả!")

    def delete_reader(self):
        selected = self.tree_readers.selection()
        if not selected:
            messagebox.showwarning("Chú ý", "Vui lòng chọn một độc giả trong bảng để xóa!")
            return
        rid = self.tree_readers.item(selected[0])["values"][0]
        if messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc chắn muốn xóa độc giả mã {rid}?"):
            cur = self.conn.cursor()
            cur.execute("DELETE FROM readers WHERE id=?", (rid,))
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Thành công", "Đã xóa độc giả!")

    # ---------------- TAB 3: MƯỢN / TRẢ SÁCH ----------------
    def build_borrows_tab(self):
        frame_form = ttk.LabelFrame(self.tab_borrows, text="Lập phiếu mượn sách (Chọn nhanh từ danh sách xổ xuống)", padding=12, style="Card.TLabelframe")
        frame_form.pack(fill=tk.X, padx=10, pady=8)

        ttk.Label(frame_form, text="Chọn độc giả:", style="Card.TLabel").grid(row=0, column=0, padx=6, pady=6)
        self.cb_b_reader = ttk.Combobox(frame_form, width=30, font=("Segoe UI", 10), state="readonly")
        self.cb_b_reader.grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(frame_form, text="Chọn sách mượn:", style="Card.TLabel").grid(row=0, column=2, padx=12, pady=6)
        self.cb_b_book = ttk.Combobox(frame_form, width=38, font=("Segoe UI", 10), state="readonly")
        self.cb_b_book.grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame_form, text="Số ngày mượn:", style="Card.TLabel").grid(row=0, column=4, padx=12, pady=6)
        self.ent_b_days = ttk.Entry(frame_form, width=8, font=("Segoe UI", 10))
        self.ent_b_days.insert(0, "14")
        self.ent_b_days.grid(row=0, column=5, padx=6, pady=6)

        self.make_button(frame_form, "Mượn Sách", self.BTN_GREEN, self.borrow_book).grid(row=0, column=6, padx=14, pady=6)

        frame_btn = ttk.Frame(self.tab_borrows, style="MilkTea.TFrame")
        frame_btn.pack(fill=tk.X, padx=10, pady=6)
        self.make_button(frame_btn, "Xác Nhận Trả Sách", self.BTN_BLUE, self.return_book).pack(side=tk.LEFT, padx=5)
        self.make_button(frame_btn, "Xóa Phiếu Đã Trả", self.BTN_RED, self.delete_borrow).pack(side=tk.LEFT, padx=5)

        cols = ("ID Phiếu", "Mã ĐG", "Mã Sách", "Ngày Mượn", "Hạn Trả", "Trạng Thái")
        self.tree_borrows = ttk.Treeview(self.tab_borrows, columns=cols, show="headings")
        for col in cols:
            self.tree_borrows.heading(col, text=col)
            self.tree_borrows.column(col, width=170)
        self.tree_borrows.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

    def update_borrow_combos(self):
        cur = self.conn.cursor()
        cur.execute("SELECT id, name FROM readers")
        readers_list = [f"{r[0]} - {r[1]}" for r in cur.fetchall()]
        self.cb_b_reader["values"] = readers_list
        if readers_list:
            self.cb_b_reader.current(0)

        cur.execute("SELECT id, title, quantity FROM books")
        books_list = [f"{b[0]} - {b[1]} (Còn: {b[2]})" for b in cur.fetchall()]
        self.cb_b_book["values"] = books_list
        if books_list:
            self.cb_b_book.current(0)

    def load_borrows(self):
        for row in self.tree_borrows.get_children():
            self.tree_borrows.delete(row)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM borrows")
        today_str = datetime.now().strftime("%Y-%m-%d")
        for r in cur.fetchall():
            row_list = list(r)
            if row_list[5] == "Đang mượn" and row_list[4] < today_str:
                row_list[5] = "Quá hạn trả!"
            self.tree_borrows.insert("", tk.END, values=row_list)

    def borrow_book(self):
        r_sel = self.cb_b_reader.get().strip()
        b_sel = self.cb_b_book.get().strip()
        if not r_sel or not b_sel:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Độc giả và Sách cần mượn!")
            return

        rid = r_sel.split(" - ")[0]
        bid = b_sel.split(" - ")[0]

        try:
            days = int(self.ent_b_days.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Số ngày mượn không hợp lệ!")
            return

        cur = self.conn.cursor()
        cur.execute("SELECT quantity FROM books WHERE id=?", (bid,))
        book = cur.fetchone()
        if not book or book[0] <= 0:
            messagebox.showwarning("Hết sách", "Sách này hiện đã hết trong kho!")
            return

        b_date = datetime.now().strftime("%Y-%m-%d")
        d_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")

        cur.execute("INSERT INTO borrows (reader_id, book_id, borrow_date, due_date, status) VALUES (?, ?, ?, ?, 'Đang mượn')",
                    (rid, bid, b_date, d_date))
        cur.execute("UPDATE books SET quantity = quantity - 1 WHERE id=?", (bid,))
        self.conn.commit()
        self.refresh_all()
        messagebox.showinfo("Thành công", "Lập phiếu mượn sách thành công!")

    def return_book(self):
        selected = self.tree_borrows.selection()
        if not selected:
            messagebox.showwarning("Chú ý", "Vui lòng chọn một phiếu mượn trong bảng để trả sách!")
            return
        vals = self.tree_borrows.item(selected[0])["values"]
        borrow_id, bid, status = vals[0], vals[2], vals[5]
        if status == "Đã trả":
            messagebox.showinfo("Thông báo", "Phiếu này đã được trả trước đó!")
            return

        cur = self.conn.cursor()
        cur.execute("UPDATE borrows SET status='Đã trả' WHERE id=?", (borrow_id,))
        cur.execute("UPDATE books SET quantity = quantity + 1 WHERE id=?", (bid,))
        self.conn.commit()
        self.refresh_all()
        messagebox.showinfo("Thành công", "Đã xác nhận trả sách!")

    def delete_borrow(self):
        selected = self.tree_borrows.selection()
        if not selected:
            messagebox.showwarning("Chú ý", "Vui lòng chọn phiếu cần xóa!")
            return
        vals = self.tree_borrows.item(selected[0])["values"]
        if vals[5] != "Đã trả":
            messagebox.showwarning("Không thể xóa", "Chỉ có thể xóa các phiếu đã trả sách!")
            return
        cur = self.conn.cursor()
        cur.execute("DELETE FROM borrows WHERE id=?", (vals[0],))
        self.conn.commit()
        self.refresh_all()
        messagebox.showinfo("Thành công", "Đã xóa phiếu lưu trữ!")

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
