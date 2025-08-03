from vpython import *
import random

# Setup canvas
scene = canvas(title="", width=800, height=600, background=vector(0.95, 0.95, 1), center=vector(0, 0, 0))
scene.forward = vector(-3, -3, -3)
scene.userspin = True
scene.userzoom = True
scene.autoscale = False

#light sources for even illumination
scene.ambient = color.gray(0.2)
scene.lights = []
distant_light(direction=vec(1, 1, 1), color=color.white)
distant_light(direction=vec(-1, -0.5, -1), color=color.gray(0.5))
output_panel = wtext()
scene.append_to_caption("\n\n")

#face colors
colors = {
    'U': vector(1, 1, 1),
    'D': vector(1, 1, 0.2),
    'F': vector(0.2, 1, 0.2),
    'B': vector(0.4, 0.6, 1),
    'L': vector(1, 0.6, 0.1),
    'R': vector(1, 0.1, 0.1)
}

cubelets = []
move_queue = []
move_history = []
is_animating = False

# cubelet
class Cubelet:
    def __init__(self, pos, color_faces):
        self.body = box(pos=pos, size=vector(0.95, 0.95, 0.95), color=color.gray(0.3), shininess=0.9)
        self.stickers = []
        face_directions = {
            'U': (vector(0, 0.5, 0), vector(0.9, 0.01, 0.9)),
            'D': (vector(0, -0.5, 0), vector(0.9, 0.01, 0.9)),
            'F': (vector(0, 0, 0.5), vector(0.9, 0.9, 0.01)),
            'B': (vector(0, 0, -0.5), vector(0.9, 0.9, 0.01)),
            'L': (vector(-0.5, 0, 0), vector(0.01, 0.9, 0.9)),
            'R': (vector(0.5, 0, 0), vector(0.01, 0.9, 0.9))
        }
        for face, (offset, size) in face_directions.items():
            if face in color_faces:
                sticker = box(
                    pos=pos + offset * 1.02,
                    size=size,
                    color=color_faces[face],
                    shininess=1,
                    opacity=1
                )
                self.stickers.append(sticker)

    def rotate(self, axis, angle, origin):
        for part in [self.body] + self.stickers:
            part.rotate(angle=radians(angle), axis=axis, origin=origin)

#cube
for x in [-1, 0, 1]:
    for y in [-1, 0, 1]:
        for z in [-1, 0, 1]:
            if [x, y, z].count(0) < 3:
                faces = {}
                if y == 1: faces['U'] = colors['U']
                if y == -1: faces['D'] = colors['D']
                if z == 1: faces['F'] = colors['F']
                if z == -1: faces['B'] = colors['B']
                if x == -1: faces['L'] = colors['L']
                if x == 1: faces['R'] = colors['R']
                cubelets.append(Cubelet(vector(x, y, z), faces))

#face rotation
def rotate_face_animated(face, prime=False):
    global is_animating
    is_animating = True
    total_angle = -90 if prime else 90
    angle_step = 5
    steps = abs(total_angle) // angle_step

    axis_map = {
        'U': vector(0, 1, 0), 'D': vector(0, -1, 0),
        'F': vector(0, 0, 1), 'B': vector(0, 0, -1),
        'L': vector(-1, 0, 0), 'R': vector(1, 0, 0)
    }
    axis = axis_map[face]
    center = vector(0, 0, 0)

    affected = [c for c in cubelets if abs(dot(c.body.pos, axis) - 1) < 0.4]

    for _ in range(steps):
        rate(60)
        for c in affected:
            c.rotate(axis, angle_step if total_angle > 0 else -angle_step, center)

    is_animating = False

#move logic
def queue_moves(moves):
    move_queue.extend(moves)

def process_moves():
    if not is_animating and move_queue:
        move = move_queue.pop(0)
        face = move[0]
        prime = "'" in move
        rotate_face_animated(face, prime)

# to Scramble
def generate_scramble(length=20):
    moves = ['U', "U'", 'D', "D'", 'L', "L'", 'R', "R'", 'F', "F'", 'B', "B'"]
    scramble = []
    prev = ''
    for _ in range(length):
        move = random.choice(moves)
        while move[0] == prev:
            move = random.choice(moves)
        scramble.append(move)
        prev = move[0]
    return scramble

#scramble output
def on_scramble():
    if is_animating or move_queue:
        return
    scramble = generate_scramble()
    move_history.extend(scramble)
    output_panel.text += f"\n\n🔀 <b>Scramble:</b> <span style='color:blue'>{' '.join(scramble)}</span>"
    queue_moves(scramble)


#solved output
def on_solve():
    if is_animating or move_queue or not move_history:
        return
    inverse = []
    for move in reversed(move_history):
        if "'" in move:
            inverse.append(move[0])
        else:
            inverse.append(move + "'")
    output_panel.text += f"\n✅ <b>Solve:</b> <span style='color:green'>{' '.join(inverse)}</span>"
    queue_moves(inverse)
    move_history.clear()


#view rotation
def rotate_view(direction):
    f = scene.forward
    u = scene.up
    angle = radians(10)
    if direction == 'left':
        scene.forward = rotate(f, angle=angle, axis=u)
    elif direction == 'right':
        scene.forward = rotate(f, angle=-angle, axis=u)
    elif direction == 'up':
        right = cross(f, u)
        scene.forward = rotate(f, angle=angle, axis=right)
        scene.up = rotate(u, angle=angle, axis=right)
    elif direction == 'down':
        right = cross(f, u)
        scene.forward = rotate(f, angle=-angle, axis=right)
        scene.up = rotate(u, angle=-angle, axis=right)

scene.append_to_caption("\n\n")
scene.append_to_caption("📦  Controls  📦\n")
scene.append_to_caption("\n")

button(text=" Scramble ", bind=lambda _: on_scramble(), background=color.cyan)
scene.append_to_caption("  ")

button(text=" Solve ", bind=lambda _: on_solve(), background=color.green)
scene.append_to_caption("  ")

button(text=" View Left ", bind=lambda _: rotate_view('left'), background=color.orange)
scene.append_to_caption(" ")

button(text=" View Right ", bind=lambda _: rotate_view('right'), background=color.orange)
scene.append_to_caption(" ")

button(text=" View Up ", bind=lambda _: rotate_view('up'), background=color.orange)
scene.append_to_caption(" ")

button(text=" View Down ", bind=lambda _: rotate_view('down'), background=color.orange)
scene.append_to_caption("\n\n")

#output
scene.append_to_caption("\n📝 <b>Output:</b>\n")
output_panel = wtext(text="\n")

#to rn
def main_loop():
    while True:
        rate(120)
        process_moves()

main_loop()
