import os


def _bisect_right_int(a, x):
    lo = 0
    hi = len(a)
    while lo < hi:
        m = (lo + hi) >> 1
        if a[m] <= x:
            lo = m + 1
        else:
            hi = m
    return lo


def _bisect_right_v(a, min_v, mask):
    lo = 0
    hi = len(a)
    while lo < hi:
        m = (lo + hi) >> 1
        if (a[m] & mask) <= min_v:
            lo = m + 1
        else:
            hi = m
    return lo


def _solve_mitm_small(W, ws, vs, tot_v):
    n = len(ws)
    mid = n >> 1
    shift = tot_v.bit_length()
    mask = (1 << shift) - 1
    w_lim = (W << shift) | mask

    L = [0]
    for i in range(mid):
        d = (ws[i] << shift) | vs[i]
        L += [x + d for x in L]
    L.sort()

    Lp = []
    app = Lp.append
    max_v = -1
    for x in L:
        if x > w_lim:
            break
        v = x & mask
        if v > max_v:
            app(x)
            max_v = v

    R = [0]
    for i in range(mid, n):
        d = (ws[i] << shift) | vs[i]
        R += [x + d for x in R]
    R.sort()

    best = max_v
    j = len(Lp) - 1
    lp_j = Lp[j]
    lp_v = lp_j & mask
    prev_vr = -1
    for x in R:
        if x > w_lim:
            break
        vr = x & mask
        if vr <= prev_vr:
            continue
        prev_vr = vr
        lim = w_lim - x + vr
        if lp_j > lim:
            while lp_j > lim:
                j -= 1
                lp_j = Lp[j]
            lp_v = lp_j & mask
        cand = vr + lp_v
        if cand > best:
            best = cand
    return best


def _solve_mitm(W, ws, vs, tot_v, lb=0):
    n = len(ws)
    if n <= 16:
        ans = _solve_mitm_small(W, ws, vs, tot_v)
        return ans if ans > lb else lb

    order = sorted(range(n), key=ws.__getitem__)
    ws = [ws[i] for i in order]
    vs = [vs[i] for i in order]

    # Defer 1 heaviest item for n >= 24 to halve R_base sort work
    l_cnt = n >> 1
    r_defer = 1 if n >= 24 else 0
    r_end = n - r_defer

    shift = tot_v.bit_length()
    mask = (1 << shift) - 1
    w_lim = (W << shift) | mask

    L = [0]
    for i in range(l_cnt):
        d = (ws[i] << shift) | vs[i]
        L.extend(list(map(d.__add__, L)))
    L.sort()
    if L[-1] > w_lim:
        L = L[:_bisect_right_int(L, w_lim)]

    Lp = []
    app = Lp.append
    max_v = -1
    for x in L:
        v = x & mask
        if v > max_v:
            app(x)
            max_v = v

    R = [0]
    cur_w = 0
    for i in range(l_cnt, r_end):
        wi = ws[i]
        cur_w += wi
        d = (wi << shift) | vs[i]
        if cur_w > W:
            cap = w_lim - d
            R.extend([x + d for x in R if x <= cap])
        else:
            R.extend(list(map(d.__add__, R)))
    R.sort()
    if R[-1] > w_lim:
        R = R[:_bisect_right_int(R, w_lim)]

    best = max_v if max_v > lb else lb
    lp_last = len(Lp) - 1

    if r_defer == 0:
        j = lp_last
        lp_j = Lp[j]
        lp_v = lp_j & mask
        prev_vr = best - max_v
        for x in R:
            vr = x & mask
            if vr <= prev_vr:
                continue
            prev_vr = vr
            lim = w_lim - x + vr
            if lp_j > lim:
                while lp_j > lim:
                    j -= 1
                    lp_j = Lp[j]
                lp_v = lp_j & mask
            cand = vr + lp_v
            if cand > best:
                best = cand
                t = best - max_v
                if t > prev_vr:
                    prev_vr = t
        return best

    Rp = []
    app_r = Rp.append
    max_vr = -1
    for x in R:
        v = x & mask
        if v > max_vr:
            app_r(x)
            max_vr = v

    defs = [(ws[n - 1], vs[n - 1]), (0, 0)]
    for dw, dv in defs:
        rem_w = W - dw
        if rem_w < 0:
            continue
        rem_w_lim = (rem_w << shift) | mask
        hi = len(Rp) if Rp[-1] <= rem_w_lim else _bisect_right_int(Rp, rem_w_lim)
        if hi == 0:
            continue
        min_vr = best - max_v - dv
        lo = 0 if min_vr < 0 else _bisect_right_v(Rp, min_vr, mask)
        if lo >= hi:
            continue

        x0 = Rp[lo]
        vr0 = x0 & mask
        lim0 = rem_w_lim - x0 + vr0
        if Lp[lp_last] <= lim0:
            j = lp_last
        else:
            j = _bisect_right_int(Lp, lim0) - 1
        lp_j = Lp[j]
        lp_v = lp_j & mask
        best_m_dv = best - dv

        for x in Rp[lo:hi]:
            vr = x & mask
            lim = rem_w_lim - x + vr
            if lp_j > lim:
                while lp_j > lim:
                    j -= 1
                    lp_j = Lp[j]
                lp_v = lp_j & mask
            s = vr + lp_v
            if s > best_m_dv:
                best_m_dv = s
        if best_m_dv + dv > best:
            best = best_m_dv + dv

    return best


