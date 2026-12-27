# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
from universal_notation_hub.models import NotationSpec, Capability
from universal_notation_hub.hub import UniversalNotationHub
from implementation_hub.hub import ImplementationHub
from implementation_hub.domains.calligraphy.engine import CalligraphyInterpreter, CalligraphyImplementation
from implementation_hub.domains.music.engine import MusicInterpreter, MusicImplementation
from intelligence_hub.agent import IntelligenceAgent
from experiments.examples import map_calligraphy_to_music

def build_system():
    nh = UniversalNotationHub()
    nh.registry.register_notation(NotationSpec("cwsr", "Calligraphy Score Representation", "calligraphy", "0.1", "CWSR-Lite demonstration notation"))
    nh.registry.register_notation(NotationSpec("unh.music.events", "UNH Music Events", "music", "0.1", "Minimal symbolic music event notation"))
    nh.registry.register_notation(NotationSpec("psr", "Painting Score Representation", "painting", "0.1", "Provisional research notation; schema not yet executable"))
    nh.registry.register_notation(NotationSpec("unh.math.expr", "UNH Mathematical Expression", "mathematics", "0.1", "Minimal expression container"))
    ci, ce = CalligraphyInterpreter(), CalligraphyImplementation()
    mi, me = MusicInterpreter(), MusicImplementation()
    for cap in [
        Capability(ci.capability_id, "interpreter", ["cwsr"], domain="calligraphy", handler=ci),
        Capability(ce.capability_id, "implementation", ["cwsr"], domain="calligraphy", handler=ce),
        Capability(mi.capability_id, "interpreter", ["unh.music.events"], domain="music", handler=mi),
        Capability(me.capability_id, "implementation", ["unh.music.events"], domain="music", handler=me)]:
        nh.registry.register_capability(cap)
    nh.mapping_graph.add_mapping("cwsr", "unh.music.events", "calligraphy_music.mapper",
        "Maps selected stroke features to symbolic musical events", confidence=0.5,
        handler=map_calligraphy_to_music, semantic_loss=0.35, execution_cost=1.0,
        tags=["temporal", "gesture", "cross-domain"])
    return IntelligenceAgent(nh, ImplementationHub()), nh
