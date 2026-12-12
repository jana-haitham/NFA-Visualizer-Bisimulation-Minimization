"""Associated bipartite graph for NFA bisimulation.

V0 nodes are state pairs (p,q).
V1 nodes are transition challenges (direction, p, q, symbol, chosen_successor).
A V0 node must answer every challenge (AND); a V1 challenge needs at least
one matching response (OR). This captures the two-sided NFA bisimulation rule.
"""
from dataclasses import dataclass
from typing import Dict, Hashable, List, Set, Tuple

@dataclass
class AssociatedGraph:
    v0: Set[tuple]
    v1: Set[tuple]
    v0_to_v1: Dict[tuple, List[tuple]]
    v1_to_v0: Dict[tuple, List[tuple]]

def build_associated_graph(nfa):
    states = sorted(nfa.states)
    alphabet = sorted(nfa.alphabet)
    v0 = {(p, q) for p in states for q in states}
    v1 = set()
    v0_to_v1 = {pair: [] for pair in v0}
    v1_to_v0 = {}

    for p, q in v0:
        # Each transition from p must be matched by q.
        for a in alphabet:
            for p_next in sorted(nfa.successors(p, a)):
                challenge = ("LEFT", p, q, a, p_next)
                v1.add(challenge)
                v0_to_v1[(p, q)].append(challenge)
                v1_to_v0[challenge] = [
                    (p_next, q_next)
                    for q_next in sorted(nfa.successors(q, a))
                ]
        # Symmetric requirement: each transition from q must be matched by p.
        for a in alphabet:
            for q_next in sorted(nfa.successors(q, a)):
                challenge = ("RIGHT", p, q, a, q_next)
                v1.add(challenge)
                v0_to_v1[(p, q)].append(challenge)
                v1_to_v0[challenge] = [
                    (p_next, q_next)
                    for p_next in sorted(nfa.successors(p, a))
                ]

    return AssociatedGraph(v0, v1, v0_to_v1, v1_to_v0)
