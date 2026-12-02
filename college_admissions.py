import sys
import json
import time

def collegeAdmissions(student_prefs, college_prefs, capacity):
    """
    Args:
        student_prefs: dict {student: [list of colleges, most preferred first]}
        college_prefs: dict {college: [list of students, most preferred first]}
        capacity:      dict or list {college: number of seats}

    Returns:
        (matching, proposals)
        matching:  dict {student: college}; unmatched students are left out
        proposals: total number of applications made
    """
    # Rank lookup for colleges: college -> {student: rank}, so comparisons are O(1).
    # A student missing from a college's list was not ranked = unacceptable.
    college_ranking = {
        c: {s: i for i, s in enumerate(pref_list)}
        for c, pref_list in college_prefs.items()
    }
   

    free_students = list(student_prefs)
    current_match = {c: [] for c in college_prefs}       # CHANGE 1: a list per college
    next_proposal_idx = {s: 0 for s in student_prefs}
    proposals = 0

    while free_students:
        student = free_students.pop()

        # CHANGE 2: out of colleges -> student stays unmatched
        if next_proposal_idx[student] >= len(student_prefs[student]):
            continue

        college = student_prefs[student][next_proposal_idx[student]]
        next_proposal_idx[student] += 1
        proposals += 1

        # CHANGE 3: college did not rank this student -> reject
        if student not in college_ranking[college] or capacity[college] == 0:
            free_students.append(student)
            continue

        held = current_match[college]
        if len(held) < capacity[college]:
            # Open seat: hold the student
            held.append(student)
        else:
            # CHANGE 4: compare to the college's WORST held student (largest rank)
            worst = max(held, key=lambda s: college_ranking[college][s])
            if college_ranking[college][student] < college_ranking[college][worst]:
                held.remove(worst)
                held.append(student)
                free_students.append(worst)      # bumped student tries next college
            else:
                free_students.append(student)    # rejected: try next college

    # Invert to student -> college
    matching = {s: c for c, held in current_match.items() for s in held}
    return matching, proposals


def count_blocking_pairs(student_prefs, college_prefs, capacity, matching):
    """
    Stability checker. A pair (s, c) blocks the matching if:
      - s ranked c above its current college (or s is unmatched and ranked c), AND
      - c ranked s, AND
      - c has an open seat, or c prefers s to its worst current student.
    Returns the number of blocking pairs (0 = stable).
    """
    college_ranking = {
        c: {s: i for i, s in enumerate(pref_list)}
        for c, pref_list in college_prefs.items()
    }
    held = {c: [] for c in college_prefs}
    for s, c in matching.items():
        held[c].append(s)

    blocking = 0
    for s, prefs in student_prefs.items():
        for c in prefs:
            if matching.get(s) == c:
                break                      # every college after this one is worse for s
            if s not in college_ranking[c] or capacity[c] == 0:
                continue                   # c doesn't want s (or has no seats)
            if len(held[c]) < capacity[c]:
                blocking += 1              # c has room and wants s
            else:
                worst = max(held[c], key=lambda x: college_ranking[c][x])
                if college_ranking[c][s] < college_ranking[c][worst]:
                    blocking += 1          # c prefers s to someone it holds
    return blocking


def check_valid(student_prefs, college_prefs, capacity, matching):
    """Basic checks: no college over capacity, every pair ranked on both sides."""
    college_ranking = {c: set(p) for c, p in college_prefs.items()}
    counts = {}
    for s, c in matching.items():
        counts[c] = counts.get(c, 0) + 1
        assert c in student_prefs[s], f"student {s} matched to unranked college {c}"
        assert s in college_ranking[c], f"college {c} holds unranked student {s}"
    for c, k in counts.items():
        assert k <= capacity[c], f"college {c} over capacity ({k} > {capacity[c]})"


if __name__ == '__main__':
    path = sys.argv[1]
    with open(path) as f:
        d = json.load(f)

    # The dataset stores lists; Cody-style code takes dicts keyed by id
    student_prefs = dict(enumerate(d["student_prefs"]))
    college_prefs = dict(enumerate(d["college_prefs"]))
    capacity = d["capacity"]

    start = time.perf_counter()
    matching, proposals = collegeAdmissions(student_prefs, college_prefs, capacity)
    seconds = time.perf_counter() - start

    check_valid(student_prefs, college_prefs, capacity, matching)
    blocking = count_blocking_pairs(student_prefs, college_prefs, capacity, matching)

    n = len(student_prefs)
    seats = sum(capacity)
    # Average position of each matched student's college on their own list (1 = first choice)
    avg_rank = sum(student_prefs[s].index(c) + 1 for s, c in matching.items()) / max(len(matching), 1)

    print(f"Students matched:   {len(matching)} of {n} (seats: {seats})")
    print(f"Students unmatched: {n - len(matching)}")
    print(f"Empty seats:        {seats - len(matching)}")
    print(f"Avg choice rank:    {avg_rank:.2f}  (1 = first choice)")
    print(f"Proposals:          {proposals}")
    print(f"Runtime:            {seconds * 1000:.1f} ms")
    print(f"Blocking pairs:     {blocking}  ({'STABLE' if blocking == 0 else 'NOT stable'})")