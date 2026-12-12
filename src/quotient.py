"""Build the quotient NFA from bisimilarity classes."""
from .automaton import NFA
from .bisimulation import BisimulationResult

def build_quotient(nfa: NFA, result: BisimulationResult) -> NFA:
    complete = nfa.complete()
    relation = result.relation

    # Build equivalence classes using the computed bisimilarity relation.
    unseen = set(complete.states)
    classes = []
    while unseen:
        representative = min(unseen)
        group = {q for q in unseen
                 if (representative, q) in relation and (q, representative) in relation}
        if not group:
            group = {representative}
        classes.append(group)
        unseen -= group

    class_name = {}
    for index, group in enumerate(classes, start=1):
        label = "{" + ",".join(sorted(group)) + "}"
        for state in group:
            class_name[state] = label

    transitions = {}
    for group in classes:
        source = class_name[next(iter(group))]
        for symbol in complete.alphabet:
            destinations = set()
            for state in group:
                for target in complete.successors(state, symbol):
                    if target in class_name:
                        destinations.add(class_name[target])
            transitions[(source, symbol)] = destinations

    quotient = NFA(
        states=set(class_name.values()),
        alphabet=set(complete.alphabet),
        initials={class_name[q] for q in complete.initials if q in class_name},
        finals={class_name[q] for q in complete.finals if q in class_name},
        transitions=transitions
    )
    return quotient
