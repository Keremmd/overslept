"""Bölüm tanımları: tek kaynak. Blender bunlardan modeli, oyun ise kuralları üretir.
Güneş: az 0 = kameradan (güney), 90 = doğu (sağ), derece. el = yükseklik."""
def o(k, x=0, z=0, **a): return dict(k=k, x=x, z=z, **a)
LEVELS = [
 dict(name='The Needle', sun=(150, 32), el=None, start=(-2.2, 3.6), hatch=(5.2, 1.6), stars=[(-4.6, -2.6), (0.6, -5.2), (4.6, -3.0)],
      p=[o('obelisk', 0, 0, w=1.5, h=5.4)]),
 dict(name='The Handoff', sun=(60, 36), el=None, start=(-5.45, -0.16), hatch=(-3.79, -3.46), stars=[(-4.79, 2.8), (-0.82, 1.49), (0.17, 5.12)],
      p=[o('tower', -3.2, 1.0, w=1.7, h=4.6), o('tower', 2.8, -0.8, w=1.7, h=5.2)]),
 dict(name='The Reach', sun=(270, 50), el=(22, 60), start=(-4.13, 0.5), hatch=(0.83, -5.78), stars=[(-3.46, 3.79), (-3.13, -1.81), (1.49, 5.78)],
      p=[o('column', -5.8, 0.4, r=.95, h=4.8), o('dome', 1.6, 0.4, r=1.25, h=1.1), o('poplar', 4.2, -5.2, r=.7, h=2.6)]),
 dict(name='The Arcade', sun=(0, 40), el=(24, 60), start=(-3.6, -1.4), hatch=(2.8, 5.2), stars=[(5.2, -3.4), (-5.2, 3.0), (0, 2.4)],
      p=[o('arcade', 0, 0, n=4, w=12.4, h=3.6, t=1.0)]),
 dict(name='The Lintel', sun=(200, 34), el=(22, 60), start=(-0.49, 2.8), hatch=(-3.79, 4.46), stars=[(4.13, -1.81), (-5.78, 1.16), (0.5, -3.79)],
      p=[o('beam', -2.6, 0, l=7.0, h=4.2, ry=90), o('beam', 3.0, 1.0, l=6.0, h=3.0, ry=0)]),
 dict(name='The Parasols', sun=(180, 58), el=(26, 66), start=(-1.48, -3.13), hatch=(3.46, -4.46), stars=[(-4.79, -1.81), (2.8, 4.79), (2.48, 0.5)],
      p=[o('canopy', -4.8, 2.6, r=1.75, h=2.5), o('canopy', -2.2, -0.6, r=1.6, h=3.2), o('canopy', 0.8, 2.6, r=1.75, h=2.5), o('canopy', 1.4, -2.6, r=1.6, h=3.4), o('canopy', 4.4, 0.2, r=1.75, h=2.7), o('canopy', -1.4, -4.8, r=1.5, h=2.3)]),
 dict(name='The Ring', sun=(330, 42), el=(22, 60), start=(0.83, -4.46), hatch=(-3.46, 2.48), stars=[(-5.12, -0.82), (3.13, 2.8), (-1.15, -2.14)],
      p=[o('ring', 0, 0, R=3.1, r=.5, ry=20), o('plinth', -4.6, -3.4, w=1.3, h=1.8), o('plinth', 4.6, -3.4, w=1.3, h=1.8)]),
 dict(name='The Weathervane', sun=(140, 48), el=(26, 62), start=(-3.8, 4.4), hatch=(3.6, -4.8), stars=[(4.6, 3.6), (-5.4, -1.8), (0.8, -2.2)],
      p=[o('column', -2.8, 3.4, r=.75, h=3.0), o('mast', 0, 0, h=3.5), o('column', 4.8, -2.0, r=.75, h=3.0)], rotor=dict(x=0, z=0, h=3.3, l=10.4, w=1.9, v=.42)),
 dict(name='The Cloud', sun=(205, 50), el=(30, 64), start=(-3.13, 4.13), hatch=(4.13, -4.13), stars=[(-5.78, -1.81), (-0.82, 1.16), (1.16, 5.45)],
      p=[o('column', -4.4, 3.4, r=.85, h=2.8), o('poplar', 5.2, 3.6, r=.75, h=2.6)], clouds=[dict(a=(-4.6, 0), b=(4.6, 0), y=4.2, s=1.5, T=17)]),
 dict(name='The Pendulum', sun=(180, 44), el=(26, 60), start=(-6.0, 1.8), hatch=(6.0, 1.8), stars=[(0, 5.4), (-3.4, -4.2), (3.4, -4.2)],
      p=[o('frame', 0, 0, l=9.0, h=6.4)], pend=dict(x=0, z=0, h=6.0, L=4.0, r=1.35, amp=48)),
 dict(name='The Stair', sun=(95, 36), el=(22, 62), start=(-4.46, -2.8), hatch=(4.79, -2.8), stars=[(5.78, 0.83), (-0.16, -5.78), (0.17, 5.45)],
      p=[o('stair', 0, 0.4, l=8.2, h=5.0, t=1.3, ry=90), o('quad', -4.6, -3.6, r=2.2, h=1.6, ry=0), o('column', 4.4, 3.6, r=.7, h=3.2)]),
 dict(name='Twelve', sun=(230, 40), el=(22, 62), start=(-5.6, 1.6), hatch=(0, -5.8), stars=[(5.8, 1.0), (-3.4, 5.2), (3.4, 5.2)],
      p=[o('clock', 0, -1.4, w=2.2, h=6.6), o('arch', -4.6, -1.0, w=2.8, h=3.0, t=.9, ry=0), o('arch', 4.6, -1.0, w=2.8, h=3.0, t=.9, ry=0), o('canopy', 0, 3.8, r=1.3, h=2.6)], clouds=[dict(a=(-5, 3.2), b=(5, 3.2), y=4.6, s=1.25, T=21)]),
]
