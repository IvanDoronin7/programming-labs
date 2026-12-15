import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# Параметры робота (вариант 9)
m, Fx_brake, Fy_friction, k_air = 12.0, 35.0, 8.0, 0.15
y0 = [0.0, 0.0, 4.0, 1.2]  # X0, Y0, Vx0, Vy0

def robot_dynamics(t, y):
    """Правая часть системы ОДУ: координаты и скорости робота."""
    X, Y, Vx, Vy = y
    V = np.hypot(Vx, Vy)
    return [Vx, Vy,
            (-Fx_brake - k_air * Vx * V) / m,
            -Fy_friction * np.sign(Vy) / m]

def stop_event(t, y):
    """Событие достижения продольной скоростью порога 0.01 м/с."""
    return y[2] - 0.01

stop_event.terminal = True
stop_event.direction = -1

# Численное интегрирование
sol = solve_ivp(robot_dynamics, (0, 4), y0, method='RK45',
                events=stop_event, rtol=1e-9, atol=1e-11,
                max_step=0.01)

t = sol.t
X, Y, Vx, Vy = sol.y
t_stop = sol.t_events[0][0] if len(sol.t_events[0]) else t[-1]
S_brake = np.hypot(X[-1], Y[-1])

print(f"Время достижения критерия: {t_stop:.4f} с")
print(f"Конечные координаты: X = {X[-1]:.4f} м, Y = {Y[-1]:.4f} м")
print(f"Конечные скорости: Vx = {Vx[-1]:.4f} м/с, Vy = {Vy[-1]:.4f} м/с")
print(f"Тормозной путь: {S_brake:.4f} м")

# Графики результатов
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))

ax[0].plot(X, Y, label='Траектория')
ax[0].scatter([X[0], X[-1]], [Y[0], Y[-1]],
              c=['green', 'red'], label='Начало / конец')
ax[0].set(title='Траектория робота', xlabel='X, м', ylabel='Y, м')
ax[0].axis('equal')
ax[0].grid(True)
ax[0].legend()

ax[1].plot(t, Vx, label='Vx(t)')
ax[1].axhline(0.01, color='red', linestyle='--', label='Порог 0.01 м/с')
ax[1].set(title='Продольная скорость', xlabel='Время, с', ylabel='Скорость, м/с')
ax[1].grid(True)
ax[1].legend()

ax[2].plot(t, Vy, label='Vy(t)')
ax[2].set(title='Боковая скорость', xlabel='Время, с', ylabel='Скорость, м/с')
ax[2].grid(True)
ax[2].legend()

plt.tight_layout()
plt.show()