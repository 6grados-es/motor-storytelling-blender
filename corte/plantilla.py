"""Los tres números del corte que comparten la onda y los tramos. El resto, en onda.py."""
PLANO_MIN = 0.41        # s: un plano más corto, con salto del bruto, es un parpadeo
CORTE_DISTINTO = 0.8    # s: una frase o una repetición; por debajo son bordes
AUDIO_POR_SELLOS = "aresample=async=1:min_hard_comp=0.010:first_pts=0"  # el audio con los sellos de tiempo del fichero: los segundos son los de la imagen
