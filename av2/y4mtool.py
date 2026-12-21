#!/usr/bin/env python3
"""Small y4m helper for prep_clips.sh (no numpy needed).

  y4mtool.py cut     in.y4m out.y4m FIRST COUNT
  y4mtool.py crop    in.y4m out.y4m X Y W H          (4:2:0 only, X/Y even)
  y4mtool.py concat  out.y4m a.y4m b.y4m ...        (same size/format; header of the first)
  y4mtool.py views   out.y4m W H X0,X1,..  in.y4m   (multi-view: crops of W x H at the X offsets, interleaved per time instant)
  y4mtool.py toyuv   in.y4m out.yuv
  y4mtool.py wrap    in.yuv out.y4m W H FPS FMT     (FMT 420, 420p10 ...; raw -> y4m)
  y4mtool.py wrapcut in.yuv out.y4m W H NUM:DEN FMT COUNT   (raw -> y4m, the first COUNT frames only)
  y4mtool.py gen     out.y4m W H N black|noise
  y4mtool.py info    in.y4m
"""
import os, random, sys


def parse_header(line):
    toks = line.decode().split()
    assert toks[0] == "YUV4MPEG2", line
    h = {"tokens": toks[1:]}
    for t in toks[1:]:
        if t[0] == "W":
            h["w"] = int(t[1:])
        elif t[0] == "H":
            h["h"] = int(t[1:])
        elif t[0] == "C":
            h["c"] = t[1:]
    h.setdefault("c", "420jpeg")
    return h


def geom(h):
    c = h["c"]
    bps = 2 if "p1" in c else 1
    w, ht = h["w"], h["h"]
    if c.startswith("444"):
        cw, ch = w, ht
    elif c.startswith("422"):
        cw, ch = (w + 1) // 2, ht
    elif c.startswith("mono"):
        cw, ch = 0, 0
    else:
        cw, ch = (w + 1) // 2, (ht + 1) // 2
    return bps, w, ht, cw, ch, bps * (w * ht + 2 * cw * ch)


def frames(path):
    with open(path, "rb") as f:
        hdr = f.readline()
        h = parse_header(hdr)
        size = geom(h)[5]
        while True:
            fl = f.readline()
            if not fl:
                return
            assert fl.startswith(b"FRAME"), fl[:20]
            data = f.read(size)
            if len(data) < size:
                return
            yield hdr, h, data


def header_with(h, w, ht):
    toks = []
    for t in h["tokens"]:
        if t[0] == "W":
            t = "W%d" % w
        elif t[0] == "H":
            t = "H%d" % ht
        toks.append(t)
    if not any(t[0] == "C" for t in toks):
        toks.append("C420jpeg")
    return ("YUV4MPEG2 " + " ".join(toks) + "\n").encode()


