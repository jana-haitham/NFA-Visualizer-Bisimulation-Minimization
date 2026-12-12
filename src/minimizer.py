"""Public API for NFA bisimulation minimization."""
from .bisimulation import compute_bisimulation
from .quotient import build_quotient

def minimize_nfa(nfa):
    result = compute_bisimulation(nfa)
    quotient = build_quotient(nfa, result)
    return quotient, result
