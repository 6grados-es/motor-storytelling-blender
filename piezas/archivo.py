"""El archivo de cine, el pozo de los libros y el cine viejo: sitios imposibles a tamaño real (metros de verdad).

Escenas: bobinas, diez, lupa, diapos, proyector. Lo repetido es una malla con copias; cada malla lleva en «tinte» el color de cada cara, así cien latas o mil libros son un solo objeto.
"""
import numpy as np
from taller import *
from piezas import laton as Z
from piezas.munecos import padre, pega

ORO = "#C99A3B"
Z.METALES["oro"] = ("#E8B552", "#B5822E", "#3A240C")
Z.MONEDAS["oro"] = dict(r=.0102, g=.0020, cara="sol", m="oro")


# ── materiales ─────────────────────────────────────────────────────────
def obra(nombre, tex, mide=2.0, oscuro=1.0, satura=1.0, brillo=(.5, .9), hondo=.006, tinte=False, tono=None, metal=0.0, arruga=0.0, pelo=0.0):
    """Una textura fotografiada a escala de edificio: `mide` metros, `hondo` lo que sobresale el relieve. tinte: multiplica por el color de cada cara."""
    m, N, L, pon, cuenta, tramo, mezcla, final = Z._grafo(nombre)
    o = pon("TexCoord", sale=3)
    v = pon("Mapping", o, None, None, (1 / mide,) * 3)
    d = ACT / "texturas" / tex

    def im(k):
        i = N.new("ShaderNodeTexImage")
        i.image = D.images.load(str(d / f"{k}.jpg"), check_existing=True)
        if k != "color":
            i.image.colorspace_settings.name = "Non-Color"
        i.projection, i.projection_blend = "BOX", .15
        L.new(v, i.inputs[0])
        return i.outputs[0]
    c = pon("HueSaturation", None, satura, oscuro, 1, im("color"))
    # nada es de un color parejo: manchas grandes de años
    c = pon("HueSaturation", None, 1, tramo(pon("TexNoise", o, Scale=.45, Detail=4), .3, .7, .72, 1.12), 1, c)
    if tono:
        c = pon("VectorMath", c, tono, aj=dict(operation="MULTIPLY"))
    if tinte:
        c = pon("VectorMath", c, pon("Attribute", aj=dict(attribute_name="tinte")), aj=dict(operation="MULTIPLY"))
    h = im("altura" if (d / "altura.jpg").exists() else "rugoso")
    if arruga:  # pliegues de tela usada, distintos en cada copia
        az = pon("ObjectInfo", sale=5)
        w = pon("VectorMath", o, pon("CombineXYZ", cuenta("MULTIPLY", az, 9), cuenta("MULTIPLY", az, 23), 0))
        h = cuenta("ADD", h, cuenta("MULTIPLY", pon("TexNoise", pon("Mapping", w, None, (0, 0, .4), (1, 1, 2.2)), Scale=5, Detail=3), arruga))
        c = pon("HueSaturation", None, 1, tramo(az, 0, 1, .72, 1.15), 1, c)
    k = dict(Sheen_Weight=pelo, Sheen_Roughness=.35, Sheen_Tint=(1, .45, .35, 1)) if pelo else {}
    return final(Base_Color=c, Roughness=tramo(im("rugoso"), 0, 1, *brillo), Metallic=metal, Normal=pon("Bump", Strength=.6, Distance=hondo, Height=h), **k)


def chapa(nombre="chapa", rugoso=(.24, .52), color=None, metal=1.0):
    """Metal de años, del color de cada cara: manchas, roce y polvo."""
    m, N, L, pon, cuenta, tramo, mezcla, final = Z._grafo(nombre)
    o, az = pon("TexCoord", sale=3), pon("ObjectInfo", sale=5)
    v = pon("VectorMath", o, pon("CombineXYZ", az, cuenta("MULTIPLY", az, 3.7), cuenta("MULTIPLY", az, 1.9)))
    n, f = pon("TexNoise", v, Scale=7, Detail=7, Roughness=.68), pon("TexNoise", v, Scale=90, Detail=3)
    c = rgb(color) if color else pon("Attribute", aj=dict(attribute_name="tinte"))
    return final(Base_Color=pon("HueSaturation", None, 1, tramo(n, .3, .75, 1.1, .45), 1, c), Metallic=metal, Roughness=cuenta("ADD", tramo(n, .3, .7, *rugoso), tramo(f, .3, .7, 0, .08)))


def pinta(nombre, color=None, rugoso=.6, brilla=None, fuerza=1.0, borde=1.0):
    """Color liso (o el de cada cara). Con `brilla`, da luz: el número se anima con luce()."""
    m, N, L, pon, cuenta, tramo, mezcla, final = Z._grafo(nombre)
    if brilla:
        v = pon("Value", aj=dict(name="luz"))
        v.default_value = fuerza
        if borde != 1:  # un globo de cristal: más vivo en el centro que en el canto
            v = cuenta("MULTIPLY", v, tramo(pon("LayerWeight", .5, sale=1), .1, .95, 1, borde))
        return final(Base_Color=(0, 0, 0, 1), Roughness=.6, Emission_Color=rgb(brilla), Emission_Strength=v)
    return final(Base_Color=rgb(color) if color else pon("Attribute", aj=dict(attribute_name="tinte")), Roughness=rugoso)


def luce(m, *claves):
    """La luz de un material a lo largo del tiempo: (segundo, fuerza)…"""
    s = m.node_tree.nodes["luz"].outputs[0]
    for t, v in claves:
        s.default_value = v
        s.keyframe_insert("default_value", frame=1 + t * FPS)
    for c in curvas(m.node_tree.animation_data.action):
        for p in c.keyframe_points:
            p.interpolation = "LINEAR"


def bruma(L_, color, fuerza, desde=0):
    """El aire: con la distancia, todo se va hacia un color. Se llama al FINAL de la escena. No es humo de verdad: no cuesta nada."""
    for m in D.materials:
        if not m.use_nodes or m.users == 0:
            continue
        m.cycles.emission_sampling = "NONE"
        t = m.node_tree
        s = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not s or not s.inputs[0].links:
            continue
        a = s.inputs[0].links[0].from_socket
        N = lambda x, **k: (lambda n: ([setattr(n, q, v) for q, v in k.items()], n)[1])(t.nodes.new("ShaderNode" + x))
        c, r, p, e, x = N("CameraData"), N("MapRange", clamp=True), N("Math", operation="POWER"), N("Emission"), N("MixShader")
        r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = desde, desde + L_ * 4, 0, 4
        t.links.new(c.outputs["View Distance"], r.inputs[0])
        p.inputs[0].default_value = math.exp(-1)
        t.links.new(r.outputs[0], p.inputs[1])
        e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), fuerza
        t.links.new(p.outputs[0], x.inputs[0])
        t.links.new(e.outputs[0], x.inputs[1])
        t.links.new(a, x.inputs[2])
        t.links.new(x.outputs[0], s.inputs[0])


def fondo(color="#4A3826", fuerza=.1):
    q = bpy.context.scene.cycles  # medido: aquí solo cuentan las muestras (40 → 10 s la foto, 24 → 5 s) y, limpias, no se distinguen. TOPE=40 para quitarle el tope
    q.max_bounces, q.diffuse_bounces, q.glossy_bounces = 4, 2, 2
    q.samples = min(q.samples, int(os.environ.get("TOPE", 24)))
    w = bpy.context.scene.world
    w.use_nodes = True
    w.node_tree.nodes.clear()
    b, o = w.node_tree.nodes.new("ShaderNodeBackground"), w.node_tree.nodes.new("ShaderNodeOutputWorld")
    b.inputs[0].default_value, b.inputs[1].default_value = rgb(color), fuerza
    w.node_tree.links.new(b.outputs[0], o.inputs[0])


