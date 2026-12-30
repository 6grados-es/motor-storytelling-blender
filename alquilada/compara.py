"""Las fotos de la prueba contra las del Mac:  compara.py CRUDAS DEL_MAC HOJA MOTOR F F F…
El Mac guarda las fotos ya sin parpadeo, así que a las de fuera se les pasa el mismo limpiador (`calma`) antes de comparar."""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.dont_write_bytecode = True
C, D, H, MOTOR = map(Path, sys.argv[1:5])
sys.path.insert(0, str(MOTOR))
import calma  # noqa: E402

F = [int(x) for x in sys.argv[5:]]
cv2.setNumThreads(2)
Q = {f: cv2.imread(str(C / f"{f:04d}.png")) for f in F}
r = []
for f in F[2:-2] or F:
    a, b = calma.calma(Q, f).astype(np.float32), cv2.imread(str(D / f"{f:04d}.png")).astype(np.float32)
    d = cv2.resize(a - b, (a.shape[1] // 16, a.shape[0] // 16), interpolation=cv2.INTER_AREA)  # por cuadros de 16: el grano se va y queda lo que de verdad cambia (luz, color, algo que falta)
    r.append((float(np.abs(a - b).mean()), [float(x) for x in (a - b).mean((0, 1))], int((np.abs(d).max(2) > 8).sum()), a, b, f))
media, peor = np.mean([x[0] for x in r]), max(r, key=lambda x: x[2])
color = np.mean([x[1] for x in r], 0)
print(f"\nContra las del Mac, {len(r)} fotos, en niveles de 255: diferencia media {media:.2f}, tono azul {color[0]:+.2f}, verde {color[1]:+.2f}, rojo {color[2]:+.2f}, y cuadros que cambian de verdad, {peor[2]} de {a.shape[0] * a.shape[1] // 256} en la peor (la {peor[5]}).")
# Medido el 27-12 con dos rodajes del Mac de la misma escena (haiku, a 8 y a 12 muestras): tono 0,02, y de 0 a 2 cuadros.
print("Mismo color y misma escena." if np.abs(color).max() < 1 and peor[2] <= 8 else "OJO: hay algo distinto de verdad (luz, color, textura o un tipo de letra). Mira la hoja antes de rodar más.")
x = np.abs(peor[3] - peor[4]).max(2, keepdims=True).repeat(3, 2) * 8
o = np.hstack([peor[3], peor[4], x]).clip(0, 255).astype(np.uint8)
for i, t in enumerate(("fuera", "Mac", "diferencia x8")):
    cv2.putText(o, t, (12 + i * peor[3].shape[1], 34), 0, 1, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.putText(o, t, (12 + i * peor[3].shape[1], 34), 0, 1, (255, 255, 255), 2, cv2.LINE_AA)
cv2.imwrite(str(H), o, [1, 92])
print("La hoja:", H)
