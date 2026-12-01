"""Build Rock-II .RCK feature structures from compact dependency specs.

Each node is a head word with its dependents in surface order. Dependents
attach to the head nearest-first, giving the binary SUBCAT tree used by the
1993 inputs (see RESULT10.RCK). Output is KS C 5601 with CRLF line endings.
"""
import sys


class N:
    """kind: V (predicate), N (noun), A (adverb), D (determiner)."""

    def __init__(self, kind, stem, surface, syn=(), deps=()):
        self.kind, self.stem, self.surface = kind, stem, surface
        self.syn, self.deps = list(syn), list(deps)

    def words(self):
        out = []
        for _, d in self.deps:
            out += d.words()
        return out + [self.surface]


def V(stem, surface, syn, deps=()):
    return N("V", stem, surface, syn, deps)


def Nn(stem, surface, deps=(), plural=False, nnform="NORMLN"):
    syn = [("NNFORM", nnform)] + ([("PLURAL", "+")] if plural else [])
    return N("N", stem, surface, syn, deps)


def A(word):
    return N("A", word, word, [("AVFORM", "STTADV")])


def D(word):
    return N("D", word, word, [("PNFORM", "DIRPRE")])


CAT = {"V": "VERBP", "N": "NOUNP", "A": "ADVBP", "D": "PRENP"}
LEAF = {"V": "PRED", "N": "REF", "A": "REF", "D": "REF"}


def sem_arcs(node, deps):
    arcs = [(f, sem_arcs(d, d.deps)) for f, d in deps]
    return arcs + [(LEAF[node.kind], node.stem)]


def fmt_arcs(arcs, ind):
    lines = []
    for i, (k, v) in enumerate(arcs):
        pre = "" if i == 0 else " " * ind
        if isinstance(v, str):
            lines.append(f"{pre}({k:<7} {v})")
        else:
            inner = fmt_arcs(v, ind + 9)
            inner[-1] += ")"
            lines.append(f"{pre}({k:<7} " + inner[0])
            lines += inner[1:]
    return lines


def block(node, k, feat, ind):
    """Lines for the node with its nearest k dependents attached."""
    deps = node.deps[len(node.deps) - k:]
    words = []
    for _, d in deps:
        words += d.words()
    words.append(node.surface)
    sp = " " * ind
    out = [f"(POS     {'_'.join(words)})", f"{sp} (CAT     {CAT[node.kind]})"]
    syn = fmt_arcs(node.syn, ind + 18) if node.syn else ["(NONE    -)"]
    syn[-1] += ")"
    out.append(f"{sp} (HEAD    (SYN    " + syn[0])
    out += syn[1:]
    arcs = sem_arcs(node, deps)
    if node.kind != "V" and feat:
        arcs = [(feat, arcs)]
    sem = fmt_arcs(arcs, ind + 18)
    sem[-1] += "))"
    out.append(f"{sp}          (SEM    " + sem[0])
    out += sem[1:]
    if k > 0:
        f, d = deps[0]
        head = block(node, k - 1, feat, ind + 18)
        dep = block(d, len(d.deps), f, ind + 18)
        head[-1] += ")"
        dep[-1] += "))"
        out.append(f"{sp} (SUBCAT  (HEADD  " + head[0])
        out += head[1:]
        out.append(f"{sp}          ({f:<6} " + dep[0])
        out += dep[1:]
    return out


def render(root, comment):
    lines = ["[해석결과]", ""] + [f"// {c}".rstrip() for c in comment] + [""]
    body = block(root, len(root.deps), None, 0)
    body[0] = "(" + body[0]
    body[-1] += ")"
    lines += body + [""]
    return "\r\n".join(lines).encode("cp949")


if __name__ == "__main__":
    sys.exit("import this module")
