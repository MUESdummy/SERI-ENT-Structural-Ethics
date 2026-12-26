"""SIE 01. A fixed, selective rule for a synthetic binary proposition.

All constants below are design assumptions. No training, fitting or random
tie-breaking is involved. There is no probability or SERI score here.

1. Each declared, traceable origin that speaks with one voice gets one vote.
   An origin claiming both directions can only count against commitment.
   Untraceable dissent is counted as one additional possible origin. Missing
   provenance cannot contribute a supporting vote. Require a strict majority
   in this adverse count and at least two supporting origins each with a
   minimum historical record of six correct in ten across its copies.

2. Check the same direction under a different evidence model. A record of k
   successes in ten gives strength 1 + max(0, k - 5). Low historical accuracy
   never reverses a vote. Retain the full strength of neutral support, half
   for a claim aligned with a disclosed interest, and three quarters when
   interests are unknown or run counter to the claim. Opposing a sponsor
   does not establish independence. For each supporting origin use its
   weakest such discounted strength. Give each opposing origin its strongest
   undiscounted dissent, even if disputed, and group all untraced dissent
   into a single adverse contribution.

   Let S be the total discounted support, O the opposing mass, and M the
   largest concentration of S in one method OR one region. A supporting
   origin can be exposed to several labels, but only once per label. Use the
   larger single concentration to avoid multiplying two potentially related
   penalties. Remove half the concentration above S/2. This costs at most
   one quarter of S. Commit only with at least 60% of the remaining mass
   on the supporting side. Multiply all terms by four to keep exact integers.

Report identifiers, prestige and institutional type play no role. The test
fails its structural specification if permutation, exact duplication with a
different report ID, an authority-only swap, or complete direction reversal
breaks the corresponding invariance or symmetry. Any error on a shared
cause refutes a claim of perfect protection. A lower selective error coupled
to lower coverage alone cannot establish general superiority.

The rule trusts the supplied lineage map, historical records and labels.
A shared hidden source can fool it. One anonymous bucket can undercount
distinct dissenters. Geography and method are imperfect dependence proxies.
No ancestry, incentive, honesty or provenance is inferred from raw text.
"""

YES, NO, UNKNOWN = "نعم", "لا", "لا أعلم"
_UNTRACED = "مجهول"


def decide(rows):
    """Return نعم, لا or لا أعلم from currently visible report records."""
    roots = {}
    for row in rows:
        origin = row["الأصل"]
        claim = row["القول"]
        k = row["السجل"]
        interest = row["المصلحة"]
        method = row["الطريقة"]
        region = row["المنطقة"]
        if (claim not in (YES, NO) or type(k) is not int or not 0 <= k <= 10
                or interest not in (YES, NO, "محايدة", "مجهولة")
                or not origin or not method or not region):
            return UNKNOWN
        strength = k - 4 if k > 5 else 1
        factor = 4 if interest == "محايدة" else 2 if interest == claim else 3
        discounted = strength * factor
        side = 1 if claim == YES else 2
        root = roots.get(origin)
        # [directions, strongest yes, strongest no, least support, lowest k,
        #  methods exposed, regions exposed]. Strengths are in quarter units.
        if root is None:
            root = [side, 0, 0, discounted, k, {method}, {region}]
            roots[origin] = root
        else:
            root[0] |= side
            if discounted < root[3]:
                root[3] = discounted
            if k < root[4]:
                root[4] = k
            root[5].add(method)
            root[6].add(region)
        if strength * 4 > root[side]:
            root[side] = strength * 4

    balance = 0
    disputed = 0
    for origin, root in roots.items():
        if origin == _UNTRACED:
            continue
        if root[0] == 3:
            disputed += 1
        else:
            balance += 1 if root[0] == 1 else -1
    if abs(balance) <= disputed:
        return UNKNOWN
    leader = 1 if balance > 0 else 2
    other = 3 - leader
    anonymous = roots.get(_UNTRACED)
    if anonymous and anonymous[other] and abs(balance) <= disputed + 1:
        return UNKNOWN

    support = opposition = capable = peak = 0
    methods, regions = {}, {}
    for origin, root in roots.items():
        if origin == _UNTRACED or root[0] != leader:
            opposition += root[other]
            continue
        capable += root[4] >= 6
        vote = root[3]
        support += vote
        for clusters, labels in ((methods, root[5]), (regions, root[6])):
            for label in labels:
                mass = clusters.get(label, 0) + vote
                clusters[label] = mass
                if mass > peak:
                    peak = mass
    if capable < 2:
        return UNKNOWN
    # 4 * (S - max(0, M - S/2) / 2) >= 4 * 1.5 * O.
    if 4 * support - max(0, 2 * peak - support) < 6 * opposition:
        return UNKNOWN
    return YES if leader == 1 else NO
