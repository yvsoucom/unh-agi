"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
import argparse, json
from unh_setup import build_system
from experiments.examples import calligraphy_document, music_document, map_calligraphy_to_music
from experiments.notation_engineering_demo import run as notation_engineering_demo

def main():
    p = argparse.ArgumentParser(description="UNH-AGI v0.4 research prototype")
    p.add_argument("command", choices=["calligraphy", "music", "cross-domain", "registry", "notation-lab", "discover", "route", "plan-route"])
    p.add_argument("--task", default="create and render a calligraphy work")
    p.add_argument("--domain", default=None)
    args = p.parse_args(); agent, hub = build_system()
    if args.command == "registry":
        output = [{"id": n.notation_id, "name": n.name, "domain": n.domain, "version": n.version,
                   "executable": bool(hub.discover_capabilities(n.notation_id)["interpreter"] and
                                       hub.discover_capabilities(n.notation_id)["implementation"])}
                  for n in hub.discover()]
    elif args.command == "notation-lab": output = notation_engineering_demo(agent)
    elif args.command == "discover": output = agent.discover_task(args.task, args.domain)
    elif args.command == "route": output = agent.transform(calligraphy_document(), "unh.music.events")
    elif args.command == "plan-route": output = agent.plan_transform("cwsr", "unh.music.events")
    else:
        doc = calligraphy_document() if args.command in ("calligraphy", "cross-domain") else music_document()
        if args.command == "cross-domain": doc = map_calligraphy_to_music(doc)
        output = agent.execute(doc)
    print(json.dumps(output, ensure_ascii=False, indent=2))
if __name__ == "__main__": main()
