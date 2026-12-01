from math import hypot

if __package__.startswith("backend."):
    from ....domain.tower_plan import TowerPlan, TowerSelection
    from ....domain.scenario import Scenario
else:
    from domain.tower_plan import TowerPlan, TowerSelection
    from domain.scenario import Scenario


def build_tower_plan(scenario: Scenario) -> TowerPlan:
    """Select up to K towers by marginal coverage and tree-access cost."""
    ge = scenario.get_ge()
    gm = scenario.get_gm()
    parameters = scenario.get_parameters()
    tree = ge.minimum_spanning_tree_from_base()
    access_times = dict(tree.access_times)
    reference_time = parameters["reference_time"]
    tower_limit = parameters["tower_limit"]

    corridors = tuple(
        edge for edge in gm.get_edges() if edge.is_available()
    )
    coverage_by_candidate = {}
    for vertex_id in tree.vertex_ids:
        vertex = ge.get_vertex(vertex_id)
        if not vertex.is_tower_candidate():
            continue
        tower_x, tower_y = vertex.get_coordinates()
        radius = vertex.get_watch_radius()
        covered = set()
        for corridor in corridors:
            midpoint_x, midpoint_y = corridor.get_midpoint()
            if hypot(tower_x - midpoint_x, tower_y - midpoint_y) <= radius:
                covered.add(corridor.get_id())
        coverage_by_candidate[vertex_id] = covered

    corridors_by_id = {edge.get_id(): edge for edge in corridors}
    covered_ids = set()
    selected = []

    while len(selected) < tower_limit:
        ranked_candidates = []
        for vertex_id, candidate_coverage in coverage_by_candidate.items():
            new_ids = candidate_coverage - covered_ids
            if not new_ids:
                continue
            uncovered_length = sum(
                corridors_by_id[corridor_id].get_length()
                for corridor_id in new_ids
            )
            access_time = access_times[vertex_id]
            score = uncovered_length / (1 + access_time / reference_time)
            ranked_candidates.append(
                (-score, access_time, vertex_id, tuple(sorted(new_ids)), score)
            )

        if not ranked_candidates:
            break
        _, access_time, vertex_id, new_ids, score = min(ranked_candidates)
        selected.append(
            TowerSelection(vertex_id, access_time, score, new_ids)
        )
        covered_ids.update(new_ids)

    ordered_covered_ids = tuple(sorted(covered_ids))
    total_length = sum(
        corridors_by_id[corridor_id].get_length()
        for corridor_id in ordered_covered_ids
    )
    return TowerPlan(
        tree=tree,
        selected_towers=tuple(selected),
        covered_corridor_ids=ordered_covered_ids,
        covered_total_length=total_length,
    )
