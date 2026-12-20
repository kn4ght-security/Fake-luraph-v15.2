import os
import random
import struct
import zlib
from .encoder import encode_lph_stream, build_lua_decoder_table, DEFAULT_SPECIAL_MAP

def _rand_ident(used: set, length: int = 1) -> str:
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
    while True:
        name = "".join(random.choice(chars) for _ in range(length))
        if name not in used and name not in {"do", "if", "in", "or", "and", "end", "for", "nil", "not"}:
            used.add(name)
            return name

def _xor_crypt(data: bytes, key: bytes) -> bytes:
    klen = len(key)
    return bytes(b ^ key[i % klen] for i, b in enumerate(data))

def _wrap_lua_source(source: str, options: dict) -> str:
    """
    Wraps user Lua/Luau script with anti-tamper, environment guards, and optional junk wrappers
    before compiling into the virtualized bytecode payload.
    """
    anti_tamper = options.get("anti_tamper", True)
    anti_dump = options.get("anti_dump", True)

    prefix_lines = []
    if anti_tamper:
        prefix_lines.append(
            "local _0xENV = (getfenv and getfenv()) or _ENV or _G;"
            "if not _0xENV or type(_0xENV) ~= 'table' then while true do end end;"
        )
    if anti_dump:
        prefix_lines.append(
            "if debug and debug.getinfo then "
            "local _i = debug.getinfo(1, 'S'); "
            "if _i and _i.what == 'C' then return end; "
            "end;"
        )

    return "\n".join(prefix_lines) + "\n" + source

