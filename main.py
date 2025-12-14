"""
Data-Driven QR Code Generator and Link Tracker.
------------------------------------------------
Standalone tkinter app that:
- Accepts a long URL.
- Generates a short ID and stores it with the long URL in SQLite.
- Builds a short link (http://local-app/<id>).
- Generates a QR code for the short link and displays it in the UI.

Dependencies: tkinter (stdlib), sqlite3 (stdlib), qrcode, Pillow.
Install extras if needed: pip install qrcode[pil] Pillow
"""

import sqlite3
import string
import sys
from pathlib import Path
from urllib.parse import urlparse
from tkinter import (
    Tk,
    Label,
    Entry,
    Button,
    StringVar,
    Frame,
    Listbox,
    Scrollbar,
    messagebox,
    filedialog,
)

try:
    import qrcode
    from PIL import Image, ImageTk
except ImportError as exc:
    missing = "qrcode and Pillow (PIL)"
    sys.stderr.write(
        f"Missing dependency: {exc}. Please install with 'pip install qrcode[pil] Pillow'.\n"
    )
    raise SystemExit(1) from exc

import secrets


# Paths and constants
DB_PATH = Path(__file__).parent / "link_tracker.db"
SHORT_DOMAIN = "http://local-app/"
ID_LENGTH = 6
QR_DISPLAY_SIZE = 400  # pixels for display - fits on screen, still pixelated!
DEFAULT_FILL_COLOR = "#000000"
DEFAULT_BACK_COLOR = "#ffffff"


def init_db() -> None:
    """Create the links table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                short_id TEXT PRIMARY KEY,
                long_url TEXT NOT NULL
            )
            """
        )
        conn.commit()


def generate_short_id(length: int = ID_LENGTH) -> str:
    """Return a URL-safe random ID of the requested length."""
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def save_link(short_id: str, long_url: str) -> None:
    """Persist the mapping; raises if the ID already exists."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO links (short_id, long_url) VALUES (?, ?)",
            (short_id, long_url),
        )
        conn.commit()


def build_short_url(short_id: str) -> str:
    return f"{SHORT_DOMAIN}{short_id}"


def is_valid_url(url: str) -> bool:
    """Check if the given string is a valid URL."""
    try:
        result = urlparse(url)
        # Check if URL has at least a scheme and netloc (domain)
        # Also allow URLs without scheme if they look like domains (we'll add http://)
        if result.scheme and result.netloc:
            return True
        # Check if it looks like a domain (contains a dot and no spaces)
        if '.' in url and ' ' not in url and not url.startswith('http'):
            # Try adding http:// to see if it becomes valid
            test_url = f"http://{url}"
            result = urlparse(test_url)
            return bool(result.netloc)
        return False
    except Exception:
        return False


def make_qr_image(
    url: str,
    fill_color: str = DEFAULT_FILL_COLOR,
    back_color: str = DEFAULT_BACK_COLOR,
) -> Image.Image:
    """Create a high-quality QR image for the given URL with optional colors."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=30,  # Pixelated - each module is 30 pixels!
        border=4,  # Quiet zone around QR code
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGBA")
    
    # Scale up to display size if needed, but keep it pixelated (use NEAREST to preserve pixels)
    if img.size[0] < QR_DISPLAY_SIZE:
        # Scale up using nearest neighbor to keep it pixelated
        scale_factor = QR_DISPLAY_SIZE // img.size[0]
        new_size = (img.size[0] * scale_factor, img.size[1] * scale_factor)
        img = img.resize(new_size, Image.NEAREST)

    return img