def sol(hacia, w=10, k=3900, ancho=.6):
    """La tarde: rayos paralelos en la dirección `hacia`."""
    l = D.lights.new("sol", "SUN")
    l.energy, l.color, l.angle = w, kelvin(k), math.radians(ancho)
    o = D.objects.new("sol", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(hacia).to_track_quat("-Z", "Y").to_euler()
    return o


# ── formas: muchas piezas en una sola malla ────────────────────────────
class Pieza:
    """Se le van metiendo cajas, tornos y recortes, cada uno con su material y su tinte, y al final es UNA malla que se copia."""

    def __init__(s, nombre):
        s.nombre, s.V, s.F, s.M, s.S, s.T, s.n, s.mats = nombre, [], [], [], [], [], 0, []

    def mete(s, V, F, mat, tinte=(1, 1, 1), suave=False, en=(0, 0, 0), gira=None):
        V = np.asarray(V, float)
        if gira is not None:
            V = V @ np.array(Euler([math.radians(a) for a in gira]).to_matrix()).T
        if mat not in s.mats:
            s.mats.append(mat)
        s.V.append(V + np.asarray(en, float))
        s.F += [[i + s.n for i in f] for f in F]
        s.M += [s.mats.index(mat)] * len(F)
        s.S += [suave] * len(F)
        s.T += [(*tinte, 1)] * len(F)
        s.n += len(V)
        return s

    def caja(s, tam, en, mat, tinte=(1, 1, 1), r=0, gira=None):
        """`en` = centro de la base. r: canto matado."""
        a, b, c = tam[0] / 2, tam[1] / 2, tam[2]
        if not r:
            V = [(x * a, y * b, z * c) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        else:
            def anillo(e, z):
                p, q = a - e, b - e
                return [(-p + r, -q, z), (p - r, -q, z), (p, -q + r, z), (p, q - r, z), (p - r, q, z), (-p + r, q, z), (-p, q - r, z), (-p, -q + r, z)]
            V = anillo(r, 0) + anillo(0, r) + anillo(0, c - r) + anillo(r, c)
            F = [tuple(range(7, -1, -1)), tuple(range(24, 32))] + [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(3) for i in range(8)]
        return s.mete(V, F, mat, tinte, False, en, gira)

    def torno(s, perfil, en, mat, tinte=(1, 1, 1), n=24, gira=None, estira=(1, 1)):
        an = np.arange(n) * 2 * np.pi / n
        V = [(r * math.cos(a) * estira[0], r * math.sin(a) * estira[1], z) for r, z in perfil for a in an]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(perfil) - 1) for j in range(n)]
        F += [tuple(range(n - 1, -1, -1)), tuple(range((len(perfil) - 1) * n, len(perfil) * n))]
        return s.mete(V, F, mat, tinte, True, en, gira)

    def objeto(s, o, mat, tinte=(1, 1, 1), suave=True):
        """Un recorte (o cualquier objeto de Blender) con sus biseles; el objeto desaparece."""
        bpy.context.view_layer.update()
        g = bpy.context.evaluated_depsgraph_get()
        me = D.meshes.new_from_object(o.evaluated_get(g), depsgraph=g)
        me.transform(o.matrix_world)
        s.mete([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat, tinte, suave)
        D.meshes.remove(me)
        D.objects.remove(o)
        return s

    def malla(s, angulo=40):
        me = D.meshes.new(s.nombre)
        me.from_pydata(np.concatenate(s.V).tolist(), [], s.F)
        for m in s.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.array(s.M, "i"))
        me.polygons.foreach_set("use_smooth", np.array(s.S, bool))
        a = me.attributes.new("tinte", "FLOAT_COLOR", "FACE")
        a.data.foreach_set("color", np.array(s.T, "f").ravel())
        me.set_sharp_from_angle(angle=math.radians(angulo))
        return me


def lin(h, v=1.0):
    return tuple(v * x for x in rgb(h)[:3])