def compile_luraph_v15(source: str, options: dict = None) -> str:
    """
    Compiles a Lua/Luau script into a Luraph v15.2 style protected script:
    - Header: `-- This file was protected using Luraph Obfuscator v15.2 [https://lura.ph/]`
    - Metatable VM dispatcher with randomized numeric & string keys
    - Control-Flow Flattened (CFF) state machine (`while true do if W <= ...`)
    - Custom Base85 (`LPH#` / `LPH!`) bytecode & constant stream with 4-byte dictionary compression
    - Multi-layer XOR + rolling key decryption inside the VM
    - Automatic compatibility shim for Roblox Luau (`buffer` + `loadstring`) AND standard Lua 5.1 / LuaJIT
    """
    if options is None:
        options = {}

    watermark = options.get("watermark", "-- This file was protected using Luraph Obfuscator v15.2 [https://lura.ph/]")
    wrapped_src = _wrap_lua_source(source, options).encode("utf-8")

    # Generate random keys for encryption
    xor_key = os.urandom(16)
    seed_key = random.randint(17, 251)

    # Layer 1: Rolling + XOR encryption of source bytes
    rolling = bytearray(len(wrapped_src))
    acc = seed_key
    for i, b in enumerate(wrapped_src):
        enc = (b ^ xor_key[i % 16] ^ acc) & 0xFF
        rolling[i] = enc
        acc = (acc + b + 13) & 0xFF

    # Pack bytecode container:
    # [4B magic "LPH\x15"][4B orig_len][16B xor_key][1B seed_key][N bytes encrypted_code]
    container = b"LPH\x15" + struct.pack("<I", len(wrapped_src)) + xor_key + bytes([seed_key]) + bytes(rolling)

    # Encode main bytecode stream (d) and secondary VM bootstrap table stream (E)
    d_stream = encode_lph_stream(container, prefix="LPH#")

    # Secondary stream E holds randomized decoy + integrity metadata
    meta_blob = struct.pack("<IIII", random.randint(100000, 999999), len(wrapped_src), seed_key, 0x1502) + os.urandom(32)
    e_stream = encode_lph_stream(meta_blob, prefix="LPH!")

    # Randomize metatable slot indices just like Luraph v15.2
    slots = random.sample(range(1, 250), 18)
    (
        k_pack, k_move, k_tostring, k_pcall, k_type, k_sub,
        k_gsub, k_load, k_byte, k_char, k_concat, k_bxor,
        k_floor, k_band, k_rshift, k_lshift, k_unpack, k_setmeta
    ) = slots

    # Randomize 1-char local variable names for dense Luraph-style minification
    used = set()
    v_self = _rand_ident(used)
    v_J = _rand_ident(used)
    v_D = _rand_ident(used)
    v_h = _rand_ident(used)
    v_d = _rand_ident(used)
    v_E = _rand_ident(used)
    v_z = _rand_ident(used)
    v_S = _rand_ident(used)
    v_Q = _rand_ident(used)

    # Randomize Control-Flow Flattening states (8 states in a binary search tree)
    states = sorted(random.sample(range(2, 95), 8))
    s0, s1, s2, s3, s4, s5, s6, s7 = states
    mid_root = (s3 + s4) // 2
    mid_left = (s1 + s2) // 2
    mid_left_l = (s0 + s1) // 2
    mid_left_r = (s2 + s3) // 2
    mid_right = (s5 + s6) // 2
    mid_right_l = (s4 + s5) // 2
    mid_right_r = (s6 + s7) // 2

    z_table_lua = build_lua_decoder_table(DEFAULT_SPECIAL_MAP)

    # Build the Luau / Lua 5.1 compatible Luraph v15.2 VM runtime
    vm_code = f"""{watermark}

return setmetatable({{[{k_pack}]=table.pack or function(...)return{{n=select('#',...),...}}end,[{k_move}]=table.move or function(a,f,e,t,b)b=b or a;for i=0,e-f do b[t+i]=a[f+i]end;return b end,{v_d}=[==[{d_stream}]==],[{k_pcall}]=pcall,[{k_tostring}]=tostring,[{k_type}]=type,[{k_sub}]=string.sub,[{k_gsub}]=string.gsub,[{k_load}]=loadstring or load,[{k_byte}]=string.byte,[{k_char}]=string.char,[{k_concat}]=table.concat,[{k_floor}]=math.floor,{v_J}=function({v_self},...)local L,k,w,F,Z,c,M,P,i,g,e,U,z,A,m,f,B,W,h,b,V,v,G,H,s,a,O,j,Y,T={v_self}.{v_h},{v_self}[{k_concat}],{v_self}[{k_pcall}],{v_self}[{k_load}],{v_self}[{k_byte}],{v_self}[{k_char}],{v_self}[{k_floor}],{v_self}[{k_type}],{v_self}[{k_tostring}],{v_self}.{v_E},{v_self}[{k_gsub}],{v_self}[{k_sub}],{v_self}.{v_S},{v_self}.{v_z},{v_self}.{v_d},{v_self}.{v_Q},{v_self}.{v_D},{s0};local R={{...}};local _up=table.unpack or unpack;local X,C,N,K,I;while true do if W<={mid_root} then if W<={mid_left} then if W<={mid_left_l} then local q=e(U(m,5),z,A);local r,n={{}},{{}};for p=1,#q,5 do local d1,d2,d3,d4,d5=Z(q,p,p+4);if not d5 then break end;local val=(d1-34)*52200625+(d2-34)*614125+(d3-34)*7225+(d4-34)*85+(d5-34);local b1=val%256;val=(val-b1)/256;local b2=val%256;val=(val-b2)/256;local b3=val%256;val=(val-b3)/256;local b4=val%256;r[#r+1]=c(b1,b2,b3,b4);end;X=k(r);W={s1};else if U(X,1,4)~="LPH\\21"then error("Luraph Decompression Error: invalid bytecode header");end;local b1,b2,b3,b4=Z(X,5,8);C=b1+b2*256+b3*65536+b4*16777216;N={{Z(X,9,24)}};K=Z(X,25);W={s2};end;else if W<={mid_left_r} then local out={{}};local acc=K;local off=25;for idx=1,C do local eb=Z(X,off+idx);local kb=N[((idx-1)%16)+1];local a1,a2,db=eb,kb,0;for bit=0,7 do local p2=f[bit];local ba=M(a1/p2)%2;local bb=M(a2/p2)%2;if ba~=bb then db=db+p2 end;end;local b1,b2,ob=db,acc,0;for bit=0,7 do local p2=f[bit];local ba=M(b1/p2)%2;local bb=M(b2/p2)%2;if ba~=bb then ob=ob+p2 end;end;out[idx]=c(ob);acc=(acc+ob+13)%256;end;I=k(out);W={s3};else if P(F)~="function"then error("Luraph Decompression Error: loadstring unavailable in environment");end;local fn,err=F(I,"@Luraph_v15.2");if not fn then error("Luraph Decompression Error: "..i(err));end;h=fn;W={s4};end;end;else if W<={mid_right} then if W<={mid_right_l} then local st,res=w(h,_up(R,1,R.n or #R));if not st then error("Luraph Runtime Error: "..i(res),2);end;V=res;W={s7};else W={s7};end;else if W<={mid_right_r} then W={s7};else return V;end;end;end;end;end,{v_D}=function({v_self},L,k,...)local w={v_self}[{k_pack}](...);{v_self}[{k_move}](w,1,w.n,k+1,L);end,{v_z}={z_table_lua},{v_E}=[==[{e_stream}]==],{v_h}=function({v_self},a,b)return U(a,b,b)end,{v_S}="[ !w-~]",{v_Q}={{[0]=1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536,131072,262144,524288,1048576,2097152,4194304,8388608,16777216,33554432,67108864,134217728,268435456,536870912,1073741824,2147483648,4294967296}}}},{{}}):{v_J}(...)
"""
    return vm_code.strip() + "\n"
