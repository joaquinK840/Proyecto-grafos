import type { SpanningTree } from "../types/spanningTree";

/** Path inside the spanning tree, from the root to a vertex. */
export interface TreePath {
  vertexIds: string[];
  edgeIds: string[];
}

/**
 * Return the tree path from the root (base) to a vertex.
 *
 * @param tree Spanning tree returned by the API (edges know their parent).
 * @param vertexId Target vertex.
 * @returns Vertices and edges from the root to the vertex, or empty lists
 *          when the vertex is not in the tree.
 *
 * How it works: indexes each tree edge by its child, then follows the
 * parent links upwards from the vertex and reverses the result. It only
 * reads the tree the backend already computed; no graph logic is repeated.
 */
export function treePath(tree: SpanningTree, vertexId: string): TreePath {
  if (!(vertexId in tree.distances)) return { vertexIds: [], edgeIds: [] };

  const byChild = new Map(tree.edges.map((edge) => [edge.child_id, edge]));
  const vertexIds = [vertexId];
  const edgeIds: string[] = [];
  let edge = byChild.get(vertexId);
  while (edge) {
    edgeIds.push(edge.edge_id);
    vertexIds.push(edge.parent_id);
    edge = byChild.get(edge.parent_id);
  }
  return { vertexIds: vertexIds.reverse(), edgeIds: edgeIds.reverse() };
}