def arco(ancho, recto, n=20, pies=0, alza=None):
    """El contorno de un hueco con arco de medio punto (o rebajado, con `alza`), de abajo a la izquierda a abajo a la derecha."""
    r, a = ancho / 2, alza or ancho / 2
    return [(-r, pies)] + [(-r * math.cos(math.pi * i / n), recto + a * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(r, pies)]


# ── gente ──────────────────────────────────────────────────────────────
def figura(en=(0, 0, 0), gira=0, alto=1.75, sombrero=False, paso=.0):
    """Alguien de espaldas, con abrigo oscuro. Sin cara: es una silueta que da la medida."""
    n = f"figura{sombrero}{paso}"
    me = D.meshes.get(n)
    if not me:
        p, ab, pi = Pieza(n), pinta("abrigo", "#15110E", .85), pinta("piel", "#6B4A36", .6)
        p.torno([(.03, .42), (.215, .43), (.205, .70), (.175, 1.0), (.17, 1.12), (.20, 1.30), (.205, 1.40), (.16, 1.455), (.085, 1.49), (.062, 1.51), (.02, 1.515)], (0, 0, 0), ab, n=28, estira=(1, .62))
        p.torno([(.05, 1.46), (.05, 1.60)], (0, 0, 0), pi, n=16)
        for s in (-1, 1):
            p.torno([(.004, -.03), (.014, -.02), (.016, .012), (.004, .03)], (s * .078, .0, 1.625), pi, n=10)
        p.torno([(.01, 1.535), (.055, 1.55), (.078, 1.60), (.082, 1.65), (.074, 1.70), (.045, 1.74), (.01, 1.755)], (0, 0, 0), pinta("pelo", "#0E0A08", .7), n=20, estira=(.92, 1.08))
        for s in (-1, 1):
            p.torno([(.02, .72), (.043, .76), (.05, 1.0), (.058, 1.25), (.062, 1.38), (.045, 1.45), (.01, 1.47)], (s * .195, 0, 0), ab, n=14, gira=(0, s * -5, 0))
            p.torno([(.05, .05), (.055, .25), (.07, .46)], (s * .085, s * paso, 0), ab, n=14)
            p.caja((.09, .27, .07), (s * .085, s * paso + .03, 0), ab, r=.02)
        if sombrero:
            p.torno([(.01, 1.685), (.155, 1.69), (.16, 1.70), (.095, 1.71), (.088, 1.79), (.06, 1.81), (.01, 1.80)], (0, 0, 0), ab, n=24)
        me = p.malla(50)
    o = obj("figura", me, None, en, (0, 0, gira))
    o.scale = (alto / 1.75,) * 3
    return o


# ── el archivo de cine ─────────────────────────────────────────────────
VANO, PASILLO, ALTO_E = 4.0, 2.15, 9.2  # de pilar a pilar, del centro al canto de las baldas, y lo que suben las estanterías
LATAS = [("#B9B2A4", 5), ("#8E877A", 5), ("#A89468", 3), (ORO, 1.6), ("#6B6459", 3), ("#CFC8B8", 2), ("#7A5F3A", 2)]


def _tapa(R, g):
    return [(R * .02, 0), (R * .22, 0), (R * .25, g * .10), (R * .60, g * .10), (R * .64, 0), (R * .88, 0), (R * .92, g * .16), (R * .985, g * .16), (R, g * .08), (R, g * .45), (R * .975, g * .47), (R * .975, g)]


_plato_bobina = {}


def _rueda_cine(R):
    """La cara de una bobina de cine: plato con cinco agujeros."""
    if R not in _plato_bobina:
        o = recorte("cara", [Z._circulo(R, 40), Z._circulo(R * .09, 10), *[Z._circulo(R * .235, 16, R * .57 * math.cos(a), R * .57 * math.sin(a)) for a in [math.pi / 2 + 2 * math.pi * i / 5 for i in range(5)]]], .006, None, r=.0018)
        bpy.context.view_layer.update()
        g = bpy.context.evaluated_depsgraph_get()
        me = D.meshes.new_from_object(o.evaluated_get(g), depsgraph=g)
        _plato_bobina[R] = ([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        D.objects.remove(o)
    return _plato_bobina[R]


def estante(semilla, chap, mad, rollo):
    """Un vano de estantería de 9,2 m de alto lleno de latas y bobinas, de cara a −y, centrado en x."""
    z, p = random.Random(semilla), Pieza(f"estante{semilla}")
    W, H, T, hondo = VANO - .62, .46, .035, .46
    col = lambda: lin(z.choices([c for c, _ in LATAS], [w for _, w in LATAS])[0], z.uniform(.75, 1.1))
    filas = int(ALTO_E / H)
    p.caja((W, .04, ALTO_E), (0, hondo + .02, 0), mad, (.35, .35, .35))
    for f in range(filas + 1):
        p.caja((W, hondo, T), (0, hondo / 2, f * H), mad, r=.004)
    for k in range(5):
        p.caja((T, hondo - .01, ALTO_E), ((k - 2) * (W - T) / 4, hondo / 2, 0), mad, r=.004)
    w = (W - T) / 4
    for f in range(filas):
        for k in range(4):
            x0, y0 = (k - 2) * w + T / 2, f * H + T
            hueco = w - T
            modo = z.choices("cbpl", [5, 2.4, 3, 1.4])[0]
            if modo in "cb":
                for i in (0, 1):
                    R = z.uniform(.178, .195)
                    x = x0 + hueco * (.26 + .48 * i) + z.gauss(0, .008)
                    if z.random() < .05:
                        continue
                    t, lad = col(), 90 - z.uniform(3, 9)
                    if modo == "b" or z.random() < .12:
                        gi = (lad, z.uniform(0, 72), 0)
                        for dy, c in ((.0, t), (.035, t)):
                            V, F = _rueda_cine(.19)
                            M = Euler((math.radians(lad), 0, 0)).to_matrix() @ Euler((0, 0, math.radians(gi[1]))).to_matrix()
                            p.mete(np.asarray(V) @ np.array(M).T, F, chap, c, True, (x, .035 + dy, y0 + .195))
                        p.torno([(.01, 0), (.165, 0), (.165, .026), (.01, .026)], (x, .065, y0 + .195), rollo, n=28, gira=(lad, 0, 0))
                    else:
                        p.torno([(r, -h) for r, h in _tapa(R, .045)], (x, .03 + z.uniform(0, .02), y0 + R + .002), chap, t, n=36, gira=(lad, 0, 0))
                        if z.random() < .5:  # la etiqueta de papel
                            p.torno([(.01, .0055), (R * .52, .0055), (R * .52, .001)], (x, .026, y0 + R + .002), rollo_papel(), lin("#D8C7A0", z.uniform(.6, 1)), n=20, gira=(lad, 0, 0))
            elif modo == "p":
                for i in (0, 1):
                    h = y0
                    for _ in range(z.randint(3, 8)):
                        R, g = z.uniform(.176, .195), z.choice((.040, .046, .052))
                        if h + g > y0 + H - T - .02:
                            break
                        p.torno([(r, g - q) for r, q in _tapa(R, g)][::-1], (x0 + hueco * (.26 + .48 * i) + z.gauss(0, .006), .20 + z.gauss(0, .010), h), chap, col(), n=32)
                        h += g + .001
            else:
                x = x0 + .03
                while x < x0 + hueco - .05:
                    p.torno([(r, .045 - q) for r, q in _tapa(.188, .045)][::-1], (x, .20 + z.gauss(0, .008), y0 + .19), chap, col(), n=32, gira=(0, 90 + z.gauss(0, .8), 0))
                    x += .05
    return p.malla(35)


def rollo_papel():
    return D.materials.get("etiqueta") or pinta("etiqueta", None, .9)


def _capitel(p, w, d, en, m, alto, basa=.42):
    """Pilar cuadrado con su basa y su capitel, hacia −y."""
    x, y, z = en
    p.caja((w, d, alto), (x, y, z), m, r=.02)
    for a, b, h, q in ((.10, .08, 0, basa * .55), (.05, .04, basa * .55, basa * .45), (.06, .05, alto - .55, .10), (.10, .08, alto - .22, .10), (.16, .12, alto - .12, .12)):
        p.caja((w + a, d + b, q), (x, y, z + h), m, r=.02)


def nave(vanos=46, atras=3, semilla=3):
    """El archivo: pasillo recto hacia el fondo (+y), estanterías a los dos lados, ventanas altas y bóveda. La luz entra por las ventanas de la izquierda."""
    z = random.Random(semilla)
    pie, yeso = obra("piedra", "marble_01", 3.4, .95, .55, (.5, .85), .01), obra("yeso", "worn_plaster_wall", 4.0, .8, .8, (.6, .95), .012)
    mad = obra("nogal", "smoked_walnut_veneer", 1.6, .55, .8, (.35, .65), .002, tinte=True)
    suelo = obra("suelo", "marble_01", 4.2, .5, .4, (.07, .30), .004)
    chap, rollo = chapa(metal=.55), pinta("rollo", "#17100C", .35)
    baldas = [estante(i, chap, mad, rollo) for i in range(3)]
    # el pilar, la cornisa y el muro con su ventana: un vano, mirando a −y
    v = Pieza("vano")
    _capitel(v, .56, .62, (-VANO / 2, .22, 0), pie, ALTO_E)
    for h, d, q in ((0, .10, .14), (.14, .20, .12), (.26, .34, .16), (.42, .26, .08)):
        v.caja((VANO, .6 + d, q), (0, .3 - d / 2 + .1, ALTO_E + h), pie, r=.02)
    y0, y1, r = ALTO_E + .5, ALTO_E + 4.6, 1.02
    hueco = [(x, y0 + .55 + y) for x, y in arco(2 * r, 1.9, 18)]
    o = recorte("muro", [[(-VANO / 2, y0), (VANO / 2, y0), (VANO / 2, y1), (-VANO / 2, y1)], hueco], .5, None, r=.03)
    o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, .45, 0)
    v.objeto(o, yeso, suave=False)
    o = recorte("marco", [[(x * 1.16, y0 + .43 + (y - y0 - .55) * 1.055) for x, y in hueco], hueco], .16, None, r=.03)
    o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, .17, 0)
    v.objeto(o, pie, suave=False)
    for x in (-.34, .34):  # los hierros de la ventana
        v.caja((.045, .05, 3.0), (x, .5, y0 + .5), mad, (.2, .2, .2))
    for h in (.7, 1.4, 2.1):
        v.caja((2 * r, .05, .045), (0, .5, y0 + .5 + h), mad, (.2, .2, .2))
    _capitel(v, .34, .3, (-VANO / 2, .12, y0), pie, 4.1, .2)
    vano = v.malla()
    # la bóveda: medio cañón con un arco de piedra en cada pilar y casetones
    b, R = Pieza("boveda"), PASILLO + .25
    n = 28
    an = [math.pi * i / n for i in range(n + 1)]
    b.mete([(R * math.cos(a), y, y1 + R * math.sin(a)) for y in (-VANO / 2, VANO / 2) for a in an], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], yeso, suave=True)
    for y, w, d in ((-VANO / 2, .5, .26), (-VANO / 4, .12, .10), (0, .12, .10), (VANO / 4, .12, .10)):
        V = [((R - q) * math.cos(a), y + e * w / 2, y1 + (R - q) * math.sin(a)) for q, e in ((-.02, -1), (d, -1), (d, 1), (-.02, 1)) for a in an]
        b.mete(V, [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(3) for i in range(n)], pie, suave=True)
    for a in (30, 60, 90, 120, 150):
        a = math.radians(a)
        b.caja((.10, VANO, .10), ((R - .05) * math.cos(a), 0, y1 + (R - .05) * math.sin(a) - .05), pie)
    bov = b.malla(30)
    cielo = pinta("cielo", brilla="#FFDCA8", fuerza=2.2)
    for i in range(-atras, vanos):
        y = i * VANO + VANO / 2
        for s in (-1, 1):
            g = (0, 0, 90 if s < 0 else -90)
            obj("vano", vano, None, (s * PASILLO, y, 0), g)
            obj("estante", baldas[z.randrange(3)], None, (s * PASILLO, y, 0), g)
        obj("boveda", bov, None, (0, y, 0))
    a, l = -atras * VANO, vanos * VANO
    me = D.meshes.new("suelo")
    me.from_pydata([(-4, a, 0), (4, a, 0), (4, l, 0), (-4, l, 0)], [], [(0, 1, 2, 3)])
    obj("suelo", me, suelo)
    # detrás de las ventanas, el cielo (solo se ve); y muros ciegos para que el sol no se cuele por donde no hay ventana
    for s in (-1, 1):
        me = D.meshes.new("cielo")
        x = s * (PASILLO + 1.6)
        me.from_pydata([(x, a, y0 - 1), (x, l, y0 - 1), (x, l, y1 + 1), (x, a, y1 + 1)], [], [(0, 1, 2, 3)])
        o = obj("cielo", me, cielo if s < 0 else pinta("cielo-d", brilla="#FFDCA8", fuerza=.5))
        o.visible_shadow = o.visible_diffuse = False
    # al fondo del todo, un ventanal que ciega
    o = recorte("ventanal", [[(-3, 0), (3, 0), (3, 18), (-3, 18)]], .02, pinta("ventanal", brilla="#FFE2B0", fuerza=5), (0, l - 1, 0), (90, 0, 0), r=.001)
    o.visible_diffuse = o.visible_shadow = False
    return dict(piedra=pie, chapa=chap, madera=mad)


