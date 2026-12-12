"""nexus/video/compose.py — çekim tanımlarını (ShotSpec) katmanlara ve karelere dönüştürür.

Her çekim için bir `Ctx` (zaman, kamera, ışık) ve z sırasına dizilmiş `Element` listesi kurulur.
Kareler zamanın saf fonksiyonudur: aynı istem + tohum her zaman aynı kareleri üretir.
Çekim geçişlerinde kısa bir çapraz geçiş (crossfade) yapılır.
"""

from __future__ import annotations

import random
from typing import Callable, List, Optional, Sequence, Tuple

from ..textutil import fold
from .actors import ActorGroup
from .canvas import Canvas, curve_table, scale_table
from .effects import (Aurora, Bubbles, Clouds, Confetti, Fire, Fireworks, Fog, Leaves, Lightning,
                      Rain, Rainbow, ShootingStars, Smoke, Snow, StormClouds, Wind)
from .graphics import BarChart, Countdown, Loading, Logo, Title
from .spec import ActorSpec, GraphicSpec, ShotSpec, VideoSpec
from .threed import Model3D
from .world import (City, Ctx, Desert, Element, Forest, Meadow, Mountains, Sea, Sky, SnowLand,
                    Space, Studio, Synthwave, Underwater, Volcano, ease, hash01)

XFADE = 0.35            # çekimler arası geçiş süresi (sn)
GROUND_KINDS = {"tree", "flower", "house", "car", "stickman", "robot", "cat", "dog", "ball", "train"}
SKY_ONLY = {"space", "underwater", "synthwave", "studio"}


