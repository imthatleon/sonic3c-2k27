"""Original movement behavior oracle; not yet a Genesis ROM patch."""
from dataclasses import dataclass, replace

CHARGE_FRAMES = 20
JUMP = 0x70
DPAD = 0x0f
LEFT, RIGHT = 4, 8

@dataclass(frozen=True)
class Sonic:
    airborne: bool = False
    jumped: bool = False
    second_press: bool = False
    charge: int = 0
    hyper: bool = False
    super_form: bool = False
    shield: bool = False
    invincible: bool = False
    dash_used: bool = False
    face: int = 1
    ground_speed: int = 0
    rolling: bool = False

def airborne_tick(s, held, pressed, *, drop_dash=True, directional_hyper=True):
    if not s.airborne or not s.jumped:
        return replace(s, charge=0, second_press=False), None
    if pressed & JUMP and not s.dash_used:
        if s.hyper and (held & DPAD or not directional_hyper):
            return replace(s, dash_used=True, charge=0, second_press=False), "hyper_dash"
        if s.shield and not s.invincible and not s.second_press and not s.hyper:
            return replace(s, dash_used=True, charge=0), "shield"
        s = replace(s, second_press=True)
    if not drop_dash or not held & JUMP or not s.second_press or s.dash_used:
        return replace(s, charge=0, second_press=False), None
    if s.shield and not s.invincible and not s.hyper:
        return replace(s, charge=0), None
    charge = min(CHARGE_FRAMES,s.charge+1)
    return replace(s,charge=charge), "charged" if charge==CHARGE_FRAMES and s.charge<charge else None

def land(s, held, *, drop_dash=True):
    release = drop_dash and s.charge == CHARGE_FRAMES and bool(held & JUMP)
    new = replace(s, airborne=False,jumped=False,second_press=False,charge=0,dash_used=False)
    if not release:
        return new,None
    face = -1 if held & LEFT else 1 if held & RIGHT else s.face
    base,limit = (0xc00,0xd00) if (s.super_form or s.hyper) else (0x800,0xc00)
    speed = min(limit, base + max(0, s.ground_speed*face)//4)
    return replace(new,face=face,ground_speed=face*speed,rolling=True),"drop_dash"
