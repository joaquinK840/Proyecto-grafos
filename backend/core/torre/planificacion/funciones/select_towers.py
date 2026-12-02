import math

if __package__.startswith("backend."):
    from .....utils.number_validator import validate_positive, validate_positive_int
    from ..selected_tower import SelectedTower
    from ....grafo.MST.spanning_tree import SpanningTree
    from ..tower_plan import TowerPlan
    from .tower_score import tower_score
    from .watched_corridors import watched_corridors
else:
    from utils.number_validator import validate_positive, validate_positive_int
    from core.torre.planificacion.selected_tower import SelectedTower
    from core.grafo.MST.spanning_tree import SpanningTree
    from core.torre.planificacion.tower_plan import TowerPlan
    from core.torre.planificacion.funciones.tower_score import tower_score
    from core.torre.planificacion.funciones.watched_corridors import watched_corridors


def select_towers(tree: SpanningTree, corridors, tower_limit: int,
                  reference_time: float) -> TowerPlan:
    """Choose the towers iteratively by score (greedy, point 4).

    Receives:
        tree: minimum spanning tree T_E rooted at the base. Only the tower
            candidates inside it can be chosen (positions outside the
            base's component are not reachable).
        corridors: GM corridors to watch.
        tower_limit: K, maximum number of towers (> 0). It is not
            mandatory to use all of them.
        reference_time: D0 (> 0) of the score.
    Returns:
        TowerPlan: chosen towers in order, coverage and the tree.
    How it works:
        1. The candidates are the tree vertices that are tower candidates;
           the corridors each one watches are computed once, because the
           geometry never changes.
        2. Each iteration computes, for every candidate not chosen yet,
           C(p) = length of its watched corridors that are still
           uncovered, and S(p) with D_T(B, p) from the tree. Only
           candidates with C(p) > 0 (positive score) compete.
        3. The best one is chosen (see ``_is_better`` for the tie-break),
           its new corridors are marked as covered (each corridor counts
           only once) and the process repeats, so the scores always use
           the pending coverage instead of the initial one.
        4. It stops when K towers are chosen or no candidate adds coverage.
        Complexity O(K * P * M) for P candidates and M corridors.
    Raises:
        TypeError / ValueError: if K or D0 are not positive.
    """
    tower_limit = validate_positive_int(tower_limit, "tower_limit")
    reference_time = validate_positive(reference_time, "reference_time")
    corridors = list(corridors)

    candidates = [vertex for vertex in tree.get_vertices() if vertex.is_tower_candidate()]
    watched = {candidate.get_id(): watched_corridors(candidate, corridors) for candidate in candidates}
    covered_ids = set()
    towers = []

    while len(towers) < tower_limit:
        best = None
        for candidate in candidates:
            new_corridors = [
                corridor for corridor in watched[candidate.get_id()]
                if corridor.get_id() not in covered_ids
            ]
            uncovered_length = sum(corridor.get_length() for corridor in new_corridors)
            if uncovered_length <= 0:
                continue
            distance = tree.get_distance(candidate.get_id())
            score = tower_score(uncovered_length, distance, reference_time)
            option = (score, distance, candidate, new_corridors, uncovered_length)
            if best is None or _is_better(option, best):
                best = option

        if best is None:
            break
        score, distance, candidate, new_corridors, uncovered_length = best
        covered_ids.update(corridor.get_id() for corridor in new_corridors)
        towers.append(SelectedTower(
            vertex=candidate,
            order=len(towers) + 1,
            score=score,
            tree_distance=distance,
            new_coverage_length=uncovered_length,
            new_corridors=tuple(new_corridors),
            watched_corridors=tuple(watched[candidate.get_id()]),
        ))

    return TowerPlan(tree, towers, corridors, tower_limit, reference_time)


def _is_better(option: tuple, best: tuple) -> bool:
    """Tell whether a candidate beats the current best one.

    Receives:
        option: (score, tree_distance, vertex, ...) of the candidate.
        best: same tuple for the current best candidate.
    Returns:
        bool: True if ``option`` must replace ``best``.
    How it works:
        Applies the order required by the project statement:
          1. higher score S(p);
          2. on a tie, lower distance over the tree D_T(B, p);
          3. finally, lexicographically lower identifier.
        Scores and distances are compared with ``math.isclose`` so values
        that are equal on paper (for example 50/3 and 20/1.2) are treated as
        a tie even if floating point rounding makes them differ slightly.
        A chosen candidate never competes again because its C(p) becomes 0.
    """
    score, distance, vertex = option[0], option[1], option[2]
    best_score, best_distance, best_vertex = best[0], best[1], best[2]
    if not _same(score, best_score):
        return score > best_score
    if not _same(distance, best_distance):
        return distance < best_distance
    return vertex.get_id() < best_vertex.get_id()


def _same(first: float, second: float) -> bool:
    """Tell whether two floats are equal up to rounding errors.

    Receives:
        first, second: values to compare.
    Returns:
        bool: True if they differ less than a relative 1e-9 (or an absolute
        1e-12 near zero).
    """
    return math.isclose(first, second, rel_tol=1e-9, abs_tol=1e-12)
