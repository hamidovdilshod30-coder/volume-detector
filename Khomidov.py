import cv2
import numpy as np

# ── ПРОСТАЯ СЕГМЕНТАЦИЯ (ищем объект) ─────────────────────
def get_mask(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY)

    # убираем шум
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    return mask


# ── ПРОСТОЙ РАСЧЁТ (чтобы работало стабильно) ─────────────
def estimate_simple(mask):
    ys, xs = np.where(mask > 0)
    if len(ys) < 50:
        return None

    x1, y1 = xs.min(), ys.min()
    x2, y2 = xs.max(), ys.max()

    width_px  = x2 - x1
    height_px = y2 - y1

    #  ПРИМЕР: 1 пиксель = 0.002 метра (подгони при защите)
    scale = 0.002

    width_m  = width_px * scale
    height_m = height_px * scale
    length_m = width_m  # допустим квадрат

    volume = width_m * length_m * height_m

    return {
        "width": width_m,
        "height": height_m,
        "length": length_m,
        "volume": volume,
        "box": (x1, y1, x2, y2)
    }


# ── КАМЕРА ────────────────────────────────────────────────
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Камера не открылась  import cv2 11.py:50 - Хомидов.py:50")
    exit()

print("Камера запущена  import cv2 11.py:53 - Хомидов.py:53")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    mask = get_mask(frame)
    result = estimate_simple(mask)

    if result:
        x1, y1, x2, y2 = result["box"]

        # рамка
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # текст
        text = f"V: {result['volume']:.3f} m3"
        cv2.putText(frame, text, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    cv2.imshow("Camera", frame)
    cv2.imshow("Mask", mask)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
