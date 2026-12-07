if __package__.startswith("backend."):
    from ....utils.geometry import euclidean_distance
else:
    from utils.geometry import euclidean_distance


def plan_flight_distribution(destination, towers: list, soldier_ids: list,
                             departure_counts: dict) -> tuple:
    """Assign passengers to the destination and then nearest available towers."""
    remaining = list(soldier_ids)
    capacities = {
        tower.get_id(): tower.future_free_capacity(departure_counts.get(tower.get_id(), 0))
        for tower in towers
    }
    by_id = {tower.get_id(): tower for tower in towers}
    assignments = []
    visited = set()
    current = destination

    while remaining:
        candidates = [
            tower for tower in towers
            if tower.get_id() not in visited and capacities[tower.get_id()] > 0
        ]
        if not candidates:
            break
        candidates.sort(key=lambda tower: (
            euclidean_distance(current.get_coordinates(), tower.get_position()),
            tower.get_id(),
        ))
        tower = candidates[0]
        visited.add(tower.get_id())
        count = min(capacities[tower.get_id()], len(remaining))
        allocated = tuple(remaining[:count])
        del remaining[:count]
        capacities[tower.get_id()] -= count
        assignments.append((by_id[tower.get_id()], allocated))
        current = tower.get_vertex()

    return tuple(assignments), tuple(remaining)
