import pyautogui
import keyboard
import random
import time
import pyperclip  # pip install pyperclip
import sys  # Нужен для sys.stdout выше

# --- НАСТРОЙКИ ---
pyautogui.FAILSAFE = True  # Стоп, если курсор в (0,0)
pyautogui.PAUSE = 0.1  # Пауза после каждого действия
stop_requested = False

# Размеры окна BlueStacks (для проверки границ)
# Если окно может менять размер — лучше не полагаться на это жёстко, но для валидации полезно

BS_WIDTH = 787      # Левый--Нижний угол окна BlueStacks на экране
BS_HEIGHT = 659     #_____________________________________
BS_X_OFFSET = 1919  # Правый--Верхний угол окна BlueStacks на экране
BS_Y_OFFSET = 0     #_______________________________________

def on_stop():
    global stop_requested
    stop_requested = True
    print("\n[STOP] Получен сигнал остановки (Ctrl+C).")

# keyboard.add_hotkey('ctrl+c', on_stop)

def check_failsafe_pos():
    try:
        x, y = pyautogui.position()
        if x == 0 and y == 0:
            print("\n[FAILSAFE] Курсор в углу (0,0). Остановка.")
            return True
        return False
    except Exception as e:
        print(f"[ERROR] Не удалось получить позицию курсора: {e}")
        return True

def pick_coord_once():
    """Ждёт Enter и возвращает координаты. С диагностикой в реальном времени."""
    print("> ГОТОВО: Наведите курсор на точку в игре и нажмите Enter.")
    print("  (Если цифры ниже меняются — скрипт видит курсор. Если нет — проблема с фокусом/правами.)")

    # Пока ждём Enter, выводим координаты каждую 0.3 сек, чтобы ты видел, что скрипт «жив»
    while not keyboard.is_pressed('enter'):
        try:
            x, y = pyautogui.position()
            # \r возвращает курсор в начало строки — цифры обновляются на месте
            sys.stdout.write(f'\rТекущая позиция: X={x}, Y={y}      ')
            sys.stdout.flush()
        except:
            pass
        time.sleep(0.3)

    sys.stdout.write('\r                                                  \r')  # Очистить строку
    sys.stdout.flush()

    if check_failsafe_pos():
        return None

    try:
        x, y = pyautogui.position()
        # Простая подсказка: попадает ли точка в окно BlueStacks
        in_bs = (BS_X_OFFSET <= x < BS_X_OFFSET + BS_WIDTH) and (BS_Y_OFFSET <= y < BS_Y_OFFSET + BS_HEIGHT)
        print(f"  → Зафиксировано: ({x}, {y})")
        if not in_bs:
            print(f"  [WARNING] Точка ({x}, {y}) ВНЕ окна BlueStacks! Проверь, где стоит курсор.")
        else:
            print(f"  [OK] Точка внутри окна BlueStacks.")
        return x, y
    except Exception as e:
        print(f"[ERROR] Ошибка при чтении координат: {e}")
        return None

def setup_mode():
    print("\n=== РЕЖИМ НАСТРОЙКИ (Ctrl+Alt+q) ===")
    print("- Держи курсор над окном BlueStacks.")
    print("- Не кликай в окно консоли!")
    print("- Нажми Enter, чтобы зафиксировать точку.")
    print("- Вводи имя кнопки латиницей (без пробелов).")
    print("- Для выхода нажми Esc.\n")

    buttons_list = []

    while not check_failsafe_pos():
        if keyboard.is_pressed('esc'):
            print("[EXIT] Выход по Esc.")
            break

        coords = pick_coord_once()
        if coords is None:
            break
        x, y = coords

        name = input(f"Введите имя кнопки для координат ({x}, {y}): ").strip()
        if not name:
            print("Имя не введено. Пропуск точки.\n")
            continue

        buttons_list.append((name, x, y))

        # Формируем строку и копируем
        dict_line = f'    "{name}": ({x}, {y}),'
        pyperclip.copy(dict_line)
        print(f"[OK] В буфер обмена скопирована строка:\n    {dict_line}\n")

    # Вывод итогового словаря
    if buttons_list:
        print("\n--- ГОТОВЫЙ СЛОВАРЬ ---")
        print("buttons = {")
        for n, xc, yc in buttons_list:
            print(f'    "{n}": ({xc}, {yc}),')
        print("}")
        print("-----------------------\n")
    else:
        print("Ничего не добавлено.")

# Хоткей для настройки
keyboard.add_hotkey('Ctrl+Alt+q', setup_mode)
print("[INFO] Скрипт запущен. Нажмите  для настройки Ctrl+Alt+q. Ctrl+C для выхода.")

