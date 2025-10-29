import tkinter as tk


def fade_in(window, step=0.05, delay=50):
    alpha = window.attributes('-alpha')
    if alpha < 1.0:
        alpha = min(1.0, alpha + step)
        window.attributes('-alpha', alpha)
        window.after(delay, fade_in, window, step, delay)

def fade_out(window, step=0.05, delay=50):
    alpha = window.attributes('-alpha')
    if alpha > 0.0:
        alpha = max(0.0, alpha - step)
        window.attributes('-alpha', alpha)
        window.after(delay, fade_out, window, step, delay)
    else:
        window.destroy()

def iniciar_cuenta_regresiva(canvas, text_id, segundos_restantes):
    if segundos_restantes >= 0:
        canvas.itemconfig(text_id, text=f"Se cerrará en {segundos_restantes} segundos")
        canvas.after(1000, iniciar_cuenta_regresiva, canvas, text_id, segundos_restantes - 1)
    else:
        canvas.itemconfig(text_id, text="Cerrando...")
        fade_out(root)

root = tk.Tk()
root.attributes('-fullscreen', True)
root.configure(bg='black')
root.attributes('-alpha', 0.0)

# Obtener dimensiones de pantalla
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Crear canvas del tamaño completo
canvas = tk.Canvas(root, width=screen_width, height=screen_height, bg='black', highlightthickness=0)
canvas.pack(fill='both', expand=True)

# Agregar texto centrado en el canvas
text_id = canvas.create_text(
    screen_width // 2,
    screen_height // 2,
    text="",
    fill="white",
    font=("Helvetica", 48, "bold")
)

fade_in(root)

root.after(500, lambda: iniciar_cuenta_regresiva(canvas, text_id, 10))

root.mainloop()