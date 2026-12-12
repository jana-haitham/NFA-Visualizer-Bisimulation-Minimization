"""NFA data model and validation.

This project uses complete NFAs, as assumed in the paper. Missing transitions
are completed automatically with one non-final sink state.
"""
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, Set, Tuple

State = str
Symbol = str
TransitionMap = Dict[Tuple[State, Symbol], Set[State]]

@dataclass
class NFA:
    states: Set[State]
    alphabet: Set[Symbol]
    initials: Set[State]
    finals: Set[State]
    transitions: TransitionMap = field(default_factory=dict)

    def __post_init__(self):
        self.states = set(self.states)
        self.alphabet = set(self.alphabet)
        self.initials = set(self.initials)
        self.finals = set(self.finals)
        self.transitions = {
            key: set(destinations) for key, destinations in self.transitions.items()
        }
        self.validate()

    def validate(self):
        if not self.states:
            raise ValueError("An NFA must contain at least one state.")
        if not self.alphabet:
            raise ValueError("The alphabet must not be empty.")
        if not self.initials:
            raise ValueError("An NFA must have at least one initial state.")
        if not self.initials <= self.states:
            raise ValueError("Every initial state must belong to states.")
        if not self.finals <= self.states:
            raise ValueError("Every final state must belong to states.")
        for (state, symbol), destinations in self.transitions.items():
            if state not in self.states:
                raise ValueError(f"Unknown transition source: {state}")
            if symbol not in self.alphabet:
                raise ValueError(f"Unknown alphabet symbol: {symbol}")
            if not destinations <= self.states:
                raise ValueError(f"Unknown destination in transition {(state, symbol)}")

    def complete(self):
        """Return a complete copy; all missing moves go to a looping sink."""
        transitions = {k: set(v) for k, v in self.transitions.items()}
        missing = [
            (q, a) for q in self.states for a in self.alphabet
            if not transitions.get((q, a))
        ]
        if not missing:
            return self
        sink = "__SINK__"
        while sink in self.states:
            sink += "_"
        states = set(self.states) | {sink}
        for q, a in missing:
            transitions[(q, a)] = {sink}
        for a in self.alphabet:
            transitions[(sink, a)] = {sink}
        return NFA(states, set(self.alphabet), set(self.initials),
                   set(self.finals), transitions)

    def successors(self, state, symbol):
        return set(self.transitions.get((state, symbol), set()))

    def accepts(self, word: str) -> bool:
        """Run the NFA on a word; the empty word is accepted iff an initial is final."""
        current = set(self.initials)
        for symbol in word:
            if symbol not in self.alphabet:
                return False
            nxt = set()
            for state in current:
                nxt.update(self.successors(state, symbol))
            current = nxt
        return bool(current & self.finals)

    def to_dict(self):
        return {
            "states": sorted(self.states),
            "alphabet": sorted(self.alphabet),
            "initials": sorted(self.initials),
            "finals": sorted(self.finals),
            "transitions": {
                f"{q}|{a}": sorted(destinations)
                for (q, a), destinations in sorted(self.transitions.items())
            }
        }

    @classmethod
    def from_dict(cls, data):
        transitions = {}
        for key, destinations in data["transitions"].items():
            q, a = key.split("|", 1)
            transitions[(q, a)] = set(destinations)
        return cls(set(data["states"]), set(data["alphabet"]),
                   set(data["initials"]), set(data["finals"]), transitions)
