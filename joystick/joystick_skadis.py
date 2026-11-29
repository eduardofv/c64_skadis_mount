# Soporte IKEA Skadis para joystick arcade (vertical, palanca al frente, cable abajo)
# Uso: Blender -b -P joystick_skadis.py -- <salida.blend> [dir_renders]
#
# Sistema de coordenadas (mm, 1 BU = 1 mm), vista de montaje:
#   y = 0  -> cara frontal del tablero Skadis (el tablero ocupa y in [0, BOARD_T])
#   -y     -> hacia el espectador;  +z arriba;  x horizontal (0 = centro del joystick)
#   z = 0  -> cara superior del piso (el joystick apoya aqui)
import bpy, bmesh, math, sys, os, re, zipfile
import numpy as np
from mathutils import Matrix, Vector

# ----------------------------------------------------------------- parametros
# Joystick (medidas reales con calibrador; la malla del 3MF mide 100 x 100 x 50)
JOY_W, JOY_H, JOY_T = 99.0, 99.0, 49.0   # ancho (x), alto (z), grosor (y)
JOY_R = 21.6             # radio de las esquinas de la silueta (malla: 21.8)
BTN_X, BTN_Z = 29.7, 19.8                # centro de los botones (desde el centro / desde abajo)
BTN_RIM_D = 28.0         # aro exterior del boton (27-28)
BTN_CLR = 2.0            # holgura radial del recorte del labio alrededor del aro
STICK_Z = 64.35          # centro de la palanca desde abajo
GROM_D, GROM_L = 14.0, 16.0              # pasacables
GROM_BACK = 14.7         # del centro del agujero del cable a la espalda
CABLE_D = 6.0
CLR_X = 1.0              # holgura por lado
CLR_Y = 1.5              # holgura total en el grosor
SRC_3MF = os.path.join(
    os.path.dirname(os.path.abspath(__file__)) if os.path.isfile(__file__) else os.getcwd(),
    "joystick.3mf")

# Skadis
BOARD_T = 5.0
SLOT_W, SLOT_H = 5.0, 15.0
PITCH_X, ROW_Z = 40.0, 20.0     # columnas cada 40, filas cada 20 escalonadas 20
Z0 = 21.5                       # centro de la fila k=0 (relativo al piso)

# Pegs (misma geometria que los soportes de la C64)
TAB_W = 4.4
NECK_H = 5.0
NECK_L = BOARD_T + 0.5
FINGER_T = 3.5
FINGER_DROP = 8.0
PIN_H = 6.0
PIN_L = BOARD_T

# Cuerpo
PLATE_T = 8.0
PLATE_TOP = 72.0
FLOOR_T = 6.0
LIP_T, LIP_H = 4.0, 15.0        # labio frontal y topes laterales
SIDE_T = 4.0
BACK_CHAMFER = 3.0              # entre piso y placa (cabe en el chaflan trasero de la carcasa)
LIP_CHAMFER = 1.5               # entre piso y labio (cabe en el redondeo frontal, R3)
SLOT_D = 17.0                   # hueco del pasacables
SLOT_FRONT_W = 17.0             # ancho de la ranura hacia el frente (8 = ojo de cerradura)
CORNER_R = 4.0                  # esquinas verticales delanteras
BEVEL = 0.6
BED = 115.0                     # Monoprice Select Mini

# Rieles con ganchos (piezas aparte)
RAIL_COLS = (-40.0, 40.0)
HOOK_ROW, PIN_ROW = 2, 0
RAIL_TOP = 64.0                 # techo del canal: el cuerpo descansa aqui sobre el riel
WING_W, WING_T = 3.5, 3.0       # ala de la seccion en L
WING_Y = -2.8                   # cara del ala que mira al tablero
RAIL_CLR = 0.2                  # holgura por lado entre riel y canal

PRINT_ORIGIN = (-130.0, 0.0, -300.0)
ORANGE, BLUE, GREEN = (0.95, 0.45, 0.1, 1), (0.15, 0.5, 0.9, 1), (0.3, 0.7, 0.35, 1)

# derivados
X_IN = JOY_W / 2 + CLR_X
X_OUT = X_IN + SIDE_T
Y_IN = -(PLATE_T + JOY_T + CLR_Y)        # cara interior del labio
Y_OUT = Y_IN - LIP_T
JOY_BACK = -(PLATE_T + CLR_Y / 2)        # espalda del joystick, centrado en su holgura
GROM_Y = JOY_BACK - GROM_BACK

