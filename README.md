# 🎯 Custom QR Code Generator 🎨

A beautiful, colorful QR Code Generator built with Python and tkinter. Generate pixelated, scannable QR codes with a cute and user-friendly interface!

## ✨ Features

- **🎨 Colorful UI** - Beautiful pink-themed interface with fun emoticons
- **🔗 URL Validation** - Smart validation with helpful error messages
- **💾 Save QR Codes** - Save generated QR codes as PNG files
- **🗑️ Clear/Reset** - Quickly clear all fields and start fresh
- **📜 History Tracking** - View your generated QR code history
- **🎯 Pixelated QR Codes** - High-quality, scannable QR codes with proper pixelation
- **🌈 Customizable Colors** - Choose your own fill and background colors

## 📋 Requirements

- Python 3.7+
- tkinter (usually comes with Python)
- qrcode library
- Pillow (PIL)

## 🚀 Installation

1. Clone this repository:
```bash
git clone https://github.com/swethaparlapalli06-design/CustomQR.git
cd CustomQR
```

2. Install dependencies:
```bash
pip install qrcode[pil] Pillow
```

## 💻 Usage

Run the application:
```bash
python main.py
```

1. Enter a URL in the "🔗 Enter Long URL" field
2. (Optional) Customize fill and background colors
3. Click "✨ Generate QR Code ✨"
4. Scan the QR code with your phone or save it using "💾 Save QR Code"

## 🎨 Features in Detail

### URL Validation
- Validates URL format before generating
- Shows helpful error messages with examples
- Automatically adds `http://` if no scheme is provided

### Save Functionality
- Save QR codes as PNG files
- Choose your own save location
- Default filename: `qr_code.png`

### Clear/Reset
- Clears URL field
- Resets color fields to defaults
- Clears QR preview area

## 📝 Project Structure

```
CustomQR/
├── main.py              # Main application file
├── link_tracker.db      # SQLite database (auto-generated)
├── .gitignore          # Git ignore file
└── README.md           # This file
```

## 🛠️ Technologies Used

- **Python** - Programming language
- **tkinter** - GUI framework
- **qrcode** - QR code generation library
- **Pillow (PIL)** - Image processing
- **SQLite** - Database for link tracking

## 📄 License

This project is open source and available for personal and educational use.

## 🤝 Contributing

Feel free to fork this project and submit pull requests!

## 👤 Author

Created with ❤️ by swethaparlapalli06-design

---

**Enjoy generating QR codes! 🎉**