def tarde(w=60, baja=64, hacia_fondo=16):
    """El sol entra por las ventanas altas de la izquierda y deja manchas de luz que se repiten hasta el fondo."""
    e = math.radians(baja)
    for i in range(3):  # lo que rebota arriba: una luz larga y suave que baja de la bóveda, más del lado de las ventanas
        l = foco((-1.2, 2 + i * 14, 12.6), (.5, 2 + i * 14, 0), 420, 2.2, 5400, alto=13, nombre="boveda-luz")
        l.visible_camera = l.visible_glossy = False
        for q, w_ in ((-1, 75), (1, 105)):
            l = foco((-q * .3, 2 + i * 14, 5.5), (q * 3, 2 + i * 14, 3.6), w_, 12, 5200, alto=4, nombre="estantes-luz")
            l.visible_camera = l.visible_glossy = False
    return sol((math.cos(e), math.sin(math.radians(hacia_fondo)), -math.sin(e)), w, 5200)


def brillo(en, a, w, tam, k=4800):
    """Una tela blanca que solo ve el metal: sin ella el oro sale pardo."""
    l = foco(en, a, w, tam, k, nombre="brillo")
    l.visible_diffuse = l.visible_transmission = l.visible_camera = False
    return l


def pedestal(en, m, ancho=.62, fondo_=.62, alto=1.02):
    p, m = Pieza("pedestal"), D.materials.get("caliza") or obra("caliza", "white_plaster_02", 1.1, 1.25, .5, (.5, .85), .004, tono=(1.0, .96, .90))
    for a, z, h in ((.20, 0, .14), (.10, .14, .07), (0, .21, alto - .42), (.06, alto - .21, .05), (.12, alto - .16, .06), (.20, alto - .10, .10)):
        p.caja((ancho + a, fondo_ + a, h), (0, 0, z), m, r=.012)
    return obj("pedestal", p.malla(), None, en)


def dorado():
    """Oro vivo, con poca pátina: se hace antes que las piezas de latón, que lo encuentran ya hecho."""
    for t in (.35, .55):
        Z.metal("oro", .20, .16, .6, t, f"oro-{t}")


def bobinaza(en, gira=0, cual="oro", d=.38):
    """Una bobina de cine de verdad, de 38 cm, de pie."""
    if "oro-0.35" not in D.materials:
        dorado()
    b = Z.bobina(.06, en, gira, cual, .86)
    b.scale = (d / .06,) * 3
    return b


def viaje(c, donde, mira_, lente=24, f=2.8, enfoca=None, sube=0.0, alza=None):
    """La cámara, foto a foto: `donde(t)` y `mira_(t)` dicen dónde está y a dónde mira en el segundo t."""
    k = camara(donde(0), mira_(0), lente, f)
    k.data.clip_start, k.data.clip_end, k.data.shift_y = .03, 900, sube
    for n in range(-1, round(c.dura * FPS) + 2):
        t = n / FPS
        k.location = donde(t)
        k.rotation_euler = alza(t) if alza else (Vector(mira_(t)) - k.location).to_track_quat("-Z", "Y").to_euler()
        k.keyframe_insert("location", frame=1 + n)
        k.keyframe_insert("rotation_euler", frame=1 + n)
        k.data.dof.focus_distance = max(.05, (Vector((enfoca or mira_)(t)) - k.location).length)
        k.data.dof.keyframe_insert("focus_distance", frame=1 + n)
    ritmo(k, "LINEAR")
    return k


def oye(c, si_no, *formas):
    """El segundo de una cifra, la haya escrito la transcripción en número o en letra."""
    return min([t for t in (c.en(p, si_no=99) for p in formas) if t < 99] or [si_no])


def suave(a, b, t):
    u = min(1, max(0, (t - a) / max(1e-6, b - a)))
    return u * u * u * (u * (6 * u - 15) + 10)