# ----------------------------------------------------------------- utilidades (de c64_skadis.py)
def slot_bottom(k):
    return Z0 + ROW_Z * k - SLOT_H / 2

def link(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)

def get_coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c

def extrude(name, pts, axis, a, b):
    """Extruye un perfil 2D a lo largo de `axis` entre a y b.
    axis 'x': pts=(y,z);  'y': pts=(x,z);  'z': pts=(x,y)."""
    f = {"x": lambda p, t: (t, p[0], p[1]), "y": lambda p, t: (p[0], t, p[1]),
         "z": lambda p, t: (p[0], p[1], t)}[axis]
    bm = bmesh.new()
    A = [bm.verts.new(f(p, a)) for p in pts]
    B = [bm.verts.new(f(p, b)) for p in pts]
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def box(name, x0, x1, y0, y1, z0, z1):
    return extrude(name, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x0, x1)

def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def cyl(name, cx, cy, r, axis, a, b, n=64):
    return extrude(name, arc(cx, cy, r, 0, 360, n)[:-1], axis, a, b)

def bake(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)

def boolean(base, others, op, keep=False):
    for t in others:
        m = base.modifiers.new("b", 'BOOLEAN')
        m.operation, m.solver, m.object = op, 'EXACT', t
    bake(base)
    if not keep:
        for t in others:
            bpy.data.objects.remove(t)
    return base

