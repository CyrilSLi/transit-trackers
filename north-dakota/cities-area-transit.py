import codecs, json, requests as r, threading, time

headers = {
    "Referer": "https://catprowler.org/",
    "Host": "catprowler.org",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin"
}
models = { # Update from and/or contribute to the CPTDB Wiki
    103: "DE35LFR",
    104: "DE35LFR",
    105: "D35LFR",
    106: "D35LFR",
    162: "Chevy G4500",
    183: "XD35",
    184: "XD35",
    185: "XD35",
    191: "Ram 3500",
    192: "Ram 3500",
    193: "Enviro200",
    194: "Enviro200",
    201: "XD35",
    202: "XD35",
    203: "XD35",
    241: "Cutaway",
    242: "Cutaway",
    261: "XD35",
    262: "XD35",
    263: "XD35",
    264: "XD35"
}

routes = json.loads(codecs.decode(
    r.get("https://catprowler.org", headers=headers).text.split('window.__reactRouterContext.streamController.enqueue("', 1)[1].split('");', 1)[0],
    "unicode_escape"
))

def resolve(val):
    if isinstance(val, dict):
        # Keys like "_1" refer to index 1 in the root array
        return {routes[int(k[1:])]: resolve(v) for k, v in val.items()}
    elif isinstance(val, list):
        return [resolve(item) for item in val]
    return val

# Note: Leaf integers can also be array pointers in this format (e.g. 2 -> "loaderData")
def resolve_full(val, is_pointer=True):
    if isinstance(val, dict):
        return {routes[int(k[1:])]: resolve_full(v, True) for k, v in val.items()}
    elif isinstance(val, list):
        return [resolve_full(item, True) for item in val]
    elif is_pointer and isinstance(val, int) and val >= 0:
        return resolve_full(routes[val], False)
    elif val == -5:
        return None
    return val

routes = [i for service in resolve_full(routes[0])["loaderData"]["routes/transit"]["services"] for i in service["routes"]]

vehicles = {}
def get_line(route):
    global vehicles
    for v in r.get(f'https://catprowler.org/api/rtpi?path=routes%2F{route["id"]}%2Fvehicles', headers=headers).json():
        vehicles[int(v["name"])] = route["name"].strip()
    print("*", end="", flush=True)

threads = [threading.Thread(target=get_line, args=(route,)) for route in routes]
for t in threads:
    t.start()
while any(t.is_alive() for t in threads):
    time.sleep(0.1)

print("\nBus    Model       Route\n" + "\n".join(f'{str(k).ljust(7)}{models.get(k, "N/A").ljust(12)}{v}' for k, v in sorted(vehicles.items())))