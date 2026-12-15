import tkinter as tk
from tkinter import ttk, messagebox


# 1. Базовый класс квадрокоптера
class Drone:
    """Модель обычного квадрокоптера."""

    def __init__(self, max_height=100.0):
        self.max_height = max_height
        self._height = 0.0
        self._battery = 100.0
        self._speed = 5.0
        self.mode = "Удержание"

    @property
    def height(self):
        return self._height

    @height.setter
    def height(self, value):
        if not 0 <= value <= self.max_height:
            raise ValueError("Высота вне допустимого диапазона!")
        self._height = value

    @property
    def battery(self):
        return self._battery
    def climb_speed(self):
        """Скорость подъёма."""
        return self._speed
    def takeoff(self):
        self.mode = "Взлёт"
    def land(self):
        self.mode = "Посадка"
    def hold(self):
        self.mode = "Удержание"
    def step(self, dt):
        """Один шаг моделирования."""
        if self._battery <= 0:
            self.hold()
            return

        if self.mode == "Взлёт":
            self._height += self.climb_speed() * dt

            if self._height >= self.max_height:
                self._height = self.max_height
                self.hold()
        elif self.mode == "Посадка":
            self._height -= self._speed * dt
            if self._height <= 0:
                self._height = 0
                self.hold()

        if self.mode != "Удержание":
            self._battery = max(
                0, self._battery - 0.15 * dt
            )
    def __str__(self):
        return (
            f"Высота: {self.height:.1f} м | "
            f"Заряд: {self.battery:.1f}%"
        )
# 2. Класс грузового квадрокоптера
class CargoDrone(Drone):
    """Квадрокоптер с дополнительной нагрузкой."""

    def __init__(self, payload=0.0, max_height=100.0):
        super().__init__(max_height)
        self.payload = payload

    def climb_speed(self):

        """Скорость подъёма зависит от массы груза."""
        return max(1.0, self._speed / (1 + 0.1 * self.payload))
# 3. Класс графического приложения
class DroneApp(tk.Tk):
    """Оконное приложение управления квадрокоптером."""
    def __init__(self, drone):
        super().__init__()

        self.drone = drone
        self.dt = 0.1

        self.title("Управление квадрокоптером")
        self.geometry("620x480")
        self.resizable(False, False)

        self._build_widgets()
        self._update_display()

        self.after(100, self._tick)

    def _build_widgets(self):
        # Область отображения
        self.canvas = tk.Canvas(
            self, width=350, height=420, bg="white"
        )
        self.canvas.pack(side="left", padx=10, pady=10)

        # Панель управления
        panel = ttk.LabelFrame(self, text="Управление")
        panel.pack(side="right", fill="y", padx=10, pady=10)

        self.info = tk.StringVar()
        self.status = tk.StringVar(value="Удержание")

        ttk.Label(panel, text="Состояние:").pack(pady=5)
        ttk.Label(
            panel, textvariable=self.status
        ).pack(pady=5)

        ttk.Button(
            panel, text="Взлёт",

            command=self._takeoff
        ).pack(fill="x", pady=5)

        ttk.Button(
            panel, text="Посадка",

            command=self._land
        ).pack(fill="x", pady=5)

        ttk.Button(
            panel, text="Удержание",
            command=self._hold
        ).pack(fill="x", pady=5)

        ttk.Button(
            panel, text="Сброс",
            command=self._reset
        ).pack(fill="x", pady=5)

        ttk.Separator(panel).pack(fill="x", pady=10)

        ttk.Label(panel, text="Масса груза, кг:").pack()

        self.payload_var = tk.DoubleVar(value=0)

        ttk.Scale(
            panel,
            from_=0,
            to=20,
            variable=self.payload_var,
            command=self._set_payload
        ).pack(fill="x", pady=5)

        self.payload_label = ttk.Label(
            panel, text="0.0 кг"
        )
        self.payload_label.pack()

        ttk.Label(
            panel, text="Заряд аккумулятора:"
        ).pack(pady=(15, 5))

        self.bar = ttk.Progressbar(
            panel, maximum=100, length=180
        )
        self.bar.pack()

        ttk.Label(
            panel, textvariable=self.info,
            wraplength=200
        ).pack(pady=15)

    def _takeoff(self):
        if self.drone.battery > 0:
            self.drone.takeoff()

    def _land(self):
        self.drone.land()

    def _hold(self):
        self.drone.hold()

    def _reset(self):
        self.drone.height = 0
        self.drone._battery = 100

        self.drone.hold()
        self._update_display()

    def _set_payload(self, value):
        try:
            self.drone.payload = float(value)
            self.payload_label.config(
                text=f"{float(value):.1f} кг"
            )
        except ValueError:
            messagebox.showerror(
                "Ошибка", "Некорректная масса груза"
            )

    def _tick(self):
        self.drone.step(self.dt)
        self._update_display()

        if self.drone.battery <= 0:

            self.drone.hold()
            self.status.set("Аккумулятор разряжен")

        self.after(100, self._tick)
    def _update_display(self):
        d = self.drone

        self.status.set(d.mode)
        self.info.set(

            f"Высота: {d.height:.1f} м\n"
            f"Скорость подъёма: {d.climb_speed():.1f} м/с\n"
            f"Заряд: {d.battery:.1f}%"
        )

        self.bar["value"] = d.battery
        self.canvas.delete("all")

        # Земля
        self.canvas.create_line(
            20, 370, 330, 370, width=3
        )

        # Шкала высоты
        for h in range(0, 101, 10):
            y = 370 - h * 3
            self.canvas.create_line(
                25, y, 40, y
            )
            self.canvas.create_text(
                15, y, text=str(h), anchor="e"
            )

        self.canvas.create_text(
            80, 30, text="Высота, м"
        )

        # Положение квадрокоптера
        y = 370 - d.height * 3

        self.canvas.create_oval(
            150, y - 10, 190, y + 10,
            fill="orange", outline="black"
        )

        self.canvas.create_line(
            145, y - 10, 195, y - 10, width=3
        )
        self.canvas.create_line(
            145, y + 10, 195, y + 10, width=3
        )

        self.canvas.create_text(
            170, y - 25,
            text=f"{d.height:.1f} м",
            fill="blue"
        )

# 4. Запуск программы
def main():
    drone = CargoDrone(payload=0)
    app = DroneApp(drone)
    app.mainloop()

if __name__ == "__main__":
    main()