def clone(src, name, offset=(0, 0, 0)):
    me = src.data.copy()
    me.transform(Matrix.Translation(offset))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def bevel(ob, width=BEVEL):
    backup = ob.data.copy()
    m = ob.modifiers.new("bevel", 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit = width, 2, 'ANGLE', math.radians(40)
    m.harden_normals = False
    bake(ob)
    if non_manifold(ob) or shells(ob) != 1:
        print(f"[{ob.name}] bevel produjo geometria invalida; se omite")
        ob.data = backup
    else:
        bpy.data.meshes.remove(backup)

def non_manifold(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    n = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    return n

def shells(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    seen, n = set(), 0
    for v in bm.verts:
        if v in seen:
            continue
        n += 1
        st = [v]
        while st:
            q = st.pop()
            if q in seen:
                continue
            seen.add(q)
            st += [e.other_vert(q) for e in q.link_edges]
    bm.free()
    return n

def volume(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    v = abs(bm.calc_volume()) if bm.faces else 0.0
    bm.free()
    return v

def overlap(a, b, offset=(0, 0, 0)):
    """Volumen (mm3) de la interseccion de a (desplazado) con b."""
    t = boolean(clone(a, "tmp", offset), [b], 'INTERSECT', keep=True)
    v = volume(t)
    bpy.data.objects.remove(t)
    return v

# ----------------------------------------------------------------- joystick de referencia
def load_joystick():
    """Lee la malla del 3MF y la lleva a posicion de montaje con las medidas reales.
    En el 3MF la cara de los botones es y=-25 y la pared del cable z=-50: ya coincide."""
    t = zipfile.ZipFile(SRC_3MF).read("3D/3dmodel.model").decode()
    V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', t), float)
    F = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', t), int)
    lo, hi = V.min(0), V.max(0)
    s = np.array([JOY_W, JOY_T, JOY_H]) / (hi - lo)
    print(f"Joystick: malla {hi - lo} -> escala {s.round(3)}")
    V = (V - [(lo[0] + hi[0]) / 2, hi[1], lo[2]]) * s + [0, JOY_BACK, 0]
    me = bpy.data.meshes.new("Joystick_shell")
    me.from_pydata(V.tolist(), [], F.tolist())
    ob = bpy.data.objects.new("Joystick_shell", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def make_hardware():
    """Referencias APROXIMADAS: solo el diametro del aro y el pasacables son datos del usuario."""
    yf = JOY_BACK - JOY_T
    out = []
    for s in (-1, 1):
        out.append(cyl(f"REF_button_rim_{s}", s * BTN_X, BTN_Z, BTN_RIM_D / 2, "y", yf - 3, yf + 1))
        out.append(cyl(f"REF_button_{s}", s * BTN_X, BTN_Z, 10, "y", yf - 8, yf))
    out.append(cyl("REF_stick_shaft", 0, STICK_Z, 5, "y", yf - 35, yf + 1))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=17.5,
                              matrix=Matrix.Translation((0, yf - 45, STICK_Z)))
    me = bpy.data.meshes.new("REF_stick_ball"); bm.to_mesh(me); bm.free()
    ball = bpy.data.objects.new("REF_stick_ball", me)
    bpy.context.scene.collection.objects.link(ball)
    out.append(ball)
    out.append(cyl("REF_grommet", 0, GROM_Y, GROM_D / 2, "z", -GROM_L, 1))
    out.append(cyl("REF_cable", 0, GROM_Y, CABLE_D / 2, "z", -70, -GROM_L + 1, 32))
    return out

def joystick_solids(shell, hardware):
    """Solidos para comprobar choques: envolvente convexa de la carcasa + herrajes."""
    bm = bmesh.new()
    for co in {tuple(round(c, 3) for c in v.co) for v in shell.data.vertices}:
        bm.verts.new(co)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("hull"); bm.to_mesh(me); bm.free()
    hull = bpy.data.objects.new("hull", me)
    bpy.context.scene.collection.objects.link(hull)
    assert non_manifold(hull) == 0, "la envolvente del joystick no es cerrada"
    return [hull] + hardware

# ----------------------------------------------------------------- piezas
def make_body():
    r = CORNER_R
    foot = ([(X_OUT, 0), (-X_OUT, 0)] + arc(-X_OUT + r, Y_OUT + r, r, 180, 270, 8)
            + arc(X_OUT - r, Y_OUT + r, r, 270, 360, 8))
    body = extrude("Body", foot, "z", -FLOOR_T, LIP_H)
    # placa, con las esquinas superiores achaflanadas
    c = 6
    plate = extrude("plate", [(-X_OUT, 0), (X_OUT, 0), (X_OUT, PLATE_TOP - c), (X_OUT - c, PLATE_TOP),
                              (-X_OUT + c, PLATE_TOP), (-X_OUT, PLATE_TOP - c)], "y", -PLATE_T, 0)
    boolean(body, [plate], 'UNION')
    # hueco: silueta del joystick (esquinas inferiores redondeadas) + holgura lateral
    cx = X_IN - JOY_R
    top = LIP_H + 5
    ang = math.degrees(math.asin((JOY_R - top) / JOY_R)) if top < JOY_R else 0
    pocket = (arc(-cx, JOY_R, JOY_R, 180 + ang, 270) + arc(cx, JOY_R, JOY_R, 270, 360 - ang))
    cut = extrude("pocket", pocket, "y", Y_IN, -PLATE_T)
    b, l = BACK_CHAMFER, LIP_CHAMFER
    for nm, tri in (("cb", [(-PLATE_T + 1, -1), (-PLATE_T + 1, b + 1), (-PLATE_T - b - 1, -1)]),
                    ("cl", [(Y_IN - 1, -1), (Y_IN + l + 1, -1), (Y_IN - 1, l + 1)])):
        boolean(cut, [extrude(nm, tri, "x", -X_OUT, X_OUT)], 'DIFFERENCE')
    boolean(body, [cut], 'DIFFERENCE')
    # ranura del pasacables, abierta al frente
    h, w = SLOT_D / 2, SLOT_FRONT_W / 2
    a = math.degrees(math.acos(min(1.0, w / h)))
    slot = arc(0, GROM_Y, h, -a, 180 + a, 48) + [(-w, Y_OUT - 1), (w, Y_OUT - 1)]
    cutters = [extrude("slot", slot, "z", -FLOOR_T - 1, LIP_H + 1)]
    # recortes del labio alrededor de los botones
    for s in (-1, 1):
        cutters.append(cyl(f"scallop{s}", s * BTN_X, BTN_Z, BTN_RIM_D / 2 + BTN_CLR, "y", Y_OUT - 1, Y_IN + 0.5, 96))
    boolean(body, cutters, 'DIFFERENCE')
    bevel(body)
    # canales de los rieles: abiertos por abajo, cerrados arriba
    k, t = RAIL_CLR, TAB_W / 2
    chans = []
    for xc in RAIL_COLS:
        prof = [(xc - t - k, 1), (xc - t - k, WING_Y - WING_T - k), (xc + t + WING_W + k, WING_Y - WING_T - k),
                (xc + t + WING_W + k, WING_Y + k), (xc + t + k, WING_Y + k), (xc + t + k, 1)]
        chans.append(extrude("chan", prof, "z", -FLOOR_T - 1, RAIL_TOP))
    boolean(body, chans, 'DIFFERENCE')
    body.name = body.data.name = "Body"
    return body

def make_rail(xc, name):
    """Espina + gancho + espiga (perfil plano de TAB_W) y ala lateral que retiene en el canal."""
    t = TAB_W / 2
    zh, zp, zb = slot_bottom(HOOK_ROW), slot_bottom(PIN_ROW), -FLOOR_T
    ys, yw = -RAIL_CLR, WING_Y - WING_T       # espalda de la espina / cara frontal del ala
    prof = [(yw, zb), (ys, zb),
            (ys, zp), (PIN_L - 0.8, zp), (PIN_L, zp + 0.8), (PIN_L, zp + PIN_H - 0.8),
            (PIN_L - 0.8, zp + PIN_H), (ys, zp + PIN_H),
            (ys, zh), (NECK_L, zh), (NECK_L, zh - FINGER_DROP + 1.5), (NECK_L + 1.5, zh - FINGER_DROP),
            (NECK_L + FINGER_T, zh - FINGER_DROP), (NECK_L + FINGER_T, zh + NECK_H - 1),
            (NECK_L + FINGER_T - 1, zh + NECK_H), (ys, zh + NECK_H),
            (ys, RAIL_TOP), (yw, RAIL_TOP)]
    rail = extrude(name, prof, "x", xc - t, xc + t)
    wing = box("wing", xc - t, xc + t + WING_W, yw, WING_Y, zb, RAIL_TOP)
    boolean(rail, [wing], 'UNION')
    rail.name = rail.data.name = name
    return rail

def make_tests(body):
    """Recortes del cuerpo: A = canal + techo (riel/Skadis), B = ranura + punta de labio + boton."""
    xc = RAIL_COLS[1]
    a = boolean(clone(body, "TestA"), [box("a", xc - 8, xc + 11, -PLATE_T - 1, 1, 40, PLATE_TOP + 1)], 'INTERSECT')
    b = boolean(clone(body, "TestB"), [box("b", -SLOT_D / 2 - 5, BTN_X, Y_OUT - 1, -PLATE_T - 4,
                                           -FLOOR_T - 1, LIP_H + 1)], 'INTERSECT')
    return a, b

def print_copy(srcs, name, rot, offset, coll):
    """Copia orientada para imprimir, centrada en offset (x,y), z>=0. srcs: [(obj, dx, dy)]."""
    bm = bmesh.new()
    for src, dx, dy in srcs:
        me = src.data.copy(); me.transform(rot)
        co = np.array([v.co[:] for v in me.vertices])
        lo, hi = co.min(0), co.max(0)
        me.transform(Matrix.Translation((dx - (lo[0] + hi[0]) / 2, dy - (lo[1] + hi[1]) / 2, -lo[2])))
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob["bed_x"] = offset
    return ob

def check(ob, n_shells=1):
    co = np.array([v.co[:] for v in ob.data.vertices])
    d = co.max(0) - co.min(0)
    nm, sh = non_manifold(ob), shells(ob)
    ok = all(d <= BED + 1e-6) and nm == 0 and sh == n_shells
    print(f"  {ob.name:14s} {d[0]:6.1f} x {d[1]:6.1f} x {d[2]:6.1f} mm   {'OK' if ok else 'ERROR'}   "
          f"non-manifold={nm}  solidos={sh}  vol={volume(ob) / 1000:.1f} cm3")
    return ok

def make_board():
    x0, x1, z0, z1 = -130, 130, -90, 150
    board = box("Skadis_board", x0, x1, 0, BOARD_T, z0, z1)
    bm = bmesh.new()
    for k in range(-6, 8):
        zc = Z0 + ROW_Z * k
        if zc - SLOT_H / 2 < z0 + 8 or zc + SLOT_H / 2 > z1 - 8:
            continue
        xc = (k % 2) * PITCH_X / 2 - 4 * PITCH_X
        while xc <= x1 - 8:
            if xc >= x0 + 8:
                r = bmesh.ops.create_cube(bm, size=1)["verts"]
                bmesh.ops.transform(bm, verts=r, matrix=Matrix.Translation((xc, BOARD_T / 2, zc)) @
                                    Matrix.Diagonal((SLOT_W, BOARD_T + 4, SLOT_H, 1)))
            xc += PITCH_X
    me = bpy.data.meshes.new("slots"); bm.to_mesh(me); bm.free()
    cut = bpy.data.objects.new("slots", me); bpy.context.scene.collection.objects.link(cut)
    return boolean(board, [cut], 'DIFFERENCE')

# ----------------------------------------------------------------- comprobaciones
def verify(body, rails, board, solids):
    E, bad = 0.05, []             # E: separacion para no comparar caras coplanares
    def test(label, v, tol=0.01):
        if v > tol:
            bad.append(f"{label}: {v:.2f} mm3")
    lift = LIP_H + 2
    path = [(0, 0, E + z) for z in range(0, int(lift) + 1)]
    path += [(0, -y, E + lift) for y in range(4, 72, 4)]
    for sx in (0, CLR_X - E, -CLR_X + E):           # centrado y recargado a cada lado
        for p in path:
            for s in solids:
                test(f"joystick {s.name} en {(sx, *p[1:])}", overlap(s, body, (sx, p[1], p[2])))
    for sy in (CLR_Y / 2 - E, -CLR_Y / 2 + E):      # recargado a la placa y al labio
        for z in range(0, int(lift) + 1):
            for s in solids:
                test(f"joystick {s.name} y={sy} z={z}", overlap(s, body, (0, sy, E + z)))
    for r in rails:
        for dz in (0, 10, 40, 69):                  # el riel entra al canal desde abajo
            test(f"{r.name}/cuerpo -{dz}", overlap(r, body, (0, 0, -E - dz)))
        test(f"{r.name}/tablero", overlap(r, board, (0, 0, E)))
        for dy in range(0, 12, 2):                  # insercion 9 mm mas arriba y caida
            test(f"{r.name}/tablero +9 y=-{dy}", overlap(r, board, (0, -dy, 9)))
        for dz in range(1, 9):
            test(f"{r.name}/tablero +{dz}", overlap(r, board, (0, 0, dz)))
        # control: el ala si retiene (jalando el riel hacia el tablero debe chocar)
        if overlap(r, body, (0, 1.0, -E)) < 1:
            bad.append(f"{r.name}: el ala no retiene en el canal")
    # control: el labio si retiene al joystick hacia el frente sin levantarlo
    if overlap(solids[0], body, (0, -3, E)) < 1:
        bad.append("el labio no retiene al joystick")
    print("  Choques:", "ninguno" if not bad else "")
    for b in bad:
        print("   -", b)
    return not bad

# ----------------------------------------------------------------- escena
def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 0.001
    s.unit_settings.length_unit = 'MILLIMETERS'
    return s

def look_at(cam, loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def render(scene, cam, path, show, xray=False, ortho=None, hide=()):
    for c in bpy.data.collections:
        c.hide_render = c.name not in show
    for o in bpy.data.objects:
        o.hide_render = any(o.name.startswith(h) for h in hide)
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    scene.display.shading.show_xray = xray
    scene.display.shading.xray_alpha = 0.45
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

def export_stl(ob, path):
    bpy.ops.object.select_all(action='DESELECT')
    loc = ob.location.copy(); ob.location = (0, 0, 0)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.context.view_layer.update()
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)
    ob.select_set(False); ob.location = loc
    # reimportar y comparar medidas
    bpy.ops.wm.stl_import(filepath=path)
    t = bpy.context.selected_objects[0]
    a = np.array([v.co[:] for v in t.data.vertices]); b = np.array([v.co[:] for v in ob.data.vertices])
    same = np.allclose(np.ptp(a, 0), np.ptp(b, 0), atol=0.01)
    print(f"  STL {os.path.basename(path)}: {np.ptp(a, 0).round(1)} mm, "
          f"{len(t.data.polygons)} triangulos, {'OK' if same else 'NO COINCIDE'}")
    me = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(me)
    return same

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_blend = os.path.abspath(argv[0] if argv else "joystick_skadis_mount.blend")
    render_dir = os.path.abspath(argv[1]) if len(argv) > 1 else None

    scene = setup_scene()
    cp, cprint, cref = get_coll("Preview"), get_coll("Print"), get_coll("BedRef")

    shell, hw = load_joystick(), make_hardware()
    body = make_body()
    rails = [make_rail(x, f"Rail_{'LR'[i]}") for i, x in enumerate(RAIL_COLS)]
    ta, tb = make_tests(body)
    board = make_board()

    print("\nPiezas para imprimir (cama max %.0f mm):" % BED)
    flat = Matrix.Rotation(math.radians(-90), 4, 'Y')      # cara x- del riel sobre la cama
    flat = Matrix.Rotation(math.radians(90), 4, 'Z') @ flat
    I = Matrix.Identity(4)
    items = [(print_copy([(body, 0, 0)], "PRINT_Body", I, 0, cprint), 1, ORANGE),
             (print_copy([(rails[0], 0, 0)], "PRINT_Rail_x2", flat, 130, cprint), 1, BLUE),
             (print_copy([(tb, 0, 8), (ta, 0, -30)], "PRINT_Test", I, 260, cprint), 2, GREEN)]
    ok = True
    for i, (ob, n, col) in enumerate(items):
        ob.color = col
        ok &= check(ob, n)
        ob.location = Vector(PRINT_ORIGIN) + Vector((ob["bed_x"], 0, 0))
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=BED / 2)
        me = bpy.data.meshes.new(f"bed_{i}"); bm.to_mesh(me); bm.free()
        bed = bpy.data.objects.new(f"Bed115_{i}", me); bed.location = ob.location + Vector((0, 0, -0.5))
        cref.objects.link(bed); bed.color = (0.3, 0.3, 0.3, 1)
    bpy.data.objects.remove(ta); bpy.data.objects.remove(tb)

    solids = joystick_solids(shell, hw)
    ok &= verify(body, rails, board, solids)
    bpy.data.objects.remove(solids[0])
    if not ok:
        raise SystemExit("ERROR: alguna comprobacion fallo")

    for ob, col in ([(body, ORANGE), (board, (0.85, 0.85, 0.82, 1)), (shell, (0.2, 0.2, 0.22, 1))]
                    + [(r, BLUE) for r in rails] + [(h, (0.8, 0.15, 0.15, 1)) for h in hw]):
        link(ob, cp); ob.color = col
    for h in hw:
        if "grommet" in h.name or "cable" in h.name or "shaft" in h.name:
            h.color = (0.45, 0.45, 0.48, 1)

    base = os.path.splitext(out_blend)[0]
    for (ob, _, _), suf in zip(items, ("body", "rail", "test")):
        ok &= export_stl(ob, f"{base}-{suf}.stl")
    if not ok:
        raise SystemExit("ERROR: un STL no coincide con su pieza")

    txt = bpy.data.texts.new("joystick_skadis.py")
    txt.write(open(__file__ if "__file__" in globals() else sys.argv[sys.argv.index("-P") + 1]).read())

    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'OBJECT'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.show_cavity = True
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 88
    scene.render.resolution_x, scene.render.resolution_y = 1400, 1000
    scene.world = bpy.data.worlds.new("w"); scene.world.color = (0.9, 0.9, 0.92)
    camd = bpy.data.cameras.new("cam"); camd.clip_end = 10000; camd.lens = 40
    cam = bpy.data.objects.new("Camera", camd); scene.collection.objects.link(cam); scene.camera = cam

    if render_dir:
        os.makedirs(render_dir, exist_ok=True)
        P = lambda n: os.path.join(render_dir, n)
        joy = ("Joystick", "REF_")
        look_at(cam, (-230, -380, 190), (0, -30, 35)); render(scene, cam, P("01_preview.jpg"), {"Preview"})
        look_at(cam, (0, -500, 35), (0, 0, 35)); render(scene, cam, P("02_front.jpg"), {"Preview"}, ortho=230)
        look_at(cam, (500, -35, 35), (0, -35, 35))
        render(scene, cam, P("03_side_xray.jpg"), {"Preview"}, xray=True, ortho=210)
        look_at(cam, (-170, -270, 190), (0, -30, 25)); render(scene, cam, P("04_body.jpg"), {"Preview"}, hide=joy)
        look_at(cam, (-150, 260, 110), (0, -15, 30))
        render(scene, cam, P("05_back_rails.jpg"), {"Preview"}, hide=joy + ("Skadis",))
        look_at(cam, (0, -30, -400), (0, -30, 0))
        render(scene, cam, P("06_bottom.jpg"), {"Preview"}, ortho=170, hide=("Skadis", "REF_cable"))
        o = Vector(PRINT_ORIGIN); look_at(cam, o + Vector((130, -360, 280)), o + Vector((130, 0, 15)))
        render(scene, cam, P("07_print.jpg"), {"Print", "BedRef"})

    scene.display.shading.show_xray = False
    for c in bpy.data.collections:
        c.hide_render = False
    for o in bpy.data.objects:
        o.hide_render = False
    scene.render.filepath = "//"          # no guardar rutas absolutas en el .blend
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print("Guardado:", out_blend)

main()