def bobinas(c):
    """Vídeos. Editamos más de 500 al mes: una bobina en primer plano; la cámara se retira y es un archivo infinito."""
    m = nave()
    tarde()
    fondo("#5A4430", .16)
    pedestal((0, 0, 0), m["piedra"])
    b = bobinaza((0, 0, 1.02), 6)
    Z.gira_rueda(b, 0, c.dura, .22, "LINEAR")
    l = Z.lata(.064, .013, (.075, .17, 1.02), 0, "plata", True)
    l.scale, l.rotation_euler = (.40 / .064,) * 3, (math.radians(-8), 0, math.radians(-7))
    figura((.95, 13.5, 0), 4, paso=.12)
    foco((-1.5, -1.6, 2.6), (0, 0, 1.2), 30, .6, 5000, nombre="principal")
    foco((1.7, .9, 2.0), (0, 0, 1.2), 16, .5, 4300, nombre="contra")
    brillo((-1.3, -2.4, 2.9), (0, 0, 1.2), 90, 1.8)
    t5 = min(oye(c, c.dura * .56, "500", "quinientos"), c.dura * .75)
    t0 = min(.35, c.dura * .12)
    q = lambda t: math.exp(math.log(.80) + (math.log(5.6) - math.log(.80)) * (.03 * t / c.dura + .97 * suave(t0 * .3, t5 + .12, t))) + .28 * max(0, t - t5)
    k = lambda t: suave(t0 * .3, t5 + .12, t)
    viaje(c, lambda t: Vector((0, -q(t), 1.22 + .72 * k(t))), lambda t: Vector((0, 0, 1.27 + k(t) * 1.12)), 24, 2.8, lambda t: Vector((0, 0, 1.21)))
    bruma(62, "#E8C093", .21, 12)


def diez(c):
    """Te cobra 10 € por vídeo: una bobina en su pedestal y diez monedas a su lado."""
    m = nave(40, 2)
    tarde()
    fondo("#5A4430", .16)
    pedestal((0, 0, 0), m["piedra"], .92, .62)
    b = bobinaza((-.17, .02, 1.02), 10, "plata")
    Z.gira_rueda(b, 0, c.dura, .10, "LINEAR")
    p = Z.pila(10, "oro", (.24, -.05, 1.02), .0006, 4)
    p.scale = (9.2,) * 3
    t10 = oye(c, c.dura * .45, "10", "diez", "10€")
    Z.crece(p, max(.04, t10 - .5), min(c.dura - .3, max(t10 + .12, .75)), .035, .10)  # si «10» se dice nada más empezar, caen igual a la vista
    for o in Z.monedas_de(p):  # las que ya habían caído antes de empezar, están
        for q in curvas(o.animation_data.action):
            if q.data_path == "hide_render" and q.keyframe_points[0].co.x < 0:
                for h in q.keyframe_points:
                    h.co.y = 0
    brillo((-1.0, -2.2, 2.4), (.15, 0, 1.12), 110, 1.8)
    brillo((1.8, -1.2, 1.5), (.15, 0, 1.12), 40, .8)
    foco((-1.3, -1.2, 2.3), (.05, 0, 1.15), 44, .45, 5000, nombre="principal")
    foco((1.4, .8, 1.9), (.1, 0, 1.15), 14, .5, 4300, nombre="contra")
    rodada(c, (.02, -1.95, 1.46), (.03, 0, 1.42), 37, 2.8, (0, -.03, 1.12), empuje=.05).data.clip_end = 600
    bruma(62, "#E8C093", .21, 12)


# ── el pozo de los libros ──────────────────────────────────────────────
RADIO, PLANTA, GAJOS = 8.0, 4.0, 24
LIBROS = ["#5B3A26", "#3E2A1E", "#7A5230", "#6A2F22", "#C2A878", "#8C7A5A", "#4A4A36", "#2E2620", "#A3814F", "#D0BD98", "#54301F"]


def gajo(semilla, m):
    """Un gajo del anillo (15 grados) con su librería, su pasillo y su barandilla. El centro del pozo está en el origen y el gajo mira a +y."""
    z, p = random.Random(semilla), Pieza(f"gajo{semilla}")
    an = math.pi / GAJOS
    W = 2 * RADIO * math.tan(an)
    w = W - .36
    p.caja((W, .05, PLANTA), (0, RADIO + .42, 0), m["madera"], (.3, .3, .3))
    p.caja((w, .40, .22), (0, RADIO + .20, 0), m["madera"], r=.01)
    n = 8
    H = (PLANTA - .75) / n
    for f in range(n + 1):
        p.caja((w, .36, .035), (0, RADIO + .22, .22 + f * H), m["madera"], r=.005)
    for x in (-w / 2, 0, w / 2):
        p.caja((.04, .38, PLANTA - .5), (x, RADIO + .21, .1), m["madera"], r=.005)
    p.caja((W, .50, .26), (0, RADIO + .20, PLANTA - .54), m["madera"], (1.2, 1.2, 1.2), r=.02)
    _capitel(p, .30, .34, (-W / 2, RADIO + .10, 0), m["piedra"], PLANTA - .3, .3)
    for f in range(n):
        for s in (-1, 1):
            x, fin = (-w / 2 + .03, -.03) if s < 0 else (.03, w / 2 - .03)
            while x < fin - .05:
                if z.random() < .03:
                    x += z.uniform(.06, .25)
                    continue
                t, h, d = z.uniform(.022, .062), H * z.uniform(.60, .88), z.uniform(.19, .27)
                if x + t > fin:
                    break
                co = lin(ORO, .9) if z.random() < .035 else lin(z.choice(LIBROS), z.uniform(.7, 1.3))
                p.caja((t * .96, d, h), (x + t / 2, RADIO + .07 + d / 2 + z.uniform(0, .03), .255 + f * H), m["libro"], co, r=.004, gira=(0, z.choice((0, 0, 0, 0, 5)), 0))
                x += t
    # el pasillo que vuela, con su moldura, y la barandilla
    r1 = RADIO - .95
    def corona(ra, rb, z0, z1, mat, k=4, tin=(1, 1, 1)):
        a = [-an + 2 * an * i / k for i in range(k + 1)]
        V = [(r * math.sin(q), r * math.cos(q), h) for r, h in ((ra, z0), (rb, z0), (rb, z1), (ra, z1)) for q in a]
        F = [(e * (k + 1) + i, e * (k + 1) + i + 1, ((e + 1) % 4) * (k + 1) + i + 1, ((e + 1) % 4) * (k + 1) + i) for e in range(4) for i in range(k)]
        p.mete(V, F, mat, tin)
    corona(r1, RADIO + .5, -.22, 0, m["suelo"])
    corona(r1 - .08, r1 + .14, -.30, .05, m["piedra"])
    corona(r1 - .02, r1 + .10, .92, 1.02, m["piedra"])
    for i in range(6):
        q = -an + 2 * an * (i + .5) / 6
        p.torno([(.035, .05), (.055, .09), (.03, .16), (.06, .36), (.045, .55), (.026, .78), (.05, .86), (.05, .92)], ((r1 + .04) * math.sin(q), (r1 + .04) * math.cos(q), 0), m["piedra"], n=9)
    return p.malla(35)


