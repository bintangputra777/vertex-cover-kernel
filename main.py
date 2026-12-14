import os
import sys


def max_clique(comp_adj, mask):
    """Size of a maximum clique in the graph given by comp_adj over mask.

    Bitset branch and bound (Tomita-style): greedy colouring of the
    candidate set gives an ordering plus a colour bound per vertex;
    vertices are tried from the largest colour down.
    """
    # Greedy cliques for an initial lower bound, scanning vertices in
    # decreasing degree order from a few rotations of that order.
    verts = []
    m = mask
    while m:
        lsb = m & -m
        v = lsb.bit_length() - 1
        verts.append(((comp_adj[v] & mask).bit_count(), v))
        m ^= lsb
    verts.sort(reverse=True)
    best = 0
    for s in range(min(6, len(verts))):
        cand = mask
        size = 0
        for _, v in verts[s:] + verts[:s]:
            if cand >> v & 1:
                size += 1
                cand &= comp_adj[v]
                if not cand:
                    break
        if size > best:
            best = size

    def expand(cand, depth):
        nonlocal best
        # Greedy colouring: order[] with non-decreasing colours[].
        order = []
        colours = []
        uncoloured = cand
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                colours.append(colour)
                uncoloured ^= lsb
                avail &= ~comp_adj[v]
                avail ^= lsb
        for i in range(len(order) - 1, -1, -1):
            if depth + colours[i] <= best:
                return
            v = order[i]
            new_cand = cand & comp_adj[v]
            if new_cand:
                expand(new_cand, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            cand ^= 1 << v

    expand(mask, 0)
    return best


def matching_size(adj, left_mask, mask):
    """Maximum matching size in a bipartite graph (Kuhn's algorithm).

    left_mask is one part; neighbours are taken inside mask.
    """
    match_to = [-1] * len(adj)
    seen = [0] * len(adj)
    stamp = 0

    # Left vertices in increasing degree order augment faster.
    left = []
    m = left_mask
    while m:
        lsb = m & -m
        v = lsb.bit_length() - 1
        left.append(((adj[v] & mask).bit_count(), v))
        m ^= lsb
    left.sort()

    sys.setrecursionlimit(10000)

    def augment(v):
        nbrs = adj[v] & mask
        while nbrs:
            lsb = nbrs & -nbrs
            to = lsb.bit_length() - 1
            nbrs ^= lsb
            if seen[to] == stamp:
                continue
            seen[to] = stamp
            if match_to[to] < 0 or augment(match_to[to]):
                match_to[to] = v
                return True
        return False

    # Greedy pre-matching: most left vertices match immediately, so the
    # augmenting-path search only runs for the rest.
    result = 0
    unmatched = []
    for _, v in left:
        nbrs = adj[v] & mask
        while nbrs:
            lsb = nbrs & -nbrs
            to = lsb.bit_length() - 1
            if match_to[to] < 0:
                match_to[to] = v
                result += 1
                break
            nbrs ^= lsb
        else:
            unmatched.append(v)
    for v in unmatched:
        stamp += 1
        if augment(v):
            result += 1
    return result


def solve(adj, mask):
    """Exact minimum vertex cover size of the induced subgraph on mask."""
    total = 0
    while True:
        # Kernel reductions: drop isolated vertices; a degree-1 vertex
        # forces its only neighbour into some minimum cover.
        reduced = True
        deg_sum = 0
        while reduced and mask:
            reduced = False
            deg_sum = 0
            m = mask
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                nbrs = adj[v] & mask
                d = nbrs.bit_count()
                deg_sum += d
                if d == 0:
                    mask ^= lsb
                    reduced = True
                elif d == 1:
                    total += 1
                    mask &= ~(nbrs | lsb)
                    reduced = True
                    break
                m ^= lsb
        if not mask:
            return total

        # A bipartite graph on n vertices has average degree at most
        # n/2; denser than that, skip the colouring flood entirely and
        # go straight to the complement-clique search.
        n = mask.bit_count()
        if deg_sum * 2 > n * n:
            bipartite = False
            side = 0
            comp = mask
        else:
            # Flood one component, 2-colouring it on the way.
            start = mask & -mask
            comp = start
            side = start          # vertices coloured 0
            frontier = start
            parity = 0
            bipartite = True
            while frontier:
                nbrs = 0
                f = frontier
                while f:
                    lsb = f & -f
                    nbrs |= adj[lsb.bit_length() - 1]
                    f ^= lsb
                nbrs &= mask
                if parity == 0:
                    if nbrs & side:
                        bipartite = False
                else:
                    if nbrs & (comp ^ side):
                        bipartite = False
                new = nbrs & ~comp
                if parity == 1:
                    side |= new
                comp |= new
                frontier = new
                parity ^= 1

        if comp != mask:
            return total + solve(adj, comp) + solve(adj, mask ^ comp)
        break

    if bipartite:
        # Koenig: minimum vertex cover = maximum matching.
        return total + matching_size(adj, side, mask)

    # Non-bipartite: cover = n - (maximum independent set), and an
    # independent set here is a clique in the complement graph.
    comp_adj = [0] * len(adj)
    m = mask
    while m:
        lsb = m & -m
        v = lsb.bit_length() - 1
        comp_adj[v] = mask & ~adj[v] & ~lsb
        m ^= lsb
    return total + n - max_clique(comp_adj, mask)


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        m_edges = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m_edges):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(solve(adj, (1 << n) - 1)))
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out = run(data)
        try:
            with open("/output/" + name[:-3] + ".out", "wb") as fh:
                fh.write(out)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open("/output/" + name[:-3] + ".out", "wb") as fh:
                fh.write(out)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
