if __package__.startswith("backend."):
    from .as_scenario_error import as_scenario_error
else:
    from service.scenario.funciones.as_scenario_error import as_scenario_error


def build_graph(graph, label: str, data, make_vertex, make_edge):
    """Fill an empty graph from its JSON section and validate it.

    Receives:
        graph: empty GraphGE or GraphGM to fill.
        label: "GE" or "GM", used to name the element in error messages.
        data: section of the scenario JSON with ``vertices`` and ``edges``
            (already shape-checked).
        make_vertex: function (vertex input) -> core vertex.
        make_edge: function (edge input, graph) -> core edge; it takes its
            endpoints from the graph, so vertices must be added first.
    Returns:
        the same graph, with every vertex and edge, globally validated.
    How it works:
        1. Adds every vertex, 2. adds every edge, 3. runs ``graph.validate``.
        Each step runs inside ``as_scenario_error`` so a broken rule is
        reported with the element that caused it. The rules themselves live
        in the core classes; this is the loop GE and GM have in common.
    Raises:
        ScenarioValidationError: if any element or global rule is invalid.
    """
    for vertex in data.vertices:
        with as_scenario_error(f"{label} vertex {vertex.id}"):
            graph.add_vertex(make_vertex(vertex))

    for edge in data.edges:
        with as_scenario_error(f"{label} edge {edge.id}"):
            graph.add_edge(make_edge(edge, graph))

    with as_scenario_error(label):
        graph.validate()
    return graph