def lupa(c):
    """Investigar a fondo temas: un pozo de libros sin fin y la cámara que cae hacia dentro, detrás de un farol."""
    m = dict(piedra=obra("piedra", "marble_01", 3.4, 1.0, .5, (.5, .85), .008), suelo=obra("losa", "marble_01", 2.6, .7, .5, (.25, .55), .004),
             madera=obra("nogal", "smoked_walnut_veneer", 1.6, .6, .85, (.35, .65), .002, tinte=True), libro=obra("piel", "brown_leather", .8, 3.2, .0, (.45, .8), .001, tinte=True))
    z, gs = random.Random(5), None
    gs = [gajo(i, m) for i in range(4)]
    globo, bronce = pinta("globo", brilla="#FFC063", fuerza=4), chapa("bronce", (.25, .45), ORO)
    q = Pieza("lampara")
    q.torno([(.06, 1.02), (.05, 1.05), (.02, 1.08), (.02, 1.22), (.05, 1.24)], (0, 0, 0), bronce, n=12)
    q.torno([(.02, 1.23), (.07, 1.26), (.095, 1.33), (.07, 1.40), (.02, 1.43)], (0, 0, 0), globo, n=16)
    lam = q.malla()
    N, r1 = 27, RADIO - .91
    for k in range(-2, N):
        for i in range(GAJOS):
            a = 360 / GAJOS * i
            obj("gajo", gs[z.randrange(4)], None, (0, 0, -k * PLANTA), (0, 0, a))
            if i % 4 == 2:
                b = math.radians(a + 180 / GAJOS)
                obj("lampara", lam, None, (-r1 * math.sin(b), r1 * math.cos(b), -k * PLANTA))
    for a, k, g in ((-62, 3, 30), (-96, 5, 0), (-75, 7, 60)):
        b = math.radians(a)
        figura((-(RADIO - .72) * math.sin(b), (RADIO - .72) * math.cos(b), -k * PLANTA), g, sombrero=k % 2 == 1)
    fondo("#5A4430", .04)
    e = math.radians(72)
    sol((math.cos(e), .12, -math.sin(e)), 13, 5000, 1.0)
    l = foco((-3, 1, 13), (1, 0, -10), 1000, 9, 5200, nombre="cielo")
    l.visible_camera = False
    obj("hondo", Pieza("hondo").caja((20, 20, .2), (0, 0, -N * PLANTA + 1), pinta("negro", "#000000")).malla())
    # el farol, que baja delante
    baja = lambda t: 2.2 * t + 1.5 * t * t
    p = padre("farol")
    q = Pieza("farol")
    q.torno([(.02, -.30), (.17, -.24), (.26, -.10), (.28, .02), (.22, .18), (.10, .27), (.02, .28)], (0, 0, 0), pinta("lumbre", brilla="#FFA800", fuerza=2.4, borde=.12), n=28)
    q.torno([(.02, .42), (.05, .36), (.13, .30), (.15, .25), (.14, .24), (.02, .27)], (0, 0, 0), bronce, n=24)
    q.torno([(.02, -.36), (.12, -.33), (.17, -.26), (.02, -.27)][::-1], (0, 0, 0), bronce, n=24)
    for i in range(6):
        g = 60 * i
        for k in range(8):
            t0, t1 = [math.radians(-58 + 118 * j / 8) for j in (k, k + 1)]
            x0, z0, x1, z1 = .30 * math.cos(t0), .30 * math.sin(t0), .30 * math.cos(t1), .30 * math.sin(t1)
            V = [(x, e * .009, z) for x, z in ((x0, z0), (x1, z1), (x1 * 1.05, z1 * 1.05), (x0 * 1.05, z0 * 1.05)) for e in (-1, 1)]
            q.mete(V, [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (6, 0, 1, 7), (0, 6, 4, 2), (1, 3, 5, 7)], bronce, gira=(0, 0, g))
    f = obj("farol", q.malla(), None)
    f.visible_shadow = False
    pega(p, f, obj("cuerda", Pieza("cuerda").caja((.022, .022, 60), (0, 0, .40), pinta("canamo", "#8A6E45", .9)).malla()))
    lz = D.lights.new("llama", "POINT")
    lz.energy, lz.color, lz.shadow_soft_size = 3600, kelvin(4500), .25
    lo = D.objects.new("llama", lz)
    bpy.context.scene.collection.objects.link(lo)
    lo.location, lo.parent = (0, 0, 0), p
    for n in range(-1, round(c.dura * FPS) + 2):
        t = n / FPS
        clave(p, t, location=(.10 * math.sin(1.7 * t), -.55 + .08 * math.sin(2.2 * t + 1), -5.2 - baja(t) * .93), rotation_euler=(.05 * math.sin(2.2 * t), .06 * math.sin(1.7 * t), .3 * t))
    ritmo(p, "LINEAR")
    viaje(c, lambda t: Vector((0, .55, 1.6 - baja(t))), lambda t: Vector((0, .55, -9 - baja(t))), 21, 5.6, lambda t: Vector((0, .5, -9 - baja(t))), -.12, lambda t: (0, 0, math.radians(-4 + 9 * t / c.dura)))
    bruma(24, "#0B0704", .10, 8)


# ── el cine ────────────────────────────────────────────────────────────
def butaca(m):
    p = Pieza("butaca")

    def cojin(w, h, g, r, en, gira):
        o = recorte("cojin", [redondo(w, h, r, 8)], g, None, r=g * .42)
        o.data.bevel_resolution = 4
        o.location, o.rotation_euler = en, [math.radians(x) for x in gira]
        p.objeto(o, m["terciopelo"])
    cojin(.55, .74, .13, .17, (0, 0, .82), (80, 0, 0))
    cojin(.52, .50, .14, .08, (0, .30, .47), (4, 0, 0))
    a = redondo(.555, .745, .17, 10)
    q = math.radians(80)
    for w in (-.040, .040):  # el ribete
        R = [Vector((x, y * math.cos(q) - w * math.sin(q), .82 + y * math.sin(q) + w * math.cos(q))) for x, y in a]
        p.objeto(Z.alambre("ribete", R, .0075, None, True, lados=2), m["ribete"])
    p.caja((.47, .03, .40), (0, -.075, .34), m["madera"], (1.3, 1.3, 1.3), r=.012, gira=(-10, 0, 0))
    for s in (-1, 1):
        p.caja((.055, .52, .62), (s * .30, .20, 0), m["madera"], (.6, .6, .6), r=.012)
        p.caja((.085, .56, .045), (s * .30, .20, .62), m["madera"], (1.5, 1.5, 1.5), r=.016)
    return p.malla(45)