def _solve_dp_cap(W, ws, vs):
    n = len(ws)
    dp = [0] * (W + 1)
    suf = [0] * (n + 1)
    s = 0
    for i in range(n - 1, -1, -1):
        s += ws[i]
        suf[i] = s

    for i in range(n):
        w = ws[i]
        v = vs[i]
        lo = W - suf[i + 1]
        if lo < w:
            lo = w
        if lo <= W:
            dp[lo:] = map(max, dp[lo:], map(v.__add__, dp[lo - w:W + 1 - w]))
    return dp[W]


def _solve_dp_val(W, ws, vs, max_v):
    inf = W + 1
    dp = [inf] * (max_v + 1)
    dp[0] = 0
    pref = 0
    for w, v in zip(ws, vs):
        pref += v
        hi = max_v if pref > max_v else pref
        if v <= hi:
            dp[v:hi + 1] = map(min, dp[v:hi + 1], map(w.__add__, dp[:hi + 1 - v]))
    for c in range(max_v, -1, -1):
        if dp[c] <= W:
            return c
    return 0


def _expanding_core(W, sw, sv, max_states):
    n = len(sw)
    gw = 0
    gv = 0
    b = 0
    while b < n and gw + sw[b] <= W:
        gw += sw[b]
        gv += sv[b]
        b += 1
    if b == n:
        return gv, True, b, gw, gv

    rem = W - gw
    best = gv
    rw = rem
    rv = gv
    for i in range(b + 1, n):
        wi = sw[i]
        if wi <= rw:
            rw -= wi
            rv += sv[i]
            if rw == 0:
                break
    if rv > best:
        best = rv

    wb = sw[b]
    vb = sv[b]
    root_ub = gv + (rem * vb) // wb
    if best >= root_ub:
        return best, True, b, gw, gv

    if b > 0:
        end_add = b + 20 if b + 20 < n else n
        start_drop = b - 10 if b > 10 else 0
        for drop in range(b - 1, start_drop - 1, -1):
            cw = rem + sw[drop]
            cv = gv - sv[drop]
            for add in range(b, end_add):
                wa = sw[add]
                if wa <= cw:
                    cw -= wa
                    cv += sv[add]
                    if cw == 0:
                        break
            if cv > best:
                best = cv
        if best >= root_ub:
            return best, True, b, gw, gv

    st_w = [gw]
    st_v = [gv]
    l = b - 1
    r = b
    sentinel = 1 << 80

    while st_w and (l >= 0 or r < n):
        if r < n:
            wi = sw[r]
            vi = sv[r]
            r += 1
            ns = len(st_w)
            mw = []
            mv = []
            mw_app = mw.append
            mv_app = mv.append
            i = 0
            j = 0
            max_v = -1
            has_r = r < n
            wr = sw[r] if has_r else 0
            vr = sv[r] if has_r else 0
            has_l = l >= 0
            wl = sw[l] if has_l else 0
            vl = sv[l] if has_l else 0

            sw_i = st_w[0]
            tw_j = sw_i + wi
            while True:
                if sw_i < tw_j:
                    w = sw_i
                    v = st_v[i]
                    i += 1
                    sw_i = st_w[i] if i < ns else sentinel
                elif tw_j < sw_i:
                    w = tw_j
                    v = st_v[j] + vi
                    j += 1
                    tw_j = st_w[j] + wi if j < ns else sentinel
                else:
                    if i >= ns:
                        break
                    w = sw_i
                    v1 = st_v[i]
                    v2 = st_v[j] + vi
                    v = v1 if v1 >= v2 else v2
                    i += 1
                    j += 1
                    sw_i = st_w[i] if i < ns else sentinel
                    tw_j = st_w[j] + wi if j < ns else sentinel

                if v > max_v:
                    max_v = v
                    if w <= W:
                        if v > best:
                            best = v
                            if best >= root_ub:
                                return best, True, b, gw, gv
                        if has_r and v + ((W - w) * vr) // wr > best:
                            mw_app(w)
                            mv_app(v)
                    else:
                        if has_l and (v - best - 1) * wl >= (w - W) * vl:
                            mw_app(w)
                            mv_app(v)

            st_w = mw
            st_v = mv
            if len(st_w) > max_states:
                return best, False, b, gw, gv

        if l >= 0 and st_w:
            wi = sw[l]
            vi = sv[l]
            l -= 1
            ns = len(st_w)
            mw = []
            mv = []
            mw_app = mw.append
            mv_app = mv.append
            i = 0
            j = 0
            max_v = -1
            has_r = r < n
            wr = sw[r] if has_r else 0
            vr = sv[r] if has_r else 0
            has_l = l >= 0
            wl = sw[l] if has_l else 0
            vl = sv[l] if has_l else 0

            sw_i = st_w[0]
            tw_j = sw_i - wi
            while True:
                if sw_i < tw_j:
                    w = sw_i
                    v = st_v[i]
                    i += 1
                    sw_i = st_w[i] if i < ns else sentinel
                elif tw_j < sw_i:
                    w = tw_j
                    v = st_v[j] - vi
                    j += 1
                    tw_j = st_w[j] - wi if j < ns else sentinel
                else:
                    if i >= ns:
                        break
                    w = sw_i
                    v1 = st_v[i]
                    v2 = st_v[j] - vi
                    v = v1 if v1 >= v2 else v2
                    i += 1
                    j += 1
                    sw_i = st_w[i] if i < ns else sentinel
                    tw_j = st_w[j] - wi if j < ns else sentinel

                if v > max_v:
                    max_v = v
                    if w <= W:
                        if v > best:
                            best = v
                            if best >= root_ub:
                                return best, True, b, gw, gv
                        if has_r and v + ((W - w) * vr) // wr > best:
                            mw_app(w)
                            mv_app(v)
                    else:
                        if has_l and (v - best - 1) * wl >= (w - W) * vl:
                            mw_app(w)
                            mv_app(v)

            st_w = mw
            st_v = mv
            if len(st_w) > max_states:
                return best, False, b, gw, gv

    return best, True, b, gw, gv


