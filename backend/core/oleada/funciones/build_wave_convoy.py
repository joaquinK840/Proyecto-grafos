if __package__.startswith("backend."):
    from ...convoy.convoy import Convoy
    from ...convoy.funciones.build_convoy_units import build_convoy_units
    from ..wave_rules import WaveRules
    from .wave_composition import wave_composition
else:
    from core.convoy.convoy import Convoy
    from core.convoy.funciones.build_convoy_units import build_convoy_units
    from core.oleada.wave_rules import WaveRules
    from core.oleada.funciones.wave_composition import wave_composition


def build_wave_convoy(rules: WaveRules, wave: int, entry) -> Convoy:
    """Create the formation of one wave at the maze entry.

    Receives:
        rules: WaveRules of the scenario.
        wave: wave number (1, 2, ...).
        entry: VertexGM where every wave starts.
    Returns:
        Convoy: new formation with full resistance, knowing its wave.
    How it works:
        ``wave_composition`` gives the amounts and ``build_convoy_units``
        creates the machines with the prefix ``wNN-`` (``w02-robot-01``),
        so ids never repeat between waves and keep their order of
        identification inside the wave.
    """
    units = build_convoy_units(wave_composition(rules, wave), prefix=f"w{wave:02d}-")
    return Convoy(units, entry, wave=wave)