def diapo(k, w=9.0):
    """La diapositiva k (0 a 3), sin una palabra: título en raya, renglones y un dibujo. Devuelve su padre (mira a −y, centrada) y sus materiales de luz, apagados."""
    h, e, ms = w * 9 / 16, padre(f"diapo{k}"), {}

    def tin(c):
        if c not in ms:
            ms[c] = pinta(f"luz{k}{c}", brilla=c, fuerza=0)
        return ms[c]
    papel_, tinta, oro, gris, barro = "#F0D6A6", "#2A1D13", "#D48A10", "#B7A27E", "#7C431C"
    p, capa = Pieza(f"diapo{k}"), [0]

    def plano(ps, c):
        capa[0] += 1
        p.mete([(x * w, -.002 * capa[0], y * h) for x, y in ps], [tuple(range(len(ps)))], tin(c))
    raya = lambda x, y, a, b, c: plano([(x, y), (x + a, y), (x + a, y + b), (x, y + b)], c)
    rueda = lambda x, y, r, a0, a1, c: plano([(x, y)] + [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)) * 9 / 16, y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)], c)
    raya(-.5, -.5, 1, 1, papel_)
    if k == 0:  # barras que suben
        raya(-.42, .30, .40, .085, tinta)
        for i, a in enumerate((.30, .26, .28, .18)):
            raya(-.42, .13 - i * .11, a, .035, gris)
        for i, a in enumerate((.18, .29, .42, .60)):
            raya(.06 + i * .092, -.36, .068, a, oro if i == 3 else barro)
        raya(.04, -.375, .39, .015, tinta)
    elif k == 1:  # el reparto
        raya(-.42, .30, .34, .085, tinta)
        rueda(-.20, -.10, .30, 90, 330, barro), rueda(-.20, -.10, .30, 330, 450, oro), rueda(-.20, -.10, .14, 0, 360, papel_)
        for i, a in enumerate((.32, .24, .28)):
            raya(.10, .06 - i * .16, .045, .08, (oro, barro, gris)[i]), raya(.165, .08 - i * .16, a * .8, .035, gris)
    elif k == 2:  # la foto grande con su pie
        raya(-.42, -.18, .84, .56, "#C9A66B")
        rueda(.18, .17, .11, 0, 360, "#FFF3D6")
        plano([(-.42, -.18), (.42, -.18), (.42, .0), (.30, .08), (.16, -.02), (-.02, .13), (-.18, -.02), (-.30, .06), (-.42, -.04)], barro)
        plano([(-.42, -.18), (.42, -.18), (.42, -.12), (.10, -.03), (-.16, -.13), (-.42, -.08)], tinta)
        raya(-.42, -.32, .46, .07, tinta), raya(-.42, -.42, .30, .035, gris)
    else:  # la línea que sube
        raya(-.42, .30, .28, .085, tinta)
        for i in range(4):
            raya(-.42, -.34 + i * .16, .84, .008, gris)
        q = [(-.40, -.30), (-.22, -.17), (-.06, -.21), (.12, .0), (.36, .20)]
        for (x0, y0), (x1, y1) in zip(q, q[1:]):
            d = Vector(((x1 - x0) * 16, (y1 - y0) * 9)).normalized() * .022
            n = (-d.y / 16 * 9, d.x)
            plano([(x0 - n[0], y0 - n[1]), (x1 - n[0], y1 - n[1]), (x1 + n[0], y1 + n[1]), (x0 + n[0], y0 + n[1])], oro)
        for x, y in q:
            rueda(x, y, .035, 0, 360, barro)
        rueda(.36, .20, .06, 0, 360, oro)
    o = obj("diapo", p.malla(), None)
    o.visible_diffuse = False
    # el marco
    q, g = Pieza("marco"), .16
    for a, b, x, y in ((w + 2 * g, g, 0, h / 2), (w + 2 * g, g, 0, -h / 2 - g)):
        q.caja((a, .24, b), (x, .06, y), D.materials["marco"], r=.03)
    for s in (-1, 1):
        q.caja((g, .24, h), (s * (w / 2 + g / 2), .06, -h / 2), D.materials["marco"], r=.03)
    q.caja((w + .1, .06, h + .1), (0, .12, -h / 2 - .05), D.materials["telon"])
    pega(e, o, obj("marco", q.malla(), None))
    l = foco((0, -.35, 0), (0, -5, -1.2), 1, w * .92, 4300, alto=h * .92, nombre=f"brillo{k}")
    l.parent = e
    l.visible_camera = l.visible_glossy = False
    l.data.spread = math.radians(150)
    return e, list(ms.values()), l


def prende(d, t, w, fuerza=1.7, ya=False):
    """La diapositiva d se enciende en el segundo t, con el titubeo de una bombilla vieja. `w`: lo que alumbra la sala."""
    pasos = [(-9, 1), (99, 1)] if ya else [(-9, 0), (-.034, 0), (0, .55), (.034, .25), (.10, 1), (99, 1)]
    for m in d[1]:
        luce(m, *[(t + a, fuerza * k) for a, k in pasos])
    for a, k in pasos:
        d[2].data.energy = w * k
        d[2].data.keyframe_insert("energy", frame=1 + (t + a) * FPS)
    for q in curvas(d[2].data.animation_data.action):
        for p in q.keyframe_points:
            p.interpolation = "LINEAR"


def sala_cine(semilla=4):
    """Un teatro viejo de piedra y yeso hecho cine: butacas de terciopelo, palcos, y un arco dentro de otro hasta la pantalla."""
    z = random.Random(semilla)
    m = dict(terciopelo=obra("terciopelo", "velour_velvet", .7, 1.0, 0, (.6, .9), .002, tono=lin("#8E2A20", 1.1), arruga=14, pelo=.5), madera=obra("nogal", "smoked_walnut_veneer", 1.2, .55, .8, (.3, .55), .002, tinte=True),
             piedra=obra("piedra", "marble_01", 3.4, .85, .55, (.5, .85), .01), yeso=obra("yeso", "worn_plaster_wall", 4.5, .75, .8, (.6, .95), .012), moqueta=obra("moqueta", "dirty_carpet", 1.6, .4, .6, (.8, 1), .006))
    m["ribete"] = pinta("ribete", "#4A120D", .7)
    m["oro"] = chapa("marco", (.3, .5), "#B98A38")
    pinta("telon", "#0A0706", .9)
    Y0, FONDO = -9.0, 15.0  # la fila de atrás y la boca del escenario
    alza = lambda y: max(0, (9.5 - y)) * .17
    # suelo en gradas
    s, b = Pieza("gradas"), butaca(m)
    y = Y0
    filas = []
    while y < 10.2:
        s.caja((18, .96, .3 + alza(y)), (0, y + .2, -.3), m["moqueta"], r=.015)
        filas.append(y)
        y += .95
    s.caja((18, 14, .3), (0, 17, -.3), m["moqueta"])
    obj("gradas", s.malla(), None)
    asientos = []
    for i, y in enumerate(filas):
        for k in range(-11, 12):
            x = k * .66 + (.33 if i % 2 else 0)
            o = obj("butaca", b, None, (x, y + .012 * x * x * .5, alza(y)), (z.gauss(0, .6), 0, x * .8 + z.gauss(0, .8)))
            asientos.append((x, y, o))
    # escenario
    e = Pieza("escenario")
    e.caja((18, 9, 1.1), (0, FONDO + 2.6, 0), m["madera"], (.7, .7, .7), r=.03)
    for k in range(-6, 7):
        e.caja((1.15, .05, .62), (k * 1.35, FONDO - 1.92, .22), m["madera"], (1.2, 1.2, 1.2), r=.02)
    e.caja((18, .16, .10), (0, FONDO - 1.92, 1.04), m["oro"], r=.03)
    obj("escenario", e.malla(), None)
    # arcos dentro de arcos
    for i in range(5):
        w, r, a = 13.2 - i * 1.05, 8.6 - i * .62, 3.4 - i * .30
        q = Pieza(f"arco{i}")
        ho = arco(w, r, 36, 0, a)
        o = recorte("arco", [[(-10, -.01), *ho, (10, -.01), (10, 16), (-10, 16)]], .55, None, r=.05)
        o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, FONDO + i * .85, 0)
        q.objeto(o, m["piedra"] if i % 2 == 0 else m["yeso"], suave=False)
        for g, dy, mat in ((.20, -.33, m["oro"]), (.42, -.30, m["piedra"])):
            f = arco(w + 2 * g, r, 36, 0, a + g)
            f0 = arco(w + (0 if g < .3 else .56), r, 36, 0, a + (0 if g < .3 else .28))
            o = recorte("moldura", [f + f0[::-1]], .12, None, r=.03)
            o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, FONDO + i * .85 + dy, 0)
            q.objeto(o, mat, suave=False)
        obj("arco", q.malla(), None)
    n = 420
    P = [(-7 + 14 * i / n, FONDO + 5.0 + .16 * math.sin(i * .36) + .05 * math.sin(i * .83 + 1), h) for h in (1.05, 12) for i in range(n + 1)]
    obj("cortina", Pieza("cortina").mete(P, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m["terciopelo"], suave=True).malla(80), None)
    # las paredes: pilares, arcos ciegos y palcos
    v, V = Pieza("lado"), 3.4
    _capitel(v, .62, .5, (-V / 2, .1, 0), m["piedra"], 9.4)
    v.caja((V, .3, 16), (0, .5, 0), m["yeso"])
    for y1, h in ((2.4, 2.9), (6.0, 2.2)):
        o = recorte("hueco", [[(-V / 2, y1 - .1), (V / 2, y1 - .1), (V / 2, y1 + 3.35), (-V / 2, y1 + 3.35)], [(x, y1 + .8 + y) for x, y in arco(2.0, h - 1.3, 14)]], .3, None, r=.04)
        o.rotation_euler, o.location = (math.radians(90), 0, 0), (0, .2, 0)
        v.objeto(o, m["piedra"], suave=False)
        v.caja((V - .3, .7, .16), (0, -.05, y1 + .45), m["piedra"], r=.04)
        v.caja((V - .5, .06, .7), (0, -.34, y1 + .6), m["terciopelo"], r=.02)
        v.caja((V - .4, .12, .08), (0, -.34, y1 + 1.28), m["oro"], r=.03)
    for h, d, q in ((0, .3, .16), (.16, .5, .14), (.30, .8, .2)):
        v.caja((V, d + .3, q), (0, .3 - d / 2, 9.4 + h), m["piedra"] if h != .16 else m["oro"], r=.03)
    globo = pinta("globo", brilla="#FFB450", fuerza=7)
    for h in (2.6,):
        v.torno([(.02, h), (.09, h + .1), (.13, h + .22), (.10, h + .36), (.02, h + .42)], (-V / 2, -.32, 0), globo, n=16)
        v.torno([(.02, h - .22), (.06, h - .16), (.03, h - .06), (.10, h), (.10, h + .03)], (-V / 2, -.32, 0), m["oro"], n=14)
    lado = v.malla()
    for i in range(8):
        for q in (-1, 1):
            yy = FONDO - .8 - i * V
            obj("lado", lado, None, (q * 7.6, yy, 0), (0, 0, 90 if q < 0 else -90))
            if i < 5:
                l = foco((q * 7.0, yy - q * V / 2, 3.1), (q * 6.0, yy - q * V / 2, 4.2), 26, .3, 3300, nombre="aplique")
    # el techo, de casetones
    t = Pieza("techo")
    t.caja((18, 30, .3), (0, 3, 13.6), m["yeso"])
    for i in range(12):
        t.caja((18, .4, .5), (0, FONDO - 1 - i * 2.4, 13.1), m["piedra"], r=.05)
    for k in range(-3, 4):
        t.caja((.4, 28, .35), (k * 2.3, 3, 13.25), m["piedra"], r=.05)
    obj("techo", t.malla(), None)
    m["alza"], m["asientos"], m["FONDO"] = alza, asientos, FONDO
    return m