class ShotRender:
    """Tek çekimin çizim bağlamı ve katmanları."""

    def __init__(self, spec: VideoSpec, shot: ShotSpec, index: int, notes: List[str]) -> None:
        self.shot = shot
        self.dur = max(0.2, shot.seconds or spec.seconds)
        self.style = spec.style
        w, h = spec.width, spec.height
        if not shot.has_content():
            text = spec.title or shot.text or "nexus-video"
            shot.graphics = [GraphicSpec(kind="title", text=text[:80], mode="fade")]
            notes.append("İstemde tanıdığım bir sahne öğesi yoktu; başlık kartı üretildi.")
        sky = self._pick_sky(shot)
        terrain = self._pick_terrain(shot, sky)
        c = Ctx(w, h, spec.seed + index * 7919, sky, terrain, spec.style)
        c.speed = spec.speed
        effects = set(shot.effects)
        if "storm" in effects:
            c.overcast = 0.85
        elif "rain" in effects or "fog" in effects:
            c.overcast = 0.5
        elif "snow" in effects:
            c.overcast = 0.3
        kinds = {a.kind for a in shot.actors}
        c.has_sun_actor = "sun" in kinds
        c.has_moon_actor = "moon" in kinds
        c.update(0.0, self.dur)
        self.ctx = c
        els: List[Element] = [Sky(c)]
        els.extend(self._terrain_elements(c, sky, terrain, shot))
        els.extend(self._effect_elements(c, shot))
        els.extend(self._actor_elements(c, shot, spec))
        self.model: Optional[Model3D] = None
        if shot.model3d:
            m = Model3D(c, shot.model3d, fold(shot.model3d), shot.model3d_color, shot.model3d_label,
                        shot.motions, shot.camera, self.dur, shot.explicit3d)
            notes.extend(n for n in m.notes if n not in notes)
            self.model = m
            els.append(m)
        overlay = bool(shot.sky or shot.terrain or shot.effects or shot.actors or shot.model3d)
        for g in shot.graphics:
            el = self._graphic(c, g, overlay)
            if el is not None:
                els.append(el)
        # z sırası (eşitlerde ekleme sırası korunur)
        self.elements = sorted(els, key=lambda e: getattr(e, "z", 5.0))

    # ------------------------------------------------------------------ seçimler
    @staticmethod
    def _pick_sky(shot: ShotSpec) -> str:
        if shot.sky:
            return shot.sky
        effects = set(shot.effects)
        kinds = {a.kind for a in shot.actors}
        variants = {a.variant for a in shot.actors}
        if effects & {"aurora", "shooting_star", "fireworks"} or kinds & {"moon", "star"}:
            return "night"
        if "bubbles" in effects or ("fish" in kinds and not shot.terrain):
            return "underwater"
        if "planet" in kinds and ("earth" in variants or not shot.terrain):
            return "space"
        if shot.terrain:
            return "day"
        if shot.model3d and not shot.actors and not effects:
            return "studio"
        if shot.graphics and not shot.actors and not effects:
            if any(g.mode == "neon" for g in shot.graphics):
                return "night"
            return "studio"
        return "day"

    @staticmethod
    def _pick_terrain(shot: ShotSpec, sky: str) -> Optional[str]:
        if shot.terrain or sky in SKY_ONLY:
            return shot.terrain if sky not in SKY_ONLY else None
        effects = set(shot.effects)
        kinds = {a.kind for a in shot.actors}
        if "volcano" in effects:
            return None
        if "boat" in kinds:
            return "sea"
        if "snow" in effects and (kinds & GROUND_KINDS or not kinds):
            return "snow"
        if "fireworks" in effects and sky == "night":
            return "city"
        if kinds & GROUND_KINDS:
            return "meadow"
        if sky in ("day", "sunrise", "sunset") and not shot.graphics:
            return "mountains" if not kinds else "meadow"
        return None

    # ------------------------------------------------------------------ katmanlar
    @staticmethod
    def _terrain_elements(c: Ctx, sky: str, terrain: Optional[str], shot: ShotSpec) -> List[Element]:
        effects = set(shot.effects)
        out: List[Element] = []
        if sky == "underwater":
            out.append(Underwater(c))
        elif sky == "space":
            out.append(Space(c, planets=not any(a.kind == "planet" for a in shot.actors)))
        elif sky == "synthwave":
            out.append(Synthwave(c))
        elif sky == "studio":
            out.append(Studio(c))
        if "volcano" in effects:
            out.append(Volcano(c))
        if terrain == "sea":
            out.append(Sea(c, stormy="storm" in effects))
        elif terrain == "desert":
            out.append(Desert(c))
        elif terrain == "snow":
            out.append(SnowLand(c))
        elif terrain == "city":
            out.append(City(c, night=c.night))
        elif terrain == "forest":
            out.append(Forest(c, snow="snow" in effects))
        elif terrain == "mountains":
            out.append(Mountains(c, snow=True))
        elif terrain == "meadow":
            out.append(Meadow(c, flowers=not shot.actors))
        return out

    def _effect_elements(self, c: Ctx, shot: ShotSpec) -> List[Element]:
        effects = list(dict.fromkeys(shot.effects))
        out: List[Element] = []
        dur = self.dur
        calm_day = c.sky == "day" and not set(effects) & {"storm", "rain", "fog", "snow"}
        if "clouds" not in effects and calm_day:
            out.append(Clouds(c))
        for e in effects:
            if e == "rain":
                if "storm" not in effects:
                    out.append(Rain(c))
            elif e == "snow":
                out.append(Snow(c, heavy="storm" in effects))
            elif e == "storm":
                out.extend([StormClouds(c), Rain(c, heavy=True), Lightning(c, dur)])
            elif e == "fog":
                out.append(Fog(c))
            elif e == "wind":
                c.wind = 1.0
                out.append(Wind(c))
            elif e == "leaves":
                out.append(Leaves(c))
            elif e == "rainbow":
                out.append(Rainbow())
            elif e == "clouds":
                out.append(Clouds(c))
            elif e == "fireworks":
                out.append(Fireworks(c, dur))
            elif e == "fire":
                out.append(Fire(c))
            elif e == "smoke":
                out.append(Smoke(c))
            elif e == "bubbles":
                out.append(Bubbles(c))
            elif e == "confetti":
                out.append(Confetti(c))
            elif e == "shooting_star":
                out.append(ShootingStars(c, dur))
            elif e == "aurora":
                out.append(Aurora(c))
        return out

    def _actor_elements(self, c: Ctx, shot: ShotSpec, spec: VideoSpec) -> List[Element]:
        out: List[Element] = []
        groups = shot.actors
        total = sum(max(1, a.count) for a in groups) or 1
        rng = random.Random(spec.seed * 17 + 5)
        pos = 0
        for gi, a in enumerate(groups):
            n = max(1, a.count)
            slots = []
            for k in range(n):
                base = (pos + k + 0.5) / total
                slots.append(min(0.94, max(0.06, base + rng.uniform(-0.25, 0.25) / total)))
            pos += n
            if n == 1 and len(groups) == 1:
                slots = [0.5]
            out.append(ActorGroup(c, a, shot.motions, self.dur, slots, index=gi))
        return out

    def _graphic(self, c: Ctx, g: GraphicSpec, overlay: bool) -> Optional[Element]:
        if g.kind in ("title", "credits"):
            if g.kind == "credits" and not g.mode:
                g.mode = "credits"
            return Title(c, g, overlay, self.dur)
        if g.kind == "countdown":
            return Countdown(c, g, self.dur)
        if g.kind == "loading":
            return Loading(c, g, self.dur)
        if g.kind == "bars":
            return BarChart(c, g, self.dur)
        if g.kind == "logo":
            return Logo(c, g, self.dur)
        return None

    # ------------------------------------------------------------------ kare
    def render(self, t: float, frame: int) -> Canvas:
        c = self.ctx
        c.update(min(t, self.dur), self.dur)
        c.frame = frame
        cam = c.cam
        cam.z, cam.pan, cam.cy, cam.shake = 1.0, 0.0, 0.55, (0, 0)
        cams = set(self.shot.camera)
        u = c.u
        if "zoom_in" in cams:
            cam.z = 1.0 + 0.45 * ease(u)
        elif "zoom_out" in cams:
            cam.z = 1.45 - 0.45 * ease(u)
        if "pan" in cams:
            cam.pan = -0.14 + 0.28 * u
        if "shake" in cams:
            amp = max(1, int(c.s * 0.012))
            cam.shake = (int((hash01(frame, 1, c.seed) - 0.5) * 2 * amp),
                         int((hash01(frame, 2, c.seed) - 0.5) * 2 * amp))
        cv = Canvas(c.w, c.h, (0, 0, 0))
        for el in self.elements:
            el.draw(cv, c)
        dx, dy = cam.shake
        if dx or dy:
            cv.shift(dx, dy)
        return cv


