import codecs, json, requests as r, threading, time

headers = {
    "Referer": "https://ridematbus.com/",
    "Host": "ridematbus.com",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin"
}
models = ( # Update from and/or contribute to the CPTDB Wiki

    # North Dakota fleet
    (1173, 1176, "D35LFR"),
    (1184, 1188, "D35LFR"),
    (1195, 1199, "D35LFR"),
    (1200, 1201, "DE35LFR"),
    (1220, 1223, "XDE40"),
    (4151, 4152, "XDE40"),
    (4171, 4172, "XD35"),
    (4181, 4187, "XD35"),
    (4241, 4249, "XD35"),
    (4261, 4265, "XD35"),

    # Minnesota fleet
    (2151, 2151, "XD35"),
    (2161, 2164, "XD35"),
    (2171, 2172, "XD35"),
    (2181, 2182, "XD35"),
    (2201, 2202, "XD35"),
    (2241, 2241, "XD35")

)

models = {k: v for start, end, v in models for k in range(start, end + 1)}

routes = json.loads(codecs.decode(
    r.get("https://ridematbus.com", headers=headers).text.split('window.__reactRouterContext.streamController.enqueue("', 1)[1].split('");', 1)[0],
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
    for v in r.get(f'https://ridematbus.com/api/rtpi?path=routes%2F{route["id"]}%2Fvehicles', headers=headers).json():
        vehicles[int(v["name"])] = route["name"].strip()
    print("*", end="", flush=True)

threads = [threading.Thread(target=get_line, args=(route,)) for route in routes]
for t in threads:
    t.start()
while any(t.is_alive() for t in threads):
    time.sleep(0.1)

print("\nBus    Model       Route\n" + "\n".join(f'{str(k).ljust(7)}{models.get(k, "N/A").ljust(12)}{v}' for k, v in sorted(vehicles.items())))