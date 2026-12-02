def stableMarriage(men_prefs, women_prefs):
    """
    Solve the stable marriage problem with using` the Gale-Shapley algorithm.

    Args:
        men_prefs:   dict {man: [list of women, most preferred first]}
        women_prefs: dict {woman: [list of men, most preferred first]}

    Returns:
        dict {man: woman} representing a stable matching.
    """
    # Rank lookup for women: woman to {man: rank} so we can compare suitors in O(1)
    women_ranking = {
        w: {m: i for i, m in enumerate(pref_list)}
        for w, pref_list in women_prefs.items()
    }

    free_men = list(men_prefs)
    current_match = {}
    next_proposal_idx = {m: 0 for m in men_prefs}  # Checks for each of the mens prefered and who they are most preferred in women's prefered list

    while free_men:
        man = free_men.pop()

        # If a man has exhausted his list, no full matching exists
        if next_proposal_idx[man] >= len(men_prefs[man]):
            raise ValueError(f"{man} has run out of women to propose to")

        woman = men_prefs[man][next_proposal_idx[man]]
        next_proposal_idx[man] += 1

        if woman not in current_match:
            # The woman checked is not matched and a match is made
            current_match[woman] = man
        else:
            rival = current_match[woman]
            # The women prefers her current match (lower rank = better)
            if women_ranking[woman][man] < women_ranking[woman][rival]:
                current_match[woman] = man
                free_men.append(rival)   # rival becomes free again
            else:
                free_men.append(man)     # rejected try next woman

    # Invert to man -> woman
    return {man: woman for woman, man in current_match.items()}

if __name__ == '__main__':
    men_prefs = {
        "Alex":  ["Diana", "Carol", "Betty", "Alice"],
        "Bob":   ["Carol", "Diana", "Alice", "Betty"],
        "Chris": ["Betty", "Diana", "Carol", "Alice"],
        "Dan":   ["Alice", "Betty", "Carol", "Diana"],
    }
    women_prefs = {
        "Alice": ["Dan", "Bob", "Alex", "Chris"],
        "Betty": ["Chris", "Alex", "Dan", "Bob"],
        "Carol": ["Bob", "Dan", "Chris", "Alex"],
        "Diana": ["Alex", "Chris", "Bob", "Dan"],
    }
    print(stableMarriage(men_prefs, women_prefs))