def _solve_filtered(W, ws, vs, tw, tv):
    n = len(ws)
    if n == 0:
        return 0
    if tw <= W:
        return tv
    if n == 1:
        return vs[0]
    if n == 2:
        return vs[0] if vs[0] > vs[1] else vs[1]
    if n == 3:
        w0, w1, w2 = ws
        v0, v1, v2 = vs
        best = v0 if v0 > v1 else v1
        if v2 > best:
            best = v2
        if w0 + w1 <= W and v0 + v1 > best:
            best = v0 + v1
        if w0 + w2 <= W and v0 + v2 > best:
            best = v0 + v2
        if w1 + w2 <= W and v1 + v2 > best:
            best = v1 + v2
        return best
    if n <= 12:
        return _solve_mitm_small(W, ws, vs, tv)

    order = sorted(range(n), key=lambda i: vs[i] / ws[i], reverse=True)
    sw = [ws[i] for i in order]
    sv = [vs[i] for i in order]
    # Exact cross-multiplication fixup for floating-point ratio ties
    for i in range(1, n):
        j = i
        while j > 0 and sv[j - 1] * sw[j] < sv[j] * sw[j - 1]:
            sw[j - 1], sw[j] = sw[j], sw[j - 1]
            sv[j - 1], sv[j] = sv[j], sv[j - 1]
            j -= 1

    max_states = 250 if n <= 30 else 15000
    best, done, b, gw, gv = _expanding_core(W, sw, sv, max_states)
    if done:
        return best

    # Exact LP reduced-cost fixing before fallback
    p = sv[b]
    q = sw[b]
    n_ub = gv * q + p * (W - gw)
    thresh = (best + 1) * q
    if n_ub < thresh:
        return best

    fixed_w = 0
    fixed_v = 0
    rw = []
    rv = []
    for i in range(n):
        wi = sw[i]
        vi = sv[i]
        c = vi * q - p * wi
        if c > 0:
            if n_ub - c < thresh:
                fixed_w += wi
                fixed_v += vi
            else:
                rw.append(wi)
                rv.append(vi)
        elif c < 0:
            if n_ub + c >= thresh:
                rw.append(wi)
                rv.append(vi)
        else:
            rw.append(wi)
            rv.append(vi)

    w_rem = W - fixed_w
    if w_rem < 0:
        return best
    if not rw:
        return fixed_v if fixed_v > best else best

    tw_rem = sum(rw)
    tv_rem = sum(rv)
    if tw_rem <= w_rem:
        cand = fixed_v + tv_rem
        return cand if cand > best else best
    if fixed_v + tv_rem <= best:
        return best

    m = len(rw)
    cap_cost = m * w_rem
    val_ub = n_ub // q - fixed_v
    if val_ub > tv_rem:
        val_ub = tv_rem
    val_cost = m * val_ub

    if m <= 30 and ((cap_cost > 200000 and val_cost > 200000) or ((1 << (m >> 1)) << 2) < (cap_cost if cap_cost < val_cost else val_cost)):
        cand = fixed_v + _solve_mitm(w_rem, rw, rv, tv_rem, best - fixed_v)
    elif cap_cost <= val_cost:
        cand = fixed_v + _solve_dp_cap(w_rem, rw, rv)
    else:
        cand = fixed_v + _solve_dp_val(w_rem, rw, rv, val_ub)
    return cand if cand > best else best