# --- ФУНКЦИИ ДЕЙСТВИЙ ---
def add_jitter(x, y, max_offset=5):
    return x + random.randint(-max_offset, max_offset), y + random.randint(-max_offset, max_offset)

def human_move_click(
                     x, y,
                     *,
                     base_duration=0.15,
                     duration_variance=0.04,
                     pause_base=2.2,
                     pause_variance=0.8,
                     button='left',
                     clicks=2,
                     micro_pause_range=(0.25, 0.45),
                     jitter_enabled=True,
                     max_jitter=5
                     ):
    if jitter_enabled:
        x, y = add_jitter(x, y, max_jitter)

    duration = max(0.05, base_duration + random.gauss(0, duration_variance / 2))
    width, height = pyautogui.size()

    if not (0 <= x <= width and 0 <= y <= height):
        raise ValueError(f"Координаты ({x}, {y}) вне экрана {width}x{height}")

    pyautogui.moveTo(x, y, duration=duration)
    time.sleep(random.uniform(*micro_pause_range))
    pyautogui.click(button=button, clicks=clicks)

    total_pause = max(0.5, pause_base + random.gauss(0, pause_variance / 2))
    step = 0.2
    elapsed = 0.0
    while elapsed < total_pause and not stop_requested:
        time.sleep(min(step, total_pause - elapsed))
        elapsed += step

def click_button(name, **kwargs):
    if name not in buttons:
        raise ValueError(f"Кнопка '{name}' не найдена. Доступные: {list(buttons.keys())}")
    x, y = buttons[name]
    human_move_click(x, y, **kwargs)

buttons = {
    "vhod_v_gi": (1144, 595),
    "podzemka": (982, 328),

    "v_boy_start_1": (1116, 182),
    "v_boy_end_1": (1556, 167),

    "v_boy_centr": (1331, 168),

    "v_boy_start_2": (1554, 174),
    "v_boy_end_2": (1109, 160),

    "avtoboy": (1730, 504),
    "ok": (1529, 539),

    "napast": (1326, 520),
    "napast_prav": (1582, 529),
    "napast_lev": (1072, 528),

    "tochka_sohran": (1072, 328),
    "zabrat": (1507, 457),
    "tochka_sohran_2": (1600, 333),

}

