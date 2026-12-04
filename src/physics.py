"""Physique de plateforme facon Mario, utilisee uniquement dans les niveaux.

Unites : pixels de la carte, par image (60 images par seconde).
"""

# Course
WALK_SPEED = 2.0
RUN_SPEED = 2.6
ACCELERATION = 0.30
FRICTION = RUN_SPEED    # au sol, sans direction : arret net, pas de glissade
AIR_FRICTION = 0.10     # en l'air, direction lachee : on perd son elan
SKID = 0.50             # demi-tour

# Saut
JUMP_SPEED = 7.35
RUN_JUMP_SPEED = 7.65   # avec de l'elan on saute un peu plus haut
GRAVITY_HOLD = 0.31     # tant qu'on monte en gardant la touche : grand saut
GRAVITY = 0.85          # touche lachee ou en train de tomber : petit saut
MAX_FALL = 6.0
COYOTE_FRAMES = 5       # saut encore possible juste apres avoir quitte un bord
BUFFER_FRAMES = 6       # saut demande juste avant d'atterrir

# Boites du personnage (image de 32x32)
FEET_LEFT, FEET_RIGHT, FEET_HEIGHT = 8, 24, 12
HEAD = 4
BOTTOM = 32
SINK = 2            # les pieds s'enfoncent un peu dans le sol
STEP = 4            # tolerance pour se poser sur un sol


def reset(body):
    body.vx = 0.0
    body.vy = 0.0
    body.on_ground = False
    body.ground = None
    body.coyote = 0
    body.buffer = 0


def approach(value, target, step):
    if value < target:
        return min(value + step, target)
    return max(value - step, target)


def move_x(body, dx, blockades):
    """Deplacement horizontal, arrete par les murs (blockade)"""
    x, y = body.position
    new_x = x + dx
    head, bottom = y + HEAD, y + BOTTOM
    for wall in blockades:
        if not (head < wall.bottom and bottom > wall.top + STEP):
            continue
        if dx > 0 and x + FEET_RIGHT <= wall.left and new_x + FEET_RIGHT > wall.left:
            new_x = wall.left - FEET_RIGHT
            body.vx = 0.0
        elif dx < 0 and x + FEET_LEFT >= wall.right and new_x + FEET_LEFT < wall.right:
            new_x = wall.right - FEET_LEFT
            body.vx = 0.0
    if new_x < -FEET_LEFT:      # bord gauche de la carte
        new_x = -FEET_LEFT
        body.vx = 0.0
    body.position[0] = new_x


def step(body, direction, jump_held, jump_pressed, run, floors, blockades, ceilings):
    """Avance d'une image. Renvoie True si un saut vient de partir.

    floors : liste de (gauche, haut, droite, objet) sur lesquels on peut se poser.
    On les traverse par dessous.
    """
    # --- Horizontal : acceleration et elan ---
    max_speed = RUN_SPEED if run else WALK_SPEED
    if direction:
        if body.vx * direction < 0:
            body.vx = approach(body.vx, direction * max_speed, SKID)
        elif abs(body.vx) < max_speed:
            body.vx = approach(body.vx, direction * max_speed, ACCELERATION)
        elif body.on_ground:
            body.vx = approach(body.vx, direction * max_speed, FRICTION)
    else:
        body.vx = approach(body.vx, 0.0, FRICTION if body.on_ground else AIR_FRICTION)
    if body.vx:
        move_x(body, body.vx, blockades)

    # --- Declenchement du saut ---
    body.coyote = COYOTE_FRAMES if body.on_ground else max(body.coyote - 1, 0)
    body.buffer = BUFFER_FRAMES if jump_pressed else max(body.buffer - 1, 0)
    jumped = False
    if body.buffer and body.coyote:
        body.vy = -(RUN_JUMP_SPEED if abs(body.vx) > WALK_SPEED + 0.3 else JUMP_SPEED)
        body.buffer = body.coyote = 0
        jumped = True

    # --- Vertical : gravite ---
    gravity = GRAVITY_HOLD if body.vy < 0 and jump_held else GRAVITY
    body.vy = min(body.vy + gravity, MAX_FALL)
    x, y = body.position
    new_y = y + body.vy
    left, right = x + FEET_LEFT, x + FEET_RIGHT
    body.on_ground = False
    body.ground = None

    if body.vy < 0:
        # La tete cogne un plafond : on retombe tout de suite
        for roof in list(ceilings) + list(blockades):
            if left < roof.right and right > roof.left and y + HEAD >= roof.bottom - 1 and new_y + HEAD < roof.bottom:
                new_y = roof.bottom - HEAD
                body.vy = 0.0
    else:
        landing = None
        for floor in floors:
            floor_left, top, floor_right, _ = floor
            if left < floor_right and right > floor_left and y + BOTTOM <= top + STEP and new_y + BOTTOM >= top:
                if landing is None or top < landing[1]:
                    landing = floor
        if landing:
            new_y = landing[1] + SINK - BOTTOM
            body.vy = 0.0
            body.on_ground = True
            body.ground = landing[3]
            if not direction:
                body.vx = 0.0

    body.position[1] = new_y
    return jumped