def publico(m, sitios):
    """Gente sentada: cabezas y hombros contra la pantalla."""
    for i, (x, y) in enumerate(sitios):
        s = min(m["asientos"], key=lambda a: abs(a[0] - x) + 3 * abs(a[1] - y))
        figura((s[0], s[1] + .22, s[2].location.z - .34), 0, 1.72 + .05 * (i % 3))


PUBLICO = [(-2.6, 5.2), (-1.3, 7.1), (.1, 4.3), (1.4, 6.2), (2.7, 7.1), (-3.3, 8.0), (3.4, 5.2), (.6, 8.0), (-.8, 2.4), (2.0, 2.4)]


def diapos(c):
    """Presentaciones para los clientes: un cine viejo a oscuras; se enciende la pantalla."""
    m = sala_cine()
    F = m["FONDO"]
    d = diapo(0, 7.4)
    d[0].location = (0, F + 4.1, 4.25)
    t = min(.30, c.dura * .15)
    prende(d, t, 1500)
    publico(m, PUBLICO)
    figura((2.75, F - .9, 1.1), 24)
    foco((-6.5, -4, 11), (1, 9, 0), 1500, 1.2, 5000, nombre="tarde")
    fondo("#4A3826", .05)
    # al pie del escenario, detrás de quien presenta: la pantalla se le enciende encima. El plano general del teatro se guarda para `proyector`
    k = lambda t: suave(0, c.dura, t)
    viaje(c, lambda t: Vector((4.15 - .5 * k(t), F - 6.3 + .7 * k(t), 1.75)), lambda t: Vector((1.05 - .1 * k(t), F + 4, 4.35)), 27, 4, lambda t: Vector((2.75, F - .9, 2.4)))
    bruma(140, "#C99050", .06, 4)


def proyector(c):
    """Todos los días salen 2, 3, 4 slides: con cada número entra otra pantalla y se enciende, hasta cuatro en abanico."""
    m = sala_cine()
    F = m["FONDO"]
    w = 7.4
    n2, n3, n4 = [oye(c, c.dura * q, *p) for p, q in ((("2", "dos"), .42), (("3", "tres"), .55), (("4", "cuatro"), .68))]
    y = F + 1.2
    # dónde está cada pantalla cuando hay 1, 2, 3 o 4: (x, z, tamaño, giro a un lado, cabeceo). Las cuatro miran al mismo sitio: la butaca de quien ve el vídeo
    g, u, b = 19, 6.02, 3.46
    P = [[(0, 4.55, .92, 0, 0), (-2.02, 4.75, .54, g, 0), (-2.02, u, .54, g, 9), (-2.02, u, .54, g, 9)],
         [None, (2.02, 4.75, .54, -g, 0), (2.02, u, .54, -g, 9), (2.02, u, .54, -g, 9)],
         [None, None, (0, b, .54, 0, -9), (-2.02, b, .54, g, -9)],
         [None, None, None, (2.02, b, .54, -g, -9)]]
    ts = [-9, n2, n3, n4]
    for k in range(4):
        d = diapo(k, w)
        prende(d, (.0 if k == 0 else ts[k] + .02), 900 if k == 0 else 420, ya=k == 0)
        for n in range(-1, round(c.dura * FPS) + 2):
            t = n / FPS
            q = np.array(P[k][k], float)
            if k:  # entra desde detrás, por su lado
                q = q + (1 - suave(ts[k] - .22, ts[k] + .14, t)) * np.array([(-9 if q[0] < 0 else 9) if q[0] else 0, 0 if q[0] else -6.5, 0, 0, 0])
            for j in range(k + 1, 4):
                q = q + (np.array(P[k][j], float) - np.array(P[k][j - 1], float)) * suave(ts[j] - .22, ts[j] + .14, t)
            clave(d[0], t, location=(q[0], y + .15 * k + .01 * math.sin(3 * t + k), q[1] + .012 * math.sin(2 * t + k)), rotation_euler=(math.radians(q[4]), 0, math.radians(q[3])), scale=(q[2],) * 3)
        ritmo(d[0], "LINEAR")
    publico(m, PUBLICO)
    figura((2.75, F - .9, 1.1), 24)
    foco((-6.5, -4, 11), (1, 9, 0), 1500, 1.2, 5000, nombre="tarde")
    fondo("#4A3826", .05)
    viaje(c, lambda t: Vector((0, -4.6 + 1.0 * t / c.dura, 4.75)), lambda t: Vector((0, F + 4, 5.0)), 41, 4, lambda t: Vector((0, F, 4)))
    bruma(140, "#C99050", .06, 4)

