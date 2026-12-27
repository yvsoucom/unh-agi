# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
def calligraphy_document():
    return {"notation": "cwsr", "version": "0.1", "content": {"character": "永",
        "strokes": [{"type": "dot", "duration": 0.4, "pressure": 0.7},
                    {"type": "horizontal", "duration": 0.8, "pressure": 0.6},
                    {"type": "vertical", "duration": 1.0, "pressure": 0.8}],
        "composition": {"grid": "normalized-9x9"}}}
def music_document():
    return {"notation": "unh.music.events", "version": "0.1", "content": {"events": [
        {"pitch": 60, "duration": 0.4, "velocity": 89},
        {"pitch": 64, "duration": 0.8, "velocity": 76},
        {"pitch": 67, "duration": 1.0, "velocity": 101}]}}
def map_calligraphy_to_music(doc):
    strokes = doc["content"].get("strokes", [])
    events = []
    for i, stroke in enumerate(strokes):
        pressure = max(0.0, min(1.0, float(stroke.get("pressure", 0.5))))
        events.append({"pitch": 60 + (i % 12), "duration": float(stroke.get("duration", 0.5)),
                       "velocity": int(40 + pressure * 87)})
    return {"notation": "unh.music.events", "version": "0.1", "content": {"events": events},
            "mapping": {"method": "illustrative feature mapping", "validated_semantics": False}}
