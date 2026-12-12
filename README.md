# NFA Visualizer – Bisimulation-Based Minimization

A Python desktop application for entering, visualizing, and minimizing **Nondeterministic Finite Automata (NFAs)** using the idea of **bisimulation**.

> **Academic scope:** This is an educational implementation of bisimulation-based state grouping and quotient-automaton construction. It is inspired by the concepts in the research paper *Incremental NFA Minimization* (Bianchini et al., 2024), but it should not be described as a complete implementation or reproduction of every procedure in that paper.

## Overview

An NFA can contain states that behave equivalently with respect to bisimulation. Such states can be represented by one equivalence class in a quotient automaton. This application lets a user enter an NFA and visually compare the original automaton with the quotient produced by the implementation.

The interface displays:
- the original NFA;
- the minimized/quotient NFA;
- the number of original and resulting states;
- the number of reported bisimilar pairs;
- the number of fixed-point rounds reported by the implementation;
- an algorithm report.

## Features

- **Manual NFA input:** define states, alphabet, initial state(s), final state(s), and transitions.
- **Graph visualization:** view the original and quotient automata.
- **Bisimulation-based grouping:** identify states that the implementation considers equivalent.
- **Quotient construction:** represent each equivalence class as a state in the resulting automaton.
- **Save input:** save a manually entered NFA as JSON.
- **Load saved NFA:** reopen a previously saved JSON input.
- **Load sample NFA:** load a built-in example for demonstration.
- **Run minimization / Reset result:** execute the process and clear the displayed result.

## Core concepts

### NFA

An NFA is commonly represented by:
- `Q`: a finite set of states;
- `Σ`: an input alphabet;
- `Δ`: a transition relation;
- `I`: initial state or states;
- `F`: final/accepting states.

Unlike a DFA, an NFA may have zero, one, or multiple next states for a state and input symbol.

### Bisimulation (informal explanation)

Two states may be grouped when:
1. they agree on whether they are final; and
2. every transition from either state can be matched by a transition from the other state using the same input symbol, with the destination states remaining related.

This is a stronger condition than merely accepting the same language. Therefore, bisimulation-based minimization does **not** claim to find the globally smallest NFA among all language-equivalent NFAs.

### Quotient automaton

Once equivalent states are grouped, each group becomes one quotient state. Transitions are redirected to the corresponding groups. For example, if `q1` and `q2` are equivalent, they may be represented by `{q1, q2}` in the quotient.

## How to run

1. Install Python 3.
2. Open a terminal in the project root (the folder containing `main.py`).
3. Run:

```bash
python main.py
```

The application uses a Tkinter graphical interface. On some Linux installations, Tkinter may need to be installed separately. No external package installation command should be added unless the actual project imports require it.

## How to use the application

1. Select **Enter your own NFA**.
2. Enter the state names, alphabet, initial state(s), and final state(s).
3. Enter transitions using the format shown by the input dialog.
4. Generate the NFA and inspect the original graph.
5. Use **SAVE INPUT** if you want to keep the entered automaton as a JSON file.
6. Use **Run minimization** to display the quotient result.
7. Use **Load saved NFA** to reopen a JSON file you saved earlier.
8. Use **Load sample NFA** only when you want to demonstrate the built-in example.
9. Use **Reset result** to clear the current result before another run.

The application starts with an empty workspace. A sample automaton is not supposed to load automatically.

## Example

The following example illustrates the expected grouping for a small NFA:

```text
States: q0, q1, q2, q3
Alphabet: a, b
Initial state: q0
Final state: q3

Transitions:
q0, a -> q1
q0, b -> q2
q1, a -> q3
q1, b -> q3
q2, a -> q3
q2, b -> q3
q3, a -> q3
q3, b -> q3
```

Under the bisimulation conditions, `q1` and `q2` have the same finality and matching transitions to `q3` on both symbols. The expected quotient grouping is:

```text
{q0}, {q1, q2}, {q3}
```

So the state count changes from 4 to 3.

## Interface guide

| Control / panel | Purpose |
|---|---|
| Enter your own NFA | Opens the manual input workflow |
| Load saved NFA | Loads a previously saved JSON automaton |
| Load sample NFA | Loads a built-in demonstration automaton |
| Run minimization | Runs the implementation and displays the quotient |
| Reset result | Clears the current minimization result |
| Original NFA | Shows the entered automaton |
| Minimized NFA | Shows the quotient automaton |
| Statistics | Summarizes state counts, reported pairs, and rounds |
| Algorithm report | Displays textual output from the implementation |

## Project structure

The exact filenames can vary slightly by project version. Keep the actual source tree in the repository; do not create placeholder modules just to match this example.

```text
NFA-Visualizer/
├── main.py                 # Application entry point
├── src/                    # Python application and algorithm modules
├── examples/               # Optional sample or saved JSON automata
├── README.md               # GitHub project overview and setup
└── .gitignore              # Files Git should ignore
```

## Limitations and accurate academic description

- The project is a visual educational implementation, not a certified automata-minimization library.
- The result is a quotient with respect to the implemented bisimulation relation; it is not necessarily a globally state-minimal NFA.
- Do not claim that the code implements the paper's full incremental machinery (such as all `DOUBTS` / `RELAX` procedures, exact associated-graph construction, or its proven complexity bound) unless those mechanisms are present in the source and have been verified.
- The displayed fixed-point rounds and pair counts are implementation statistics. They should be explained according to the actual code, not assumed to be identical to the paper's theoretical counters.
- The example results in this README are illustrative and should be rerun against the submitted version before final submission.

## Research paper

**Bianchini, C., Policriti, A., Riccardi, B., & Romanello, R. (2024). _Incremental NFA minimization_. Theoretical Computer Science, 1004, 114621.**

DOI: https://doi.org/10.1016/j.tcs.2024.114621

Add the paper PDF separately to the repository if redistribution is permitted by the publisher/licence or by your course requirements. Otherwise, link to the publisher/DOI page rather than uploading a copyrighted copy.

## Academic project

Developed as a Theory of Computation / Theoretical Computer Science project to connect automata theory with a practical Python visualization.