def _reduce_small_w(W, ws, vs, check_w=True):
    half = W >> 1
    best_hi = [0] * (W + 1)
    buckets = [[] for _ in range(half + 1)]
    b_apps = [b.append for b in buckets]
    if check_w:
        for w, v in zip(ws, vs):
            if w <= W:
                if w > half:
                    if v > best_hi[w]:
                        best_hi[w] = v
                elif v > 0:
                    b_apps[w](v)
    else:
        for w, v in zip(ws, vs):
            if w > half:
                if v > best_hi[w]:
                    best_hi[w] = v
            elif v > 0:
                b_apps[w](v)

    u_w = []
    u_v = []
    tw = 0
    tv = 0
    for w in range(1, half + 1):
        b = buckets[w]
        if not b:
            continue
        limit = W // w
        if len(b) > limit:
            b.sort(reverse=True)
            b = b[:limit]
        k = len(b)
        u_w.extend([w] * k)
        u_v.extend(b)
        tw += w * k
        tv += sum(b)

    for w in range(half + 1, W + 1):
        v = best_hi[w]
        if v > 0:
            u_w.append(w)
            u_v.append(v)
            tw += w
            tv += v
    return u_w, u_v, tw, tv


def solve_batch(raw_bytes):
    tokens = raw_bytes.split()
    t = int(tokens[0])
    out = []
    out_app = out.append

    if t >= 100:
        # Bulk C conversion avoids per-token Python int() overhead on many small cases
        nums = list(map(int, tokens))
        idx = 1
        for _ in range(t):
            n_raw = nums[idx]
            W = nums[idx + 1]
            start = idx + 2
            end = start + (n_raw << 1)
            idx = end
            if n_raw == 0 or W == 0:
                out_app("0")
                continue
            ws = []
            vs = []
            tw = 0
            tv = 0
            w_app = ws.append
            v_app = vs.append
            for k in range(start, end, 2):
                w = nums[k]
                if w <= W:
                    v = nums[k + 1]
                    if v > 0:
                        w_app(w)
                        v_app(v)
                        tw += w
                        tv += v
            if W <= 512 and len(ws) > (W << 1):
                ws, vs, tw, tv = _reduce_small_w(W, ws, vs, False)
            out_app(str(_solve_filtered(W, ws, vs, tw, tv)))
        return "\n".join(out) + "\n"

    idx = 1

    for _ in range(t):
        n_raw = int(tokens[idx])
        w_tok = tokens[idx + 1]
        W = int(w_tok)
        start = idx + 2
        end = start + (n_raw << 1)
        idx = end

        if n_raw == 0 or W == 0:
            out_app("0")
            continue

        if n_raw < 16:
            ws = []
            vs = []
            tw = 0
            tv = 0
            w_app = ws.append
            v_app = vs.append
            for k in range(start, end, 2):
                w = int(tokens[k])
                if w <= W:
                    v = int(tokens[k + 1])
                    if v > 0:
                        w_app(w)
                        v_app(v)
                        tw += w
                        tv += v
            out_app(str(_solve_filtered(W, ws, vs, tw, tv)))
            continue

        w_toks = tokens[start:end:2]
        v_toks = tokens[start + 1:end:2]
        max_w_len = max(map(len, w_toks))
        if n_raw * (10 ** max_w_len) <= W:
            out_app(str(sum(map(int, v_toks))))
            continue

        w_len = len(w_tok)
        if max_w_len < w_len:
            ws_all = list(map(int, w_toks))
            if n_raw <= W and sum(ws_all) <= W:
                out_app(str(sum(map(int, v_toks))))
                continue
            vs_all = list(map(int, v_toks))
            if W <= 512 and n_raw > (W << 1):
                ws, vs, tw, tv = _reduce_small_w(W, ws_all, vs_all, False)
            else:
                ws = []
                vs = []
                tw = 0
                tv = 0
                w_app = ws.append
                v_app = vs.append
                for w, v in zip(ws_all, vs_all):
                    if v > 0:
                        w_app(w)
                        v_app(v)
                        tw += w
                        tv += v
            out_app(str(_solve_filtered(W, ws, vs, tw, tv)))
            continue

        if W <= 512 and n_raw > (W << 1) and max_w_len == w_len:
            ws_all = list(map(int, w_toks))
            vs_all = list(map(int, v_toks))
            ws, vs, tw, tv = _reduce_small_w(W, ws_all, vs_all, True)
            out_app(str(_solve_filtered(W, ws, vs, tw, tv)))
            continue

        # Byte-level filtering avoids int() on items heavier than W
        wb_keep = []
        vb_keep = []
        wk_app = wb_keep.append
        vk_app = vb_keep.append
        for wb, vb in zip(w_toks, v_toks):
            lw = len(wb)
            if (lw < w_len or (lw == w_len and wb <= w_tok)) and vb != b"0":
                wk_app(wb)
                vk_app(vb)

        if not wb_keep:
            out_app("0")
            continue

        ws = list(map(int, wb_keep))
        tw = sum(ws)
        if tw <= W:
            out_app(str(sum(map(int, vb_keep))))
            continue

        vs = list(map(int, vb_keep))
        if W <= 512 and len(ws) > (W << 1):
            ws, vs, tw, tv = _reduce_small_w(W, ws, vs, False)
        else:
            tv = sum(vs)
        out_app(str(_solve_filtered(W, ws, vs, tw, tv)))

    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    in_name = ""
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if not in_name:
        raise FileNotFoundError("No .in file found in input directory")

    with open(os.path.join(in_dir, in_name), "rb") as f:
        raw = f.read()

    result = solve_batch(raw)

    os.umask(0o022)
    out_path = os.path.join(out_dir, in_name[:-3] + ".out")
    with open(out_path, "wb") as f:
        f.write(result.encode("ascii"))
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
