"""El `fcntl.flock` de Mac y Linux, hecho con lo que tiene Windows. El instalador lo copia al Python del motor, así que `import fcntl` funciona igual en los dos."""
import msvcrt
import time

LOCK_SH, LOCK_EX, LOCK_NB, LOCK_UN = 1, 2, 4, 8
SITIO = 0x7FFFFFF0  # un byte muy lejos del texto: el candado no estorba a quien lee el fichero


def flock(f, modo):
    fd = f if isinstance(f, int) else f.fileno()
    import os
    antes = os.lseek(fd, 0, os.SEEK_CUR)
    try:
        while True:
            os.lseek(fd, SITIO, os.SEEK_SET)
            try:
                msvcrt.locking(fd, msvcrt.LK_UNLCK if modo & LOCK_UN else msvcrt.LK_NBLCK, 1)
                return
            except OSError as e:
                if modo & LOCK_UN:
                    return
                if modo & LOCK_NB:
                    raise BlockingIOError(11, "ocupado") from e
                time.sleep(.2)
    finally:
        os.lseek(fd, antes, os.SEEK_SET)
