import time
import copy
import os

def parse_input(path="input.txt"):
    bots = ['A', 'B', 'C']
    slots = ['Slot1', 'Slot2', 'Slot3', 'Slot4']
    unary = []  

    if not os.path.exists(path):
        return bots, slots, unary

    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if line.lower().startswith('bots:'):
                rhs = line.split(':',1)[1].strip()
                bots = [x.strip() for x in rhs.split(',') if x.strip()]
            elif line.lower().startswith('slots:'):
                rhs = line.split(':',1)[1].strip()
                slots = [x.strip() for x in rhs.split(',') if x.strip()]
            elif line.lower().startswith('unary:'):
                rhs = line.split(':',1)[1].strip()
                parts = [x.strip() for x in rhs.split(',') if x.strip()]
                unary.extend(parts)
            else:
                if '!=' in line:
                    unary.append(line)
    return bots, slots, unary

def init_domains(bots, slots, unary_constraints):
    domains = {}
    for s in slots:
        domains[s] = list(bots)  

    for uc in unary_constraints:
        if '!=' in uc:
            var, val = [t.strip() for t in uc.split('!=',1)]
            if var in domains and val in domains[var]:
                domains[var].remove(val)
    return domains

def build_neighbors(slots):
    neighbors = {}
    n = len(slots)
    for i, s in enumerate(slots):
        neigh = []
        if i-1 >= 0:
            neigh.append(slots[i-1])
        if i+1 < n:
            neigh.append(slots[i+1])
        neighbors[s] = neigh
    return neighbors

    unassigned = [v for v in domains.keys() if v not in assignment]
    return min(unassigned, key=lambda v: (len(domains[v]), v))

def is_consistent(var, value, assignment, neighbors):
    for nb in neighbors[var]:
        if nb in assignment and assignment[nb] == value:
            return False
    return True

def forward_check(var, value, domains, assignment, neighbors, bots):
    new_domains = {v: list(domains[v]) for v in domains}
    for nb in neighbors[var]:
        if nb not in assignment:
            if value in new_domains[nb]:
                new_domains[nb].remove(value)
                if len(new_domains[nb]) == 0:
                    return None  

    assigned_bots = set(assignment.values()) | {value}
    remaining_slots = [v for v in domains.keys() if v not in assignment and v != var]

    bots_not_used = set(bots) - assigned_bots

    for bot in bots_not_used:
        can_place = False
        for s in remaining_slots:
            if bot in new_domains[s]:
                can_place = True
                break
        if not can_place:
            return None

    return new_domains

def select_unassigned_variable_mrv(assignment, domains):
    unassigned = [v for v in domains if v not in assignment]
    return min(unassigned, key=lambda v: len(domains[v]))

class CSP_Solver:
    def __init__(self, bots, slots, unary):
        self.bots = list(bots)
        self.slots = list(slots)
        self.unary = list(unary)
        self.domains = init_domains(self.bots, self.slots, self.unary)
        self.neighbors = build_neighbors(self.slots)
        self.assignments_tried = 0
        self.first_three_steps = []
        self.record_steps_cap = 3

    def backtrack(self, assignment, domains):
        if len(assignment) == len(self.slots):
            used = set(assignment.values())
            if set(self.bots).issubset(used):
                return assignment
            else:
                return None

        var = select_unassigned_variable_mrv(assignment, domains)

        for value in list(domains[var]):
            if not is_consistent(var, value, assignment, self.neighbors):
                continue

            self.assignments_tried += 1
            assignment[var] = value

            if len(self.first_three_steps) < self.record_steps_cap:
                self.first_three_steps.append((len(self.first_three_steps)+1, var, value, dict(assignment)))

            new_domains = forward_check(var, value, domains, assignment, self.neighbors, self.bots)
            if new_domains is not None:
                result = self.backtrack(assignment, new_domains)
                if result is not None:
                    return result

            del assignment[var]

        return None

    def solve(self):
        start_time = time.time()
        solution = self.backtrack({}, self.domains)
        total_time = time.time() - start_time
        return {
            "solution": solution,
            "assignments_tried": self.assignments_tried,
            "first_three_steps": self.first_three_steps,
            "time": total_time,
            "heuristic": "MRV",
            "inference": "Forward Checking",
            "constraints": ["No Back-to-Back", "Bot C cannot work Slot4 (unary)", "Minimum Coverage: every bot used at least once"]
        }

if __name__ == "__main__":
    bots, slots, unary = parse_input("input.txt")  
    print("Using Bots:", bots)
    print("Using Slots:", slots)
    if unary:
        print("Unary constraints from input:", unary)
    else:
        print("No unary constraints provided; default enforced (if slot4 present, Bot C removed in domain).")

    if 'Slot4' in slots and 'C' in bots:
        if not any(uc.startswith('Slot4') for uc in unary):
            unary.append('Slot4!=C')

    solver = CSP_Solver(bots, slots, unary)
    result = solver.solve()

    print("\n--- CSP Security-Bots Result ---")
    if result["solution"]:
        print("Status: SUCCESS")
        print("Final Assignment:", result["solution"])
    else:
        print("Status: FAILURE (no assignment satisfies all constraints)")

    print("Heuristic used:", result["heuristic"])
    print("Inference method:", result["inference"])
    print("Constraints applied:", result["constraints"])
    print("Total assignments tried (nodes visited):", result["assignments_tried"])
    print("Total time taken (s): {:.6f}".format(result["time"]))

    print("\nFirst 3 backtracking steps (MRV assignments):")
    for step in result["first_three_steps"]:
        idx, var, val, snap = step
        print(f"Step {idx}: assigned {var} = {val}  -> assignment snapshot: {snap}")

    print("\n(If you want a custom input file, create input.txt with lines like: )")
    print("Bots: A,B,C")
    print("Slots: Slot1,Slot2,Slot3,Slot4")
    print("Unary: Slot4!=C")