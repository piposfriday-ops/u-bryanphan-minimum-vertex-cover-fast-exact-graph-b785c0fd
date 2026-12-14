"""Minimum vertex cover size for a batch of graphs (N <= 40).

Reads the only file in /input, writes answers to the matching /output file.
A minimum vertex cover is the complement of a maximum independent set, so
each graph is solved as alpha(G) and answered as N - alpha(G).

Method: adjacency as Python-int bitmasks. Isolated and leaf vertices are
reduced away (a leaf can always join some maximum independent set together
with the removal of its neighbour), the graph is split into connected
components, and each remaining component is solved by a Tomita-style
branch and bound on the complement graph -- a maximum clique search whose
bound is a greedy colouring of the complement, i.e. a clique cover of G.
A min-degree greedy independent set seeds the incumbent.
"""

import os


def greedy_alpha(adj, cand):
    """Size of a greedy independent set: repeatedly take a min-degree vertex."""
    cnt = 0
    while cand:
        best_v = -1
        best_d = 99
        c = cand
        while c:
            b = c & -c
            v = b.bit_length() - 1
            c ^= b
            d = (adj[v] & cand).bit_count()
            if d < best_d:
                best_d = d
                best_v = v
        cnt += 1
        cand &= ~(adj[best_v] | (1 << best_v))
    return cnt


def alpha_component(adj, comp_adj, cand):
    """Exact alpha of one connected component via colouring branch and bound
    on the complement graph (maximum clique)."""
    best = [greedy_alpha(adj, cand)]
    ca = comp_adj

    # Root bound: a greedy clique cover of the component caps alpha. When it
    # meets the greedy incumbent the component is already solved -- common
    # for bipartite, dense and planted shapes -- and no search runs at all.
    cover = 0
    p = cand
    while p:
        cover += 1
        avail = p
        while avail:
            b = avail & -avail
            v = b.bit_length() - 1
            p &= ~b
            avail &= ~b
            avail &= adj[v]  # only neighbours of v can share its clique
    if cover <= best[0]:
        return best[0]

    def expand(P, depth):
        # Greedy colouring of the complement induced on P: vertices grouped
        # into colour classes, each class a clique of G, so the colour of a
        # vertex bounds how many more independent vertices can still join.
        verts = []
        colors = []
        p = P
        color = 0
        while p:
            color += 1
            avail = p
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                verts.append(v)
                colors.append(color)
                p &= ~b
                avail &= ~b
                avail &= ~ca[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + colors[i] <= best[0]:
                return
            v = verts[i]
            new_p = P & ca[v]
            if new_p:
                expand(new_p, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            P &= ~(1 << v)

    expand(cand, 0)
    return best[0]


def alpha(adj, n):
    """Exact size of a maximum independent set."""
    full = (1 << n) - 1
    comp_adj = [full & ~adj[v] & ~(1 << v) for v in range(n)]

    # Reductions: isolated vertices join the set; for a leaf, some maximum
    # independent set contains the leaf, so take it and drop its neighbour.
    cand = full
    add = 0
    while True:
        c = cand
        acted = False
        while c:
            b = c & -c
            v = b.bit_length() - 1
            c ^= b
            nb = adj[v] & cand
            if nb == 0:
                cand &= ~b
                add += 1
                acted = True
                break
            if nb & (nb - 1) == 0:
                cand &= ~(b | nb)
                add += 1
                acted = True
                break
        if not acted:
            break
    if not cand:
        return add

    # Split into connected components and solve each apart.
    total = add
    remaining = cand
    while remaining:
        lsb = remaining & -remaining
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                v = b.bit_length() - 1
                f ^= b
                nb |= adj[v]
            frontier = nb & remaining & ~comp
            comp |= frontier
        remaining &= ~comp
        if comp & (comp - 1) == 0:
            total += 1  # a single vertex left after reductions
        elif comp.bit_count() == 2:
            total += 1  # a single edge
        else:
            total += alpha_component(adj, comp_adj, comp)
    return total


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as fh:
        data = fh.read()
    it = iter(map(int, data.split()))
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(n - alpha(adj, n)))
    with open('/output/' + name[:-2] + 'out', 'w') as fh:
        fh.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