def crop_frame(h, data, x, y, w, ht):
    bps, W, H, cw, ch, _ = geom(h)
    assert h["c"].startswith("420"), "crop: 4:2:0 only"
    out = []
    planes = [(0, W, x, y, w, ht), (W * H, cw, x // 2, y // 2, (w + 1) // 2, (ht + 1) // 2)]
    planes.append((W * H + cw * ch, cw, x // 2, y // 2, (w + 1) // 2, (ht + 1) // 2))
    for off, stride, px, py, pw, ph in planes:
        for r in range(py, py + ph):
            s = (off + r * stride + px) * bps
            out.append(data[s:s + pw * bps])
    return b"".join(out)


def main():
    a = sys.argv[1:]
    op = a[0]
    if op == "cut":
        src, dst, first, count = a[1], a[2], int(a[3]), int(a[4])
        n = 0
        with open(dst + ".tmp", "wb") as o:
            for i, (hdr, h, d) in enumerate(frames(src)):
                if i == 0:
                    o.write(hdr)
                if i < first:
                    continue
                o.write(b"FRAME\n" + d)
                n += 1
                if n == count:
                    break
        assert n == count, "%s has only %d frames from %d" % (src, n, first)
        os.replace(dst + ".tmp", dst)
    elif op == "crop":
        src, dst = a[1], a[2]
        x, y, w, ht = map(int, a[3:7])
        with open(dst + ".tmp", "wb") as o:
            for i, (hdr, h, d) in enumerate(frames(src)):
                if i == 0:
                    o.write(header_with(h, w, ht))
                o.write(b"FRAME\n" + crop_frame(h, d, x, y, w, ht))
        os.replace(dst + ".tmp", dst)
    elif op == "concat":
        dst = a[1]
        with open(dst + ".tmp", "wb") as o:
            first = None
            for src in a[2:]:
                for hdr, h, d in frames(src):
                    if first is None:
                        first = (h["w"], h["h"], h["c"])
                        o.write(hdr)
                    assert (h["w"], h["h"], h["c"]) == first, "concat: different formats"
                    o.write(b"FRAME\n" + d)
        os.replace(dst + ".tmp", dst)
    elif op == "views":
        dst, w, ht, xs, src = a[1], int(a[2]), int(a[3]), [int(v) for v in a[4].split(",")], a[5]
        with open(dst + ".tmp", "wb") as o:
            for i, (hdr, h, d) in enumerate(frames(src)):
                if i == 0:
                    o.write(header_with(h, w, ht))
                for x in xs:
                    o.write(b"FRAME\n" + crop_frame(h, d, x, 0, w, ht))
        os.replace(dst + ".tmp", dst)
    elif op == "toyuv":
        with open(a[2] + ".tmp", "wb") as o:
            for hdr, h, d in frames(a[1]):
                o.write(d)
        os.replace(a[2] + ".tmp", a[2])
    elif op == "wrap":
        src, dst, w, ht, fps, fmt = a[1], a[2], int(a[3]), int(a[4]), a[5], a[6]
        h = {"w": w, "h": ht, "c": fmt}
        size = geom(h)[5]
        extra = " XYSCSS=%s" % fmt.upper() if "p1" in fmt else ""
        with open(src, "rb") as f, open(dst + ".tmp", "wb") as o:
            o.write(("YUV4MPEG2 W%d H%d F%s:1 Ip A1:1 C%s%s\n" % (w, ht, fps, fmt, extra)).encode())
            while True:
                d = f.read(size)
                if len(d) < size:
                    break
                o.write(b"FRAME\n" + d)
        os.replace(dst + ".tmp", dst)
    elif op == "wrapcut":
        src, dst, w, ht, fps, fmt, count = a[1], a[2], int(a[3]), int(a[4]), a[5], a[6], int(a[7])
        size = geom({"w": w, "h": ht, "c": fmt})[5]
        extra = " XYSCSS=%s" % fmt.upper() if "p1" in fmt else ""
        n = 0
        with open(src, "rb") as f, open(dst + ".tmp", "wb") as o:
            o.write(("YUV4MPEG2 W%d H%d F%s Ip A1:1 C%s%s\n" % (w, ht, fps, fmt, extra)).encode())
            while n < count:
                d = f.read(size)
                if len(d) < size:
                    break
                o.write(b"FRAME\n" + d)
                n += 1
        assert n == count, "%s has only %d frames" % (src, n)
        os.replace(dst + ".tmp", dst)
    elif op == "gen":
        dst, w, ht, n, kind = a[1], int(a[2]), int(a[3]), int(a[4]), a[5]
        h = {"w": w, "h": ht, "c": "420jpeg"}
        size = geom(h)[5]
        rng = random.Random(20261204)  # same noise clip on every machine
        with open(dst + ".tmp", "wb") as o:
            o.write(("YUV4MPEG2 W%d H%d F30:1 Ip A1:1 C420jpeg\n" % (w, ht)).encode())
            for _ in range(n):
                if kind == "black":
                    d = bytes([16]) * (w * ht) + bytes([128]) * (size - w * ht)
                else:
                    d = rng.randbytes(size)
                o.write(b"FRAME\n" + d)
        os.replace(dst + ".tmp", dst)
    elif op == "info":
        n = 0
        h = None
        for hdr, h, d in frames(a[1]):
            n += 1
        print(a[1], h["w"], h["h"], h["c"], n)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
