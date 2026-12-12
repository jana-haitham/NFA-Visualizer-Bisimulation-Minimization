"""Greatest bisimulation via the paper's V0/V1 challenge graph.

The code uses monotone black-colour propagation (a correctness-first,
worklist-free implementation). It intentionally keeps the graph's AND/OR
structure explicit so the NFA nondeterminism is visible and testable.
"""
from dataclasses import dataclass
from .associated_graph import build_associated_graph

@dataclass
class BisimulationResult:
    relation: set
    black_pairs: set
    graph_v0_count: int
    graph_v1_count: int
    iterations: int

def compute_bisimulation(nfa):
    automaton = nfa.complete()
    graph = build_associated_graph(automaton)

    # BLACK V0: final/non-final mismatch. All other pairs begin as candidates.
    black_v0 = {
        (p, q) for (p, q) in graph.v0
        if ((p in automaton.finals) != (q in automaton.finals))
    }

    # A challenge is black only when every possible response pair is black.
    # A challenge with no response is immediately black.
    black_v1 = set()
    changed = True
    iterations = 0
    while changed:
        changed = False
        iterations += 1

        for challenge in graph.v1:
            if challenge in black_v1:
                continue
            responses = graph.v1_to_v0[challenge]
            if not responses or all(pair in black_v0 for pair in responses):
                black_v1.add(challenge)
                changed = True

        # A state pair is black if at least one challenge cannot be answered.
        for pair in graph.v0:
            if pair in black_v0:
                continue
            if any(challenge in black_v1
                   for challenge in graph.v0_to_v1[pair]):
                black_v0.add(pair)
                changed = True

    white_pairs = graph.v0 - black_v0
    # Keep the completion sink in the relation: the quotient must retain it
    # when completion was needed, otherwise transitions to the sink disappear.
    relation = set(white_pairs)
    return BisimulationResult(
        relation=relation,
        black_pairs=black_v0,
        graph_v0_count=len(graph.v0),
        graph_v1_count=len(graph.v1),
        iterations=iterations
    )