try:
    while not stop_requested:
        if buttons:
            # Раскомментируй для теста:
            # click_button("vhod_v_gi")
            # click_button("podzemka")
            # time.sleep(5)

            #_________________________
            # первый цикл
            # ________________________

            # первая комната
            click_button("v_boy_start_1")  # центр зел
            click_button("napast")          # центр зел.
            click_button("avtoboy")           # центр смеш
            click_button("ok")
            time.sleep(2)

            #вторая комната
            click_button("v_boy_centr")    #прав общ
            click_button("napast_prav")     #прав общ.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # третья комната
            click_button("v_boy_centr")   #прав. красн.
            click_button("napast_prav")     #прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # четвёртая комната
            click_button("v_boy_centr")      #центр красн
            click_button("napast")            #центр красн
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # пятая комната
            click_button("v_boy_end_1")        # лев красн
            click_button("napast_lev")            #лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # точка сохранения 1
            click_button("tochka_sohran")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            # шестая комната
            click_button("v_boy_start_2")       # центр зел
            click_button("napast")                 # центр зел.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # седьмая комната
            click_button("v_boy_centr")           # прав общ
            click_button("napast_prav")              # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # восьмая комната
            click_button("v_boy_centr")       # прав син
            click_button("napast_prav")         # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # девятая комната
            click_button("v_boy_centr")     #центр зел
            click_button("napast")            #центр син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # десятая комната
            click_button("v_boy_end_2")
            click_button("napast_prav")        #прав общ
            click_button("avtoboy")             #прав син
            click_button("ok")
            time.sleep(2)

            # точка сохранения 2
            click_button("tochka_sohran_2")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            #____________________________________________
            #ВТОРОЙ ЦИКЛ
            #_____________________________________________

            # первая комната второй цикл
            click_button("v_boy_start_1")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")  # центр смеш
            click_button("ok")
            time.sleep(2)

            # вторая комната второй цикл
            click_button("v_boy_centr")  # прав общ
            click_button("napast_prav")  # прав общ.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # третья комната второй цикл
            click_button("v_boy_centr")  # лев. красн.
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # четвёртая комната второй цикл
            click_button("v_boy_centr")  # центр красн
            click_button("napast")  # центр красн
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # пятая комната второй цикл
            click_button("v_boy_end_1")  # прав красн
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # точка сохранения 3
            click_button("tochka_sohran")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            # шестая комната второй цикл
            click_button("v_boy_start_2")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # седьмая комната второй цикл
            click_button("v_boy_centr")  # прав общ
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # восьмая комната второй цикл
            click_button("v_boy_centr")  # прав син
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # девятая комната второй цикл
            click_button("v_boy_centr")  # центр зел
            click_button("napast")  # центр син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # десятая комната второй цикл
            click_button("v_boy_end_2")
            click_button("napast_prav")  # прав общ
            click_button("avtoboy")  # прав син
            click_button("ok")
            time.sleep(2)

            # точка сохранения 4
            click_button("tochka_sohran_2")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            ########################################################
            # _________________________
            # третий цикл
            # ________________________

            # первая комната третий цикл
            click_button("v_boy_start_1")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")  # центр смеш
            click_button("ok")
            time.sleep(2)

            # вторая комната третий цикл
            click_button("v_boy_centr")  # лев общ
            click_button("napast_lev")  # лев общ.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # третья комната третий цикл
            click_button("v_boy_centr")  # лев. красн.
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # четвёртая комната третий цикл
            click_button("v_boy_centr")  # центр красн
            click_button("napast")  # центр красн
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # пятая комната третий цикл
            click_button("v_boy_end_1")  # лев красн
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # точка сохранения 5
            click_button("tochka_sohran")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            # шестая комната третий цикл
            click_button("v_boy_start_2")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # седьмая комната третий цикл
            click_button("v_boy_centr")  # лев общ
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # восьмая комната третий цикл
            click_button("v_boy_centr")  # прав син
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # девятая комната третий цикл
            click_button("v_boy_centr")  # центр зел
            click_button("napast")  # центр син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # десятая комната третий цикл
            click_button("v_boy_end_2")
            click_button("napast_prav")  # прав общ
            click_button("avtoboy")  # прав син
            click_button("ok")
            time.sleep(2)

            # точка сохранения 6
            click_button("tochka_sohran_2")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            # ____________________________________________
            # четвёртый ЦИКЛ
            # _____________________________________________

            # первая комната четвёртый цикл
            click_button("v_boy_start_1")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")  # центр смеш
            click_button("ok")
            time.sleep(2)

            # вторая комната четвёртый цикл
            click_button("v_boy_centr")  # прав общ
            click_button("napast_prav")  # прав общ.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # третья комната четвёртый цикл
            click_button("v_boy_centr")  # лев. красн.
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # четвёртая комната четвёртый цикл
            click_button("v_boy_centr")  # центр красн
            click_button("napast")  # центр красн
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # пятая комната четвёртый цикл
            click_button("v_boy_end_1")  # прав красн
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # точка сохранения 7
            click_button("tochka_sohran")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)

            # шестая комната четвёртый цикл
            click_button("v_boy_start_2")  # центр зел
            click_button("napast")  # центр зел.
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # седьмая комната четвёртый цикл
            click_button("v_boy_centr")  # прав общ
            click_button("napast_prav")  # прав син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # восьмая комната четвёртый цикл
            click_button("v_boy_centr")  # лев син
            click_button("napast_lev")  # лев син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # девятая комната четвёртый цикл
            click_button("v_boy_centr")  # центр зел
            click_button("napast")  # центр син
            click_button("avtoboy")
            click_button("ok")
            time.sleep(2)

            # десятая комната четвёртый цикл
            click_button("v_boy_end_2")
            click_button("napast_prav")  # прав общ
            click_button("avtoboy")  # прав син
            click_button("ok")
            time.sleep(2)

            # точка сохранения 8
            click_button("tochka_sohran_2")
            time.sleep(3)
            click_button("zabrat")
            time.sleep(5)


            pass
        else:

            time.sleep(0.5)
except Exception as e:
    print(f"\nПроизошла ошибка: {e}")
finally:
    keyboard.unhook_all()
    print("Скрипт завершён.")

# # Основная функция «человеческого клика»: движение + пауза + клик + пауза
# def human_move_click(x, y, *,
#                      base_duration=0.12,          # базовая длительность движения мыши
#                      duration_variance=0.04,      # разброс длительности (имитация разной скорости)
#                      pause_base=2.0,              # базовая пауза после клика
#                      pause_variance=0.8,           # разброс паузы
#                      button='left',                # кнопка мыши (по умолчанию левая)
#                      clicks=1,                     # количество кликов
#                      micro_pause_range=(0.2, 0.45), # короткая пауза перед кликом (микро-задержка)
#                      jitter_enabled=True,          # включать ли джиттер (случайное смещение)
#                      max_jitter=5                  # максимальное смещение в пикселях
#                      ):