class QRLinkApp:
    """Encapsulates the tkinter UI and actions."""

    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title("✨ QR Code Generator 🎨")
        self.root.resizable(True, True)  # Allow resizing for BIG QR codes
        self.root.configure(bg="#FFE5F1")  # Cute pink background

        # State variables for display
        self.long_url_var = StringVar()
        self.fill_color_var = StringVar(value=DEFAULT_FILL_COLOR)
        self.back_color_var = StringVar(value=DEFAULT_BACK_COLOR)

        self._build_layout()

        # Keep a reference to the PhotoImage to prevent garbage collection
        self.qr_photo = None
        # Keep a reference to the current QR image for saving
        self.current_qr_image = None

        # Load initial history
        self.refresh_history()

    def _build_layout(self) -> None:
        padding = {"padx": 10, "pady": 6}
        label_bg = "#FFE5F1"
        entry_bg = "#FFFFFF"

        # Title with emoji
        title_label = Label(
            self.root, 
            text="🎯 QR Code Generator 🎯", 
            font=("Arial", 16, "bold"),
            bg=label_bg,
            fg="#FF69B4"
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(10, 15))

        Label(
            self.root, 
            text="🔗 Enter Long URL:", 
            bg=label_bg,
            fg="#8B008B",
            font=("Arial", 10, "bold")
        ).grid(row=1, column=0, sticky="w", **padding)
        url_entry = Entry(
            self.root, 
            textvariable=self.long_url_var, 
            width=50,
            bg=entry_bg,
            font=("Arial", 10)
        )
        url_entry.grid(row=1, column=1, sticky="we", **padding)

        Label(
            self.root, 
            text="🎨 Fill color (#hex or name):", 
            bg=label_bg,
            fg="#8B008B",
            font=("Arial", 10, "bold")
        ).grid(row=2, column=0, sticky="w", **padding)
        fill_entry = Entry(
            self.root, 
            textvariable=self.fill_color_var, 
            width=20,
            bg=entry_bg,
            font=("Arial", 10)
        )
        fill_entry.grid(row=2, column=1, sticky="we", **padding)

        Label(
            self.root, 
            text="🌈 Background color:", 
            bg=label_bg,
            fg="#8B008B",
            font=("Arial", 10, "bold")
        ).grid(row=3, column=0, sticky="w", **padding)
        back_entry = Entry(
            self.root, 
            textvariable=self.back_color_var, 
            width=20,
            bg=entry_bg,
            font=("Arial", 10)
        )
        back_entry.grid(row=3, column=1, sticky="we", **padding)

        generate_btn = Button(
            self.root,
            text="✨ Generate QR Code ✨",
            command=self.on_generate_clicked,
            width=30,
            bg="#FF69B4",
            fg="white",
            font=("Arial", 11, "bold"),
            activebackground="#FF1493",
            activeforeground="white",
            relief="raised",
            bd=3
        )
        generate_btn.grid(row=4, column=0, columnspan=2, padx=10, pady=15)

        # Button frame for action buttons
        btn_frame = Frame(self.root, bg=label_bg)
        btn_frame.grid(row=5, column=0, columnspan=2, padx=10, pady=5)
        
        clear_btn = Button(
            btn_frame,
            text="🗑️ Clear / Reset",
            command=self.on_clear_clicked,
            width=20,
            bg="#FFA500",
            fg="white",
            font=("Arial", 10, "bold"),
            activebackground="#FF8C00",
            activeforeground="white",
            relief="raised",
            bd=2
        )
        clear_btn.grid(row=0, column=0, padx=5)
        
        save_btn = Button(
            btn_frame,
            text="💾 Save QR Code",
            command=self.on_save_clicked,
            width=20,
            bg="#32CD32",
            fg="white",
            font=("Arial", 10, "bold"),
            activebackground="#228B22",
            activeforeground="white",
            relief="raised",
            bd=2
        )
        save_btn.grid(row=0, column=1, padx=5)

        qr_frame = Frame(self.root, borderwidth=3, relief="ridge", background="#FFB6C1", bd=5)
        qr_frame.grid(row=6, column=0, columnspan=2, pady=10, padx=10, sticky="we")
        Label(
            qr_frame,
            text="📱 Your QR Code 📱",
            background="#FFB6C1",
            font=("Arial", 10, "bold"),
            fg="#8B008B"
        ).pack(pady=(8, 5))
        self.qr_label = Label(
            qr_frame,
            text="✨ QR code will appear here ✨",
            background="white",
            font=("Arial", 9),
            fg="#888888"
        )
        self.qr_label.pack(padx=12, pady=12)

        # History section
        hist_frame = Frame(self.root, bg=label_bg)
        hist_frame.grid(row=7, column=0, columnspan=2, sticky="we", padx=10, pady=(0, 10))
        Label(
            hist_frame, 
            text="📜 History (newest first):", 
            bg=label_bg,
            fg="#8B008B",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))
        scrollbar = Scrollbar(hist_frame, orient="vertical")
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.history_list = Listbox(hist_frame, width=60, height=8, yscrollcommand=scrollbar.set)
        self.history_list.grid(row=1, column=0, sticky="we")
        scrollbar.config(command=self.history_list.yview)

    def on_generate_clicked(self) -> None:
        long_url = self.long_url_var.get().strip()
        if not long_url:
            messagebox.showerror("❌ Invalid URL", "Please enter a URL!\n\nExample: https://www.example.com")
            return
        
        # Validate URL format
        if not is_valid_url(long_url):
            messagebox.showerror(
                "❌ Invalid URL", 
                f"The URL you entered is not valid!\n\n"
                f"Entered: {long_url}\n\n"
                f"Please enter a valid URL like:\n"
                f"• https://www.example.com\n"
                f"• http://example.com\n"
                f"• www.example.com"
            )
            return
        
        # Add http:// if no scheme is provided
        if not urlparse(long_url).scheme:
            long_url = f"http://{long_url}"

        # Attempt to generate and store a unique ID; retry on rare collision.
        max_attempts = 5
        for attempt in range(max_attempts):
            short_id = generate_short_id()
            try:
                save_link(short_id, long_url)
                break
            except sqlite3.IntegrityError:
                if attempt == max_attempts - 1:
                    messagebox.showerror("Error", "Failed to generate a unique ID. Please try again.")
                    return

        short_url = build_short_url(short_id)

        fill_color = self.fill_color_var.get().strip() or DEFAULT_FILL_COLOR
        back_color = self.back_color_var.get().strip() or DEFAULT_BACK_COLOR

        # Build QR using the actual long URL so it's directly scannable
        # Convert to PhotoImage without hitting disk.
        try:
            qr_image = make_qr_image(long_url, fill_color, back_color)
        except ValueError as exc:
            messagebox.showerror("Invalid color", f"{exc}")
            return
        except Exception as exc:
            messagebox.showerror("QR Error", f"Could not create QR:\n{exc}")
            return

        # Store the QR image for saving
        self.current_qr_image = qr_image
        self._display_qr(qr_image)
        self.refresh_history()

    def _display_qr(self, image: Image.Image) -> None:
        """Display QR code via ImageTk.PhotoImage - keep it BIG and pixelated!"""
        # Scale up if smaller than display size, using NEAREST to preserve pixelation
        if image.size[0] < QR_DISPLAY_SIZE:
            scale_factor = QR_DISPLAY_SIZE // image.size[0]
            new_size = (image.size[0] * scale_factor, image.size[1] * scale_factor)
            image = image.resize(new_size, Image.NEAREST)
        elif image.size[0] > QR_DISPLAY_SIZE:
            # Scale down only if absolutely necessary, but keep pixelated
            image = image.resize((QR_DISPLAY_SIZE, QR_DISPLAY_SIZE), Image.NEAREST)
        
        # Convert to PhotoImage for tkinter display
        self.qr_photo = ImageTk.PhotoImage(image)
        self.qr_label.configure(image=self.qr_photo, text="")

    def on_clear_clicked(self) -> None:
        """Clear URL field, color fields, and QR preview area."""
        self.long_url_var.set("")
        self.fill_color_var.set(DEFAULT_FILL_COLOR)
        self.back_color_var.set(DEFAULT_BACK_COLOR)
        self.current_qr_image = None
        self.qr_photo = None
        self.qr_label.configure(image="", text="✨ QR code will appear here ✨")

    def on_save_clicked(self) -> None:
        """Save the current QR code as a PNG file."""
        if self.current_qr_image is None:
            messagebox.showwarning("No QR Code", "Please generate a QR code first! ✨")
            return
        
        # Ask user where to save the file
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            initialfile="qr_code.png",
            title="Save QR Code"
        )
        
        if filename:
            try:
                # Convert RGBA to RGB if needed for better compatibility
                if self.current_qr_image.mode == "RGBA":
                    # Create a white background
                    rgb_image = Image.new("RGB", self.current_qr_image.size, (255, 255, 255))
                    rgb_image.paste(self.current_qr_image, mask=self.current_qr_image.split()[3])
                    rgb_image.save(filename, "PNG")
                else:
                    self.current_qr_image.save(filename, "PNG")
                messagebox.showinfo("Success! 🎉", f"QR code saved successfully!\n{filename}")
            except Exception as exc:
                messagebox.showerror("Save Error", f"Could not save QR code:\n{exc}")

    def refresh_history(self) -> None:
        """Reload history list from the database."""
        with sqlite3.connect(DB_PATH) as conn:
            rows = conn.execute(
                "SELECT short_id, long_url FROM links ORDER BY rowid DESC LIMIT 50"
            ).fetchall()
        self.history_list.delete(0, "end")
        for short_id, long_url in rows:
            self.history_list.insert("end", f"{short_id} → {long_url}")


def main() -> None:
    try:
        init_db()
    except Exception as exc:  # pragma: no cover - defensive for runtime
        messagebox.showerror("Database Error", f"Could not initialize database:\n{exc}")
        sys.exit(1)

    root = Tk()
    QRLinkApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

