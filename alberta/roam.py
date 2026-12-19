import struct, requests as r

headers = {
    "Referer": "https://dashboard.roamtransit.com/dashboard-feeds/live-bus/index.html",
    "Host": "dashboard.roamtransit.com",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
}

def read_varint(buf, pos):
    result, shift = 0, 0
    while True:
        b = buf[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, pos
        shift += 7

def decode_proto(buf):
    pos, end = 0, len(buf)
    fields = {}
    while pos < end:
        tag, pos = read_varint(buf, pos)
        field_num, wire_type = tag >> 3, tag & 0x07
        if wire_type == 0:
            val, pos = read_varint(buf, pos)
        elif wire_type == 1:
            val = struct.unpack("<d", buf[pos:pos+8])[0]
            pos += 8
        elif wire_type == 2:
            length, pos = read_varint(buf, pos)
            val = buf[pos:pos+length]
            pos += length
        elif wire_type == 5:
            val = struct.unpack("<f", buf[pos:pos+4])[0]
            pos += 4
        else:
            raise ValueError(f"Unsupported wire type: {wire_type}")
        fields.setdefault(field_num, []).append(val)
    return fields

def get_str(msg, field_num):
    return msg[field_num][0].decode("utf-8") if field_num in msg else ""

feed = decode_proto(r.get("https://dashboard.roamtransit.com/dashboard-feeds/live-bus/server/realtime-gtfs-proxy.php", headers=headers).content)

vehicles = {}
for raw_entity in feed.get(2, []):
    entity = decode_proto(raw_entity)
    entity_id = get_str(entity, 1)

    # Field 4 = VehiclePosition, Field 3 = TripUpdate
    msg_bytes = entity.get(4, entity.get(3, [None]))[0]
    if not msg_bytes:
        continue

    msg = decode_proto(msg_bytes)

    # Field 1 = TripDescriptor
    if 1 not in msg:
        continue
    trip = decode_proto(msg[1][0])

    # Field 1 = trip_id, Field 5 = route_id, Field 4 = schedule_relationship (3 = CANCELED)
    trip_id = get_str(trip, 1)
    route_id = get_str(trip, 5)
    sched_rel = trip.get(4, [0])[0]

    # VehicleDescriptor is Field 8 in VehiclePosition, Field 3 in TripUpdate
    veh_field = 8 if 4 in entity else 3
    veh = decode_proto(msg[veh_field][0]) if veh_field in msg else {}
    vehicle_id = get_str(veh, 1) or get_str(veh, 2) or entity_id

    if vehicle_id:
        vehicles[int(vehicle_id[-4:])] = route_id

models = { # Update from and/or contribute to the CPTDB Wiki
    1001: "LFS HEV",
    1002: "LFS HEV",
    1003: "LFS HEV",
    1004: "LFS HEV",
    1005: "LFS",
    1006: "LFS",
    1007: "Arboc SoF",
    1008: "Arboc SoF",
    1011: "Vicinity",
    1012: "Vicinity",
    1013: "LFS",
    1014: "LFS",
    1015: "LFS",
    1017: "LFS",
    1018: "LFS",
    1019: "LFS",
    1021: "Vicinity",
    1022: "LFS",
    1023: "LFS",
    1024: "LFS",
    1026: "D45 CRT",
    1027: "D45 CRT",
    1028: "D45 CRT",
    1029: "D45 CRT",
    1030: "ZX5 40'",
    1031: "ZX5 40'",
    1032: "ZX5 40'",
    1033: "ZX5 40'",
    1034: "BE40",
    1035: "ZX5 40'",
    1036: "ZX5 40'",
    1037: "ZX5 40'",
    1038: "ZX5 40'",
    1039: "ZX5 40'",
    1043: "D45 CRT",
    1044: "D45 CRT",
    1045: "D45 CRT",
    1046: "LFSe+",
    1047: "LFSe+",
    1048: "LFSe+",
    1049: "LFS HEV",
    1050: "LFS HEV",
    1051: "LFS HEV",
    1052: "Challenger",
    1053: "Challenger",
    1054: "Challenger",
    1056: "Challenger",
    1058: "Challenger",
}
routes = r.get("https://dashboard.roamtransit.com/GTFSv2/populate_live_routes.php", headers=headers).json()
routes = {i["route_id"]: (i["route_long_name"].replace("Route ", "").replace(" - ", " ").replace("  ", " "))[:24] for i in routes}

print("Bus   Model       Route\n" + "\n".join(f'{str(k).ljust(6)}{models.get(k, "N/A").ljust(12)}{routes.get(v, "N/A")}' for k, v in sorted(vehicles.items())))