#!/usr/bin/env python3
"""WebSocket frame parser/builder."""
import sys, struct, os, hashlib, base64
def build_frame(payload, opcode=1, mask=True):
    frame=bytes([0x80|opcode])
    plen=len(payload)
    if plen<126: frame+=bytes([(0x80 if mask else 0)|plen])
    elif plen<65536: frame+=bytes([(0x80 if mask else 0)|126])+struct.pack('>H',plen)
    else: frame+=bytes([(0x80 if mask else 0)|127])+struct.pack('>Q',plen)
    if mask:
        mkey=os.urandom(4); frame+=mkey
        payload=bytes(b^mkey[i%4] for i,b in enumerate(payload))
    return frame+payload
def parse_frame(data):
    fin=(data[0]>>7)&1; opcode=data[0]&0xf
    masked=(data[1]>>7)&1; plen=data[1]&0x7f; off=2
    if plen==126: plen=struct.unpack('>H',data[2:4])[0]; off=4
    elif plen==127: plen=struct.unpack('>Q',data[2:10])[0]; off=10
    if masked: mkey=data[off:off+4]; off+=4
    payload=data[off:off+plen]
    if masked: payload=bytes(b^mkey[i%4] for i,b in enumerate(payload))
    return {'fin':fin,'opcode':opcode,'masked':masked,'payload':payload,'length':plen}
# Demo
msg=b"Hello WebSocket!"
frame=build_frame(msg)
parsed=parse_frame(frame)
print(f"Original: {msg.decode()}")
print(f"Frame: {frame.hex()[:40]}... ({len(frame)} bytes)")
print(f"Parsed: opcode={parsed['opcode']}, len={parsed['length']}, payload={parsed['payload'].decode()}")