# ---------------------------------------------------------------------- stil
def _post(cv: Canvas, style: str, frame: int, seed: int) -> Canvas:
    if not style:
        return cv
    if style == "pixel":
        f = 4 if min(cv.w, cv.h) >= 160 else 3
        return cv.scaled(max(8, cv.w // f), max(8, cv.h // f)).scaled(cv.w, cv.h)
    if style == "bw":
        cv.desaturate(1.0)
    elif style in ("sepia", "oldfilm"):
        cv.desaturate(1.0)
        cv.map_rgb(curve_table("sepia_r", lambda v: v * 1.07 + 16),
                   curve_table("sepia_g", lambda v: v * 0.93 + 8),
                   curve_table("sepia_b", lambda v: v * 0.74))
        if style == "oldfilm":
            rng = random.Random(seed * 101 + frame)
            cv.map_all(scale_table(0.9 + 0.1 * hash01(frame, 7, seed)))
            cv.grain(rng, max(40, cv.w * cv.h // 90), 46)
            cv.vignette(0.65)
            if hash01(frame, 3, seed) > 0.8:       # film çizgisi
                x = int(hash01(frame, 4, seed) * cv.w)
                cv.rect(x, 0, x + 1, cv.h, (235, 225, 205), 0.5)
    elif style == "pastel":
        cv.map_all(curve_table("pastel", lambda v: 64 + v * 0.75))
    elif style == "cinematic":
        cv.vignette(0.35)
        cv.letterbox(0.12)
    elif style == "nightvision":
        lum = cv.luminance()
        cv.from_gray(lum, curve_table("nv_r", lambda v: v * 0.25),
                     curve_table("nv_g", lambda v: 30 + v * 0.95),
                     curve_table("nv_b", lambda v: v * 0.3))
        cv.grain(random.Random(seed * 7 + frame), max(40, cv.w * cv.h // 70), 40)
        cv.vignette(0.7)
    elif style == "neon":
        cv.vignette(0.4)
    return cv


# ---------------------------------------------------------------------- zaman çizelgesi
class Timeline:
    """Videonun tüm çekimleri; `frame(i)` i. karenin RGB baytlarını verir."""

    def __init__(self, spec: VideoSpec, notes: List[str]) -> None:
        self.spec = spec
        self.shots = [ShotRender(spec, s, i, notes) for i, s in enumerate(spec.shots)]
        self.starts: List[float] = []
        acc = 0.0
        for r in self.shots:
            self.starts.append(acc)
            acc += r.dur
        self.total = acc or spec.seconds
        self.n = spec.frames

    def _locate(self, T: float) -> Tuple[int, float]:
        j = 0
        for i, s in enumerate(self.starts):
            if T >= s:
                j = i
        return j, T - self.starts[j]

    def frame(self, i: int) -> bytes:
        spec = self.spec
        T = i * self.total / float(max(1, self.n))
        j, t = self._locate(T)
        cv = self.shots[j].render(t, i)
        if j > 0 and t < XFADE:
            prev = self.shots[j - 1]
            pv = prev.render(prev.dur, i)
            a = max(0.0, min(1.0, t / XFADE))
            pv.crossfade(cv, a)
            cv = pv
        cv = _post(cv, spec.style, i, spec.seed)
        return cv.tobytes()


def render_frames(spec: VideoSpec, notes: List[str],
                  indices: Optional[Sequence[int]] = None,
                  progress: Optional[Callable[[int, int], None]] = None):
    """Kareleri sırayla üretir (bellekte biriktirmez)."""
    tl = Timeline(spec, notes)
    idx = list(range(tl.n)) if indices is None else list(indices)
    for k, i in enumerate(idx):
        yield i, tl.frame(i)
        if progress is not None:
            progress(k + 1, len(idx))


def make_timeline(spec: VideoSpec, notes: List[str]) -> Timeline:
    return Timeline(spec, notes)


_ = (ActorSpec,)   # yeniden dışa aktarım için (tip ipuçları)
