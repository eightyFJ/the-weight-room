"""Carrier registry."""
import importlib

NAMES = ['parcelnet', 'roadline', 'skyhop', 'northfreight', 'quickbox', 'metrovan', 'bluewave', 'railcargo', 'islandpost', 'alpineexpress', 'coastline', 'harbourlink', 'cityrunner', 'freightstar', 'overnite', 'greenmile', 'packhaus', 'swiftlane', 'tradewind', 'boxline', 'valleypost', 'crestcargo', 'polarship', 'sunroute', 'ridgeway', 'lakeshore', 'ironhorse', 'meridian', 'eastgate', 'westbound', 'pinecone', 'starlift', 'duneline', 'fjordpost', 'copperline', 'redkite']


def get(name):
    if name not in NAMES:
        raise KeyError(name)
    return importlib.import_module(f"{__name__}.{name}")


def cheapest(zone, kg, l, w, h):
    best = None
    for n in NAMES:
        m = get(n)
        if not m.serves(zone):
            continue
        try:
            p = m.quote(zone, kg, l, w, h)
        except m.CarrierError:
            continue
        if best is None or p < best[1]:
            best = (n, p)
    return best
