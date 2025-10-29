import tkinter as tk


class MainWindow:
    def __init__(self):
        self.__root = tk.Tk()
        self.__root.attributes('-fullscreen', True)
        self.__root.configure(bg='black')
        self.__root.attributes('-alpha', 0.0)

        self.__screen_width = self.__root.winfo_screenwidth()
        self.__screen_height = self.__root.winfo_screenheight()

        self.__canvas = tk.Canvas(
            self.__root,
            width=self.__screen_width,
            height=self.__screen_height,
            bg='black',
            highlightthickness=0
        )
        self.__canvas.pack(fill='both', expand=True)

    def mainloop(self):
        self.__root.mainloop()

    def show(self, step=0.05, delay=50):
        alpha = self.__root.attributes('-alpha')
        if alpha < 1.0:
            alpha = min(1.0, alpha + step)
            self.__root.attributes('-alpha', alpha)
            self.__root.after(delay, self.show, step, delay)


    def destroy(self, step=0.05, delay=50):
        alpha = self.__root.attributes('-alpha')
        if alpha > 0.0:
            alpha = max(0.0, alpha - step)
            self.__root.attributes('-alpha', alpha)
            self.__root.after(delay, self.destroy, step, delay)
        else:
            self.__root.destroy()

    def auto_destroy(self, delay_ms=5000):
        self.__root.after(delay_ms, lambda: self.destroy())
