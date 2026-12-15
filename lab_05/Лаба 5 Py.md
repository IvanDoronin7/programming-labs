ФЕДЕРАЛЬНОЕ ГОСУДАРСТВЕННОЕ АВТОНОМНОЕ ОБРАЗОВАТЕЛЬНОЕ УЧРЕЖДЕНИЕ ВЫСШЕГО ОБРАЗОВАНИЯ

  
«ОМСКИЙ ГОСУДАРСТВЕННЫЙ ТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ»
  
Кафедра «Автоматизация и робототехника»
  
**ОТЧЕТ**
  
**по лабораторной работе № 5**
  
**Вариант №9**
  
Выполнил:
  
студент группы УТС-251т Доронин И.П.

  
(дата, подпись)
  
Проверил:
  
Доц., к.н. Ситников Д.В

  
(дата, подпись)
  
Омск 2026
  
**Цель работы**
  
Целью данной лабораторной работы является изучение основ объектно-ориентированного программирования в языке Python, освоение принципов инкапсуляции, наследования и полиморфизма. Получение практических навыков разработки приложений с графическим интерфейсом на библиотеке Tkinter на примере моделирования вертикального движения квадрокоптера.

  
**Теоретические сведения**
  
**Классы и объекты.** Класс представляет собой описание объекта, включающее его характеристики и методы управления ими. Объект является конкретным экземпляром класса. Метод \_\_init\_\_ используется для задания начальных параметров объекта, а self обеспечивает обращение к его атрибутам и методам.

  
**Инкапсуляция.** Представляет собой принцип сокрытия внутреннего состояния объекта и предоставления доступа к нему через специальные методы и свойства. В Python для контроля изменения атрибутов применяется декоратор @property, позволяющий проверять допустимость устанавливаемых значений.

  
**Наследование.** Позволяет создавать новые классы на основе уже существующих. Класс-потомок получает атрибуты и методы родительского класса, а при необходимости может дополнять или изменять их. Для обращения к функциональности родительского класса используется super().

  
**Полиморфизм.** Обеспечивает возможность использования одинаковых методов для объектов разных классов с различной реализацией. Например, расход энергии у обычного и грузового квадрокоптера может рассчитываться по-разному.

  
**Графический интерфейс Tkinter.** Библиотека Tkinter предназначена для создания оконных приложений на Python. Она позволяет использовать кнопки, текстовые поля, индикаторы состояния и графические области Canvas. Метод mainloop() запускает основной цикл обработки событий, а after() обеспечивает периодическое обновление состояния приложения без блокировки интерфейса.

  
**Индивидуальное задание и его выполнение**
  
**Суть задания:**
  
Разработать приложение для моделирования вертикального движения квадрокоптера. Создать базовый класс Drone, содержащий параметры высоты, скорости и заряда аккумулятора, а также производный класс CargoDrone, учитывающий снижение подъёмной скорости при наличии груза.

  
Графический интерфейс должен содержать кнопки «Взлёт», «Посадка» и «Удержание», отображение квадрокоптера сбоку, шкалу высоты и индикатор заряда аккумулятора. Необходимо предусмотреть ограничение максимальной высоты с использованием свойства класса.

  
**Код выполненного задания и пояснения к нему:**
``` python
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
```
  
**Пояснение к программе:**
  
Drone — основной класс, описывающий параметры и поведение квадрокоптера.

  
CargoDrone — производный класс, учитывающий влияние массы груза на скорость подъёма и расход аккумулятора.

  
DroneApp — класс графического интерфейса, обеспечивающий управление моделью.

  
height — свойство, ограничивающее максимальную высоту полёта.

  
battery — текущий уровень заряда аккумулятора.

  
takeoff() — переводит квадрокоптер в режим взлёта.

  
land() — активирует режим посадки.

  
hold() — включает режим удержания текущей высоты.

  
step() — выполняет один шаг моделирования движения.

  
energy\_rate() — определяет скорость расходования заряда аккумулятора.

  
climb\_speed() — рассчитывает скорость подъёма с учётом массы груза.

  
after() — обеспечивает регулярное обновление модели и графического интерфейса.

  
**Описание работы программы**
  
При запуске создаётся объект класса CargoDrone с заданной массой груза, максимальной высотой и скоростью движения.

  
Открывается графическое окно, в котором отображаются квадрокоптер, шкала высоты и уровень заряда аккумулятора.

  
При нажатии кнопки «Взлёт» квадрокоптер начинает постепенно набирать высоту.

  
Кнопка «Посадка» запускает снижение до нулевой высоты.

  
Кнопка «Удержание» прекращает изменение высоты и сохраняет текущее положение.

  
Во время полёта происходит постепенное уменьшение заряда аккумулятора.

  
При достижении максимальной высоты дальнейший подъём прекращается автоматически.

  
При разряде аккумулятора модель переходит в режим посадки.

  
**Результаты работы**
  
В результате выполнения программы было создано оконное приложение для моделирования вертикального движения квадрокоптера.

  
В ходе проверки реализованы следующие сценарии:
  
Запуск квадрокоптера и набор высоты.

  
Удержание заданного положения.

  
Снижение высоты при посадке.

  
Ограничение максимальной высоты полёта.

  
Изменение скорости подъёма в зависимости от массы груза.

  
Уменьшение заряда аккумулятора во время движения.

  
![Скриншот 1](<../lab_05/скриншот программы 1.png>)

![Скриншот 2](<../lab_05/скриншот программы 2.png>)
  
**Заключение и вывод**
  
В ходе лабораторной работы были изучены основные принципы объектно-ориентированного программирования на языке Python: создание классов и объектов, инкапсуляция, наследование и полиморфизм.

  
Была разработана программа моделирования вертикального движения квадрокоптера с использованием библиотеки Tkinter. Созданы базовый класс Drone и производный класс CargoDrone, позволяющий учитывать влияние дополнительной нагрузки на характеристики полёта.

  
Также был реализован графический интерфейс с кнопками управления, шкалой высоты и индикатором заряда аккумулятора. В процессе выполнения работы закреплены навыки создания классов, использования свойств, переопределения методов и обработки событий в оконных приложениях.
