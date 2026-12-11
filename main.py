from os import listdir
import sys
_TABLE = bytes.maketrans(b"#.SE", b"0111")
_REV8 = bytes(int('{:08b}'.format(i)[::-1],2) for i in range(256))

def _rev_bits(x, length):
    seg_bytes = (length+7)//8
    return int.from_bytes(x.to_bytes(seg_bytes,'big').translate(_REV8)[::-1],'big') >> (seg_bytes*8-length)

def _cell_bfs(joined, w, s_pos, e_pos, budget):
    grid = bytearray(b"#" * w + joined + b"#" + b"#" * w)
    g = grid
    start = w + s_pos
    target = w + e_pos
    g[start] = 35
    queue = [start, None]
    append = queue.append
    dist = 0
    pops = 0
    for p in queue:
        if p is None:
            dist += 1; append(None); continue
        pops += 1
        if pops > budget: return None
        if p == target:
            return dist
        n = p-1
        if g[n] != 35: g[n] = 35; append(n)
        n = p+1
        if g[n] != 35: g[n] = 35; append(n)
        n = p-w
        if g[n] != 35: g[n] = 35; append(n)
        n = p+w
        if g[n] != 35: g[n] = 35; append(n)
    return -1

def _segment_solve(joined, w, s_pos, e_pos, branch):
    from heapq import heappush, heappop
    grid = bytearray(b"#" * w + joined + b"#" + b"#" * w)
    g = grid
    start = w + s_pos
    target = w + e_pos
    node_id = {start: 0, target: 1}
    nodes = [start, target]
    b = branch
    while b:
        lsb = b & -b
        pos = w + (lsb.bit_length()-1)
        b ^= lsb
        if pos != start and pos != target:
            node_id[pos] = len(nodes)
            nodes.append(pos)
            g[pos] = 74
    dist = [1 << 30] * len(nodes)
    dist[0] = 0
    heap = [(0, 0)]
    while heap:
        d, u = heappop(heap)
        if u == 1:
            return d
        if d != dist[u]:
            continue
        pos = nodes[u]
        for n in (pos - 1, pos + 1, pos - w, pos + w):
            cell = g[n]
            if cell == 35:
                continue
            if cell > 46:
                v = node_id[n]
                if d + 1 < dist[v]:
                    dist[v] = d + 1
                    heappush(heap, (d + 1, v))
                continue
            prev = pos
            cur = n
            g[cur] = 35
            steps = 1
            direction = n - pos
            while True:
                if direction == 1:
                    wall = g.find(b'#', cur+1)
                    j = g.find(b'J', cur+1, wall)
                    fj = g.find(b'S', cur+1, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    fj = g.find(b'E', cur+1, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    if j >= 0:
                        v = node_id[j]; nd = d + steps + (j - cur)
                        if nd < dist[v]: dist[v] = nd; heappush(heap, (nd, v))
                        break
                    run_end = wall - 1
                    if run_end > cur:
                        g[cur+1:run_end+1] = b'#' * (run_end - cur)
                        steps += run_end - cur; prev = run_end - 1; cur = run_end
                    m = cur - w
                    if m != prev and g[m] != 35:
                        nxt = m; direction = -w
                    else:
                        m = cur + w
                        if m != prev and g[m] != 35:
                            nxt = m; direction = w
                        else:
                            break
                elif direction == -1:
                    wall = g.rfind(b'#', 0, cur)
                    j = g.rfind(b'J', wall+1, cur)
                    fj = g.rfind(b'S', wall+1, cur)
                    if fj > j: j = fj
                    fj = g.rfind(b'E', wall+1, cur)
                    if fj > j: j = fj
                    if j >= 0:
                        v = node_id[j]; nd = d + steps + (cur - j)
                        if nd < dist[v]: dist[v] = nd; heappush(heap, (nd, v))
                        break
                    run_end = wall + 1
                    if run_end < cur:
                        g[run_end:cur] = b'#' * (cur - run_end)
                        steps += cur - run_end; prev = run_end + 1; cur = run_end
                    m = cur - w
                    if m != prev and g[m] != 35:
                        nxt = m; direction = -w
                    else:
                        m = cur + w
                        if m != prev and g[m] != 35:
                            nxt = m; direction = w
                        else:
                            break
                elif direction == w:
                    col = g[cur+w::w]
                    wall = col.find(b'#')
                    j = col.find(b'J', 0, wall)
                    fj = col.find(b'S', 0, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    fj = col.find(b'E', 0, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    if j >= 0:
                        v = node_id[cur + w + j*w]; nd = d + steps + j + 1
                        if nd < dist[v]: dist[v] = nd; heappush(heap, (nd, v))
                        break
                    if wall > 0:
                        g[cur+w:cur+w+wall*w:w] = b'#' * wall
                        steps += wall; prev = cur + (wall-1)*w; cur = cur + wall*w
                    m = cur - 1
                    if m != prev and g[m] != 35:
                        nxt = m; direction = -1
                    else:
                        m = cur + 1
                        if m != prev and g[m] != 35:
                            nxt = m; direction = 1
                        else:
                            break
                else:
                    col = g[cur-w::-w]
                    wall = col.find(b'#')
                    j = col.find(b'J', 0, wall)
                    fj = col.find(b'S', 0, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    fj = col.find(b'E', 0, wall)
                    if fj >= 0 and (j < 0 or fj < j): j = fj
                    if j >= 0:
                        v = node_id[cur - w - j*w]; nd = d + steps + j + 1
                        if nd < dist[v]: dist[v] = nd; heappush(heap, (nd, v))
                        break
                    if wall > 0:
                        g[cur-w:cur-w-wall*w:-w] = b'#' * wall
                        steps += wall; prev = cur - (wall-1)*w; cur = cur - wall*w
                    m = cur - 1
                    if m != prev and g[m] != 35:
                        nxt = m; direction = -1
                    else:
                        m = cur + 1
                        if m != prev and g[m] != 35:
                            nxt = m; direction = 1
                        else:
                            break
                steps += 1
                if g[nxt] > 46:
                    v = node_id[nxt]; nd = d + steps
                    if nd < dist[v]: dist[v] = nd; heappush(heap, (nd, v))
                    break
                prev = cur
                cur = nxt
                g[cur] = 35
    return -1

def _dial(joined, w, s_pos, e_pos, budget):
    grid = bytearray(b"#"*w+joined+b"#" + b"#"*w)
    g = grid; start = w+s_pos; target = w+e_pos
    tr, tc = divmod(target, w)
    BIG = 1<<30; gs = [BIG]*len(g); gs[start] = 0
    sr, sc = divmod(start, w)
    dr = sr-tr
    if dr < 0: dr = -dr
    dc = sc-tc
    if dc < 0: dc = -dc
    h0 = dr+dc
    buckets = [[] for _ in range(h0+64)]; blen = len(buckets)
    buckets[h0].append(start|(sr<<15)|(sc<<22))
    cur = h0; pops = 0; pending = 1
    DL = -1-(1<<22); DR = 1+(1<<22); DU = -w-(1<<15); DD = w+(1<<15)
    while pending > 0:
        bucket = buckets[cur]
        if not bucket:
            cur += 1; continue
        if cur+2 >= blen:
            buckets.extend([[] for _ in range(cur+2-blen+64)]); blen = len(buckets)
        app0 = bucket.append; app2 = buckets[cur+2].append
        while bucket:
            entry = bucket.pop(); pending -= 1
            p = entry&32767; r = (entry>>15)&127; c = entry>>22
            gp = gs[p]
            dr = r-tr
            if dr < 0: dr = -dr
            dc = c-tc
            if dc < 0: dc = -dc
            if gp+dr+dc != cur: continue
            pops += 1
            if pops > budget: return None
            if p == target: return gp
            ng = gp+1
            q = p-1
            if g[q] != 35 and ng < gs[q]:
                gs[q] = ng; pending += 1
                if c <= tc: app2(entry+DL)
                else: app0(entry+DL)
            q = p+1
            if g[q] != 35 and ng < gs[q]:
                gs[q] = ng; pending += 1
                if c < tc: app0(entry+DR)
                else: app2(entry+DR)
            q = p-w
            if g[q] != 35 and ng < gs[q]:
                gs[q] = ng; pending += 1
                if r <= tr: app2(entry+DU)
                else: app0(entry+DU)
            q = p+w
            if g[q] != 35 and ng < gs[q]:
                gs[q] = ng; pending += 1
                if r < tr: app0(entry+DD)
                else: app2(entry+DD)
        cur += 1
    return -1

def _uni_bitset(umask, w, s_bit, e_bit):
    avail = umask ^ s_bit; front = s_bit; dist = 0
    while True:
        front = ((front<<1)|(front>>1)|(front<<w)|(front>>w)) & avail
        if not front: return -1
        if front & e_bit: return dist+1
        avail ^= front
        front = ((front<<1)|(front>>1)|(front<<w)|(front>>w)) & avail
        if not front: return -1
        if front & e_bit: return dist+2
        avail ^= front
        front = ((front<<1)|(front>>1)|(front<<w)|(front>>w)) & avail
        if not front: return -1
        if front & e_bit: return dist+3
        avail ^= front
        front = ((front<<1)|(front>>1)|(front<<w)|(front>>w)) & avail
        if not front: return -1
        if front & e_bit: return dist+4
        avail ^= front
        dist += 4

def _packed_solve(group, ans):
    import bisect
    W = max(m['w'] for m in group)
    table = _TABLE
    segs = []
    total_bits = 0
    for m in group:
        seg_len = m['r']*W + W
        seg_bits = ((seg_len+7)//8)*8
        m['_seg_bits'] = seg_bits
        m['_seg_bytes'] = seg_bits//8
        m['_seg_start'] = total_bits
        total_bits += seg_bits
        pad = b'#'*(W-m['c'])
        seg = b''.join([row+pad for row in m['rows']]) + b'#'*W + b'#'*(seg_bits-seg_len)
        segs.append(seg)
    packed = b''.join(segs)
    total_bytes = total_bits//8
    mask = int(packed.translate(table), 2)
    s_ba = bytearray(total_bytes); e_ba = bytearray(total_bytes)
    for m in group:
        sr, sc = divmod(m['s_pos'], m['w']); er, ec = divmod(m['e_pos'], m['w'])
        so = m['_seg_start'] + sr*W + sc; eo = m['_seg_start'] + er*W + ec
        s_ba[so>>3] |= 1 << (7-(so&7)); e_ba[eo>>3] |= 1 << (7-(eo&7))
    frontier = int.from_bytes(s_ba, 'big'); e_packed = int.from_bytes(e_ba, 'big')
    avail = mask ^ frontier
    active = list(group)
    dist = 0
    finished_since = 0
    zero_cache = {}
    def compact(active, avail, frontier, e_packed, total_bytes):
        ab = avail.to_bytes(total_bytes, 'big'); fb = frontier.to_bytes(total_bytes, 'big'); eb = e_packed.to_bytes(total_bytes, 'big')
        a_parts = []; f_parts = []; e_parts = []; starts = []; nb = 0
        for m in active:
            ob = m['_seg_start']//8; sb = m['_seg_bytes']
            starts.append(nb*8); nb += sb
            a_parts.append(ab[ob:ob+sb]); f_parts.append(fb[ob:ob+sb]); e_parts.append(eb[ob:ob+sb])
            m['_seg_start'] = starts[-1]
        return (int.from_bytes(b''.join(a_parts),'big'), int.from_bytes(b''.join(f_parts),'big'),
                int.from_bytes(b''.join(e_parts),'big'), nb, starts)
    starts = [m['_seg_start'] for m in active]
    while active:
        frontier = ((frontier<<1)|(frontier>>1)|(frontier<<W)|(frontier>>W)) & avail
        if not frontier:
            for m in active: ans[m['i']] = -1
            break
        dist += 1
        avail ^= frontier
        hit = frontier & e_packed
        removed = False
        if hit:
            done = set()
            while hit:
                lsb = hit & -hit
                bit_from_left = total_bytes*8 - lsb.bit_length()
                hit ^= lsb
                j = bisect.bisect_right(starts, bit_from_left) - 1
                if j >= 0:
                    mi = active[j]['i']
                    if mi not in done:
                        done.add(mi); ans[mi] = dist
            if done:
                active = [m for m in active if m['i'] not in done]
                finished_since += len(done); removed = True
                if not active: break
        if dist % 32 == 0 and active:
            fb = frontier.to_bytes(total_bytes, 'big')
            survivors = []
            for m in active:
                ob = m['_seg_start']//8; sb = m['_seg_bytes']
                zb = zero_cache.get(sb)
                if zb is None:
                    zb = b'\x00'*sb; zero_cache[sb] = zb
                if fb[ob:ob+sb] == zb:
                    ans[m['i']] = -1; finished_since += 1; removed = True
                else:
                    survivors.append(m)
            active = survivors
            if not active: break
        if removed and finished_since >= len(active):
            avail, frontier, e_packed, total_bytes, starts = compact(active, avail, frontier, e_packed, total_bytes)
            finished_since = 0
        elif removed:
            starts = [m['_seg_start'] for m in active]

def solve(data):
    tokens = data.split()
    if not tokens:
        return b""
    t = int(tokens[0]); idx = 1
    mazes = []
    for i in range(t):
        r = int(tokens[idx]); c = int(tokens[idx+1]); idx += 2
        rows = tokens[idx:idx+r]; idx += r
        if r*c > 1600 and c*10 > r*13:
            rows = [bytes(col) for col in zip(*rows)]
            r, c = c, r
        w = c+1
        joined = b"#".join(rows)
        mazes.append({'i':i,'r':r,'c':c,'w':w,'rows':rows,'joined':joined,
                      's_pos':joined.find(b"S"),'e_pos':joined.find(b"E"),
                      'length':len(joined),'cells':r*c})
    ans = [None]*t
    packed_direct = []
    table = _TABLE
    for m in mazes:
        joined = m['joined']; length = m['length']; w = m['w']
        s_pos = m['s_pos']; e_pos = m['e_pos']
        if m['cells'] <= 1600:
            packed_direct.append(m); continue
        sr, sc = divmod(s_pos, w); er, ec = divmod(e_pos, w)
        manh = (sr-er if sr>=er else er-sr) + (sc-ec if sc>=ec else ec-sc)
        if s_pos <= length-1-s_pos:
            umask = int(joined.translate(table)[::-1], 2)
            s_bit = 1<<s_pos; e_bit = 1<<e_pos; uni_little = True
        else:
            umask = int(joined.translate(table), 2)
            s_bit = 1<<(length-1-s_pos); e_bit = 1<<(length-1-e_pos); uni_little = False
        open_count = umask.bit_count()
        pw = -1
        if m['cells'] > 3600:
            e_little = e_pos <= length-1-e_pos
            if e_little == uni_little:
                pmask = umask; pe_bit = e_bit; ps_bit = s_bit
            else:
                pmask = _rev_bits(umask, length)
                if e_little: pe_bit = 1<<e_pos; ps_bit = 1<<s_pos
                else: pe_bit = 1<<(length-1-e_pos); ps_bit = 1<<(length-1-s_pos)
            pavail = pmask ^ pe_bit; pfront = pe_bit; pdist = 0; pvis_count = 1
            solved = False
            while pdist < 24:
                pfront = ((pfront<<1)|(pfront>>1)|(pfront<<w)|(pfront>>w)) & pavail
                if not pfront:
                    ans[m['i']] = -1; solved = True; break
                pdist += 1
                if pfront & ps_bit:
                    ans[m['i']] = pdist; solved = True; break
                pavail ^= pfront
                pw = pfront.bit_count()
                pvis_count += pw
                if pdist == 12 and pw <= 2:
                    break
                if pvis_count > 250 and pw >= 12:
                    break
            if solved: continue
        if m['cells'] > 3600 and manh > 48:
            digits = length//30
            if digits >= 300 and (open_count*20 >= m['cells']*19 or pw >= 20 or (open_count*4 >= m['cells']*3 and pw >= 14)):
                a = _dial(joined, w, s_pos, e_pos, manh*digits*9//1000+50)
                if a is not None:
                    ans[m['i']] = a; continue
        if open_count*50 < m['cells']*29:
            m1 = umask<<1; m2 = umask>>1; m3 = umask<<w; m4 = umask>>w
            branch = ((m1&m2&m3)|(m1&m2&m4)|(m1&m3&m4)|(m2&m3&m4)) & umask
            bcount = branch.bit_count()
            if bcount*50 < open_count:
                branch_l = branch if uni_little else _rev_bits(branch, length)
                ans[m['i']] = _segment_solve(joined, w, s_pos, e_pos, branch_l); continue
            if bcount*100 < open_count*12 and (pw if pw > 0 else 3)*45 < length//30:
                ans[m['i']] = _cell_bfs(joined, w, s_pos, e_pos, 1 << 30); continue
        ans[m['i']] = _uni_bitset(umask, w, s_bit, e_bit)
    packed_direct.sort(key=lambda m: m['w'])
    groups = []
    for m in packed_direct:
        if groups and m['w']*2 <= groups[-1][0]['w']*3:
            groups[-1].append(m)
        else:
            groups.append([m])
    for group in groups:
        if len(group) == 1:
            m = group[0]
            joined = m['joined']; length = m['length']
            if m['s_pos'] <= length-1-m['s_pos']:
                umask = int(joined.translate(table)[::-1], 2); s_bit = 1<<m['s_pos']; e_bit = 1<<m['e_pos']
            else:
                umask = int(joined.translate(table), 2); s_bit = 1<<(length-1-m['s_pos']); e_bit = 1<<(length-1-m['e_pos'])
            ans[m['i']] = _uni_bitset(umask, m['w'], s_bit, e_bit)
        else:
            _packed_solve(group, ans)
    return ("\n".join(str(x) for x in ans)+"\n").encode()

def main():
    try: names = listdir("/input")
    except OSError: names = []
    if names:
        name = names[0]
        with open("/input/"+name, "rb") as fh: data = fh.read()
        result = solve(data)
        out_name = name[:-3]+".out" if name.endswith(".in") else name+".out"
        with open("/output/"+out_name, "wb") as fh: fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
if __name__ == "__main__":
    main()
