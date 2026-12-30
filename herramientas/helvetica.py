"""Saca la Helvetica negrita del Mac a tipos/HelveticaBold-local.ttf, que es la que usan los letreros de las escenas (Blender no sabe abrir la segunda letra de un .ttc). Es de Apple: se saca en cada Mac y no va en el repo."""
import struct
from pathlib import Path

S = Path("/System/Library/Fonts/Helvetica.ttc").read_bytes()
SAL = Path(__file__).resolve().parent.parent / "tipos/HelveticaBold-local.ttf"
i = struct.unpack(">I", S[16:20])[0]  # la segunda de la colección es la negrita
n = struct.unpack(">H", S[i + 4:i + 6])[0]
T = [struct.unpack(">4sIII", S[i + 12 + 16 * k:i + 28 + 16 * k]) for k in range(n)]
cab, cuerpo, pos = S[i:i + 12], b"", 12 + 16 * n
for t, suma, de, largo in T:
    cab += struct.pack(">4sIII", t, suma, pos + len(cuerpo), largo)
    cuerpo += S[de:de + largo] + b"\0" * (-largo % 4)
SAL.write_bytes(cab + cuerpo)
print("la Helvetica de los letreros, sacada de este Mac")
