import tkinter as tk
import base64
from io import BytesIO
from PIL import Image, ImageTk


def show_popup(base64_img, title_text, description_text):
    # --- Decode the base64 image ---
    image_bytes = base64.b64decode(base64_img)
    image = Image.open(BytesIO(image_bytes))

    # Create main window
    main_window = tk.Tk()
    main_window.title("Main Window")

    # Get image size
    img_width, img_height = image.size

    # --- Center main window on screen ---
    screen_width = main_window.winfo_screenwidth()
    screen_height = main_window.winfo_screenheight()

    center_x = (screen_width - img_width) // 2
    center_y = (screen_height - img_height) // 2

    main_window.geometry(f"{img_width}x{img_height}+{center_x}+{center_y}")

    # Convert image to Tkinter format
    image_tk = ImageTk.PhotoImage(image)

    # Set image as background
    bg_label = tk.Label(main_window, image=image_tk)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    # --- Secondary popup window ---
    popup = tk.Toplevel(main_window)
    popup.title("Information")

    popup_width = 400
    popup_height = 200

    # --- Position popup at bottom-right of the monitor ---
    popup_x = screen_width - popup_width - 20   # 20 px margin
    popup_y = screen_height - popup_height - 60 # 60 px margin for taskbar

    popup.geometry(f"{popup_width}x{popup_height}+{popup_x}+{popup_y}")
    popup.config(bg="white")

    # --- Keep popup always on top ---
    popup.attributes("-topmost", True)

    # Title
    title_label = tk.Label(
        popup,
        text=title_text,
        font=("Segoe UI", 18, "bold"),
        bg="white"
    )
    title_label.pack(pady=(20, 5))

    # Description
    description_label = tk.Label(
        popup,
        text=description_text,
        font=("Segoe UI", 12),
        wraplength=350,
        bg="white"
    )
    description_label.pack(pady=(5, 20))

    main_window.mainloop()
