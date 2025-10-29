from multiprocessing import Process
import tkinter as tk

def show_sequence(
    small_message, small_duration, 
    fs_message, fs_duration,
    fade_duration=800, fade_steps=40,
    slide_duration=500, slide_steps=20,
    pulse_interval=2000, pulse_steps=80  # Más lento y pasos duplicados
):
    root = tk.Tk()
    root.withdraw()

    # Dimensiones de pantalla
    root.update_idletasks()
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    # -------------------------
    # 1) Ventana pequeña slide-in
    # -------------------------
    small_w, small_h = 300, 80
    x_small = screen_w - small_w - 20
    y_small = screen_h - small_h - 50

    small_win = tk.Toplevel(root)
    small_win.overrideredirect(True)
    small_win.attributes('-topmost', True)
    small_win.configure(bg='gray20')

    tk.Label(
        small_win, text=small_message,
        fg='white', bg='gray20', font=('Arial', 12)
    ).pack(pady=(10,0))

    small_time = tk.IntVar(value=small_duration)
    tk.Label(
        small_win, textvariable=small_time,
        fg='white', bg='gray20', font=('Arial', 20, 'bold')
    ).pack()

    def slide_small(step=0):
        delta = screen_h - y_small
        offset = (delta * step) // slide_steps
        y = screen_h - offset
        small_win.geometry(f"{small_w}x{small_h}+{x_small}+{y}")
        if step < slide_steps:
            root.after(slide_duration // slide_steps,
                       lambda: slide_small(step + 1))
        else:
            countdown_small()

    def countdown_small():
        t = small_time.get()
        if t > 1:
            small_time.set(t - 1)
            root.after(1000, countdown_small)
        else:
            small_win.destroy()
            show_fullscreen()

    # -------------------------
    # 2) Ventana fullscreen con fondo animado
    # -------------------------
    def show_fullscreen():
        fs_win = tk.Toplevel(root)
        fs_win.overrideredirect(True)
        fs_win.attributes('-topmost', True)
        fs_win.configure(bg='black')
        fs_win.geometry(f"{screen_w}x{screen_h}+0+0")

        # Canvas para animar pulsos
        canvas = tk.Canvas(
            fs_win, bg='black', highlightthickness=0
        )
        canvas.place(relwidth=1, relheight=1)

        # Pulsos que crecen y se desvanecen (rellenos)
        class Pulse:
            def __init__(self, canvas, center, max_radius, steps):
                self.canvas = canvas
                self.cx, self.cy = center
                self.max_r = max_radius
                self.steps = steps
                self.step = 0
                self.id = None

            def update(self):
                if self.id:
                    self.canvas.delete(self.id)

                # Radio y color en función del paso
                r = int((self.step / self.steps) * self.max_r)
                alpha = 1 - (self.step / self.steps)
                grey = int(255 * alpha)
                color = f'#{grey:02x}{grey:02x}{grey:02x}'

                if r > 0:
                    x0 = self.cx - r
                    y0 = self.cy - r
                    x1 = self.cx + r
                    y1 = self.cy + r
                    self.id = self.canvas.create_oval(
                        x0, y0, x1, y1,
                        fill=color, width=0  # circulo relleno
                    )

                self.step += 1
                if self.step <= self.steps:
                    canvas.after(
                        pulse_interval // self.steps, 
                        self.update
                    )
                else:
                    if self.id:
                        self.canvas.delete(self.id)

        # Crear pulsos periódicamente
        def spawn_pulse():
            p = Pulse(
                canvas,
                center=(screen_w//2, screen_h//2),
                max_radius=min(screen_w, screen_h)//2,
                steps=pulse_steps
            )
            p.update()
            canvas.after(pulse_interval, spawn_pulse)

        spawn_pulse()

        # Mensaje y contador sobre el canvas
        tk.Label(
            fs_win, text=fs_message,
            fg='white', bg='black',
            font=('Arial', 24, 'bold'),
            wraplength=screen_w-100, justify='center'
        ).place(relx=0.5, rely=0.4, anchor='center')

        fs_time = tk.IntVar(value=fs_duration)
        tk.Label(
            fs_win, textvariable=fs_time,
            fg='white', bg='black',
            font=('Arial', 48, 'bold')
        ).place(relx=0.5, rely=0.6, anchor='center')

        # Fade-in
        def fade_in(step=0):
            alpha = step / fade_steps
            fs_win.attributes('-alpha', alpha)
            if step < fade_steps:
                root.after(
                    fade_duration // fade_steps,
                    lambda: fade_in(step + 1)
                )
            else:
                start_fs_countdown()

        # Conteo y luego fade-out
        def start_fs_countdown():
            t = fs_time.get()
            if t > 0:
                fs_time.set(t - 1)
                root.after(1000, start_fs_countdown)
            else:
                fade_out()

        def fade_out(step=0):
            alpha = 1 - (step / fade_steps)
            fs_win.attributes('-alpha', alpha)
            if step < fade_steps:
                root.after(
                    fade_duration // fade_steps,
                    lambda: fade_out(step + 1)
                )
            else:
                fs_win.destroy()
                root.quit()

        fs_win.attributes('-alpha', 0.0)
        fade_in()

    # Inicia la secuencia
    slide_small()
    root.mainloop()

if __name__ == "__main__":
    p = Process(
        target=show_sequence,
        args=(
            'En 5 segundos se abrirá la pausa activa',
            5,
            'Es hora de tu pausa activa',
            15
        )
    )
    p.start()
    p.join()
