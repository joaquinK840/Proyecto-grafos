from typing import Optional

if __package__.startswith("backend."):
    from .vertexMain import VertexMain
    from .position_type import PositionType
    from ...utils.number_validator import validate_non_negative, validate_positive
else:
    from core.vertice.vertexMain import VertexMain
    from core.vertice.position_type import PositionType
    from utils.number_validator import validate_non_negative, validate_positive


class VertexGE(VertexMain):
    """Vertex of the elevated graph GE (a terrain position).

    Inherits identifier, coordinates and adjacency list from VertexMain and
    adds:
        - Strictly positive coordinates (GE rule: finite positive values).
        - The position type (base, tower candidate, transit or heliport).
        - Tower data, only for tower candidates: the surveillance radius
          R_V (used to select towers, point 4) and the tower height z
          (used for the effective range, point 5).
    """

    def __init__(self, vertex_id: str, x: float, y: float, position_type: PositionType,
                 surveillance_radius: Optional[float] = None,
                 height: Optional[float] = None):
        """Create a GE vertex.

        Receives:
            vertex_id: unique, immutable identifier inside GE.
            x: horizontal coordinate (finite and > 0).
            y: vertical coordinate (finite and > 0).
            position_type: PositionType of the position.
            surveillance_radius: R_V; required (> 0) for tower candidates,
                must be None for any other type.
            height: tower height z; optional (>= 0, defaults to 0) for tower
                candidates, must be None for any other type.
        Returns:
            None.
        How it works:
            Delegates the common attributes to VertexMain (which calls the
            overridden ``_validate_coordinate``), then validates and stores
            the position type and, depending on it, the tower data.
        Raises:
            TypeError / ValueError: if any value breaks the GE rules.
        """
        super().__init__(vertex_id, x, y)
        self._position_type = self._validate_position_type(position_type)
        self._surveillance_radius, self._height = self._validate_tower_data(
            surveillance_radius, height
        )

    def _validate_coordinate(self, value, field_name: str) -> float:
        """Validate a coordinate with the GE rule.

        Receives:
            value: candidate coordinate.
            field_name: "x" or "y".
        Returns:
            float: the validated coordinate.
        How it works:
            GE requires finite and strictly positive coordinates, so it uses
            ``validate_positive`` instead of the base finite-only rule.
        """
        return validate_positive(value, field_name)

    @staticmethod
    def _validate_position_type(position_type) -> PositionType:
        """Validate the position type.

        Receives:
            position_type: candidate value.
        Returns:
            PositionType: the same value once validated.
        Raises:
            TypeError: if it is not a PositionType member.
        """
        if not isinstance(position_type, PositionType):
            raise TypeError("position_type must be a PositionType")
        return position_type

    def _validate_tower_data(self, surveillance_radius, height) -> tuple:
        """Validate the tower data according to the position type.

        Receives:
            surveillance_radius: candidate R_V.
            height: candidate tower height z.
        Returns:
            tuple[Optional[float], Optional[float]]: (radius, height); both
            None when the position is not a tower candidate.
        How it works:
            - TOWER_CANDIDATE: the radius is required and > 0; the height is
              optional, defaults to 0 and must be >= 0.
            - Any other type: both must be None, so a position can never
              carry tower data that contradicts its type.
        Raises:
            TypeError / ValueError: if the values break the rules.
        """
        if not self.is_tower_candidate():
            if surveillance_radius is not None or height is not None:
                raise ValueError(
                    "only tower candidates can have surveillance_radius or height"
                )
            return None, None

        if surveillance_radius is None:
            raise ValueError("a tower candidate requires surveillance_radius")
        radius = validate_positive(surveillance_radius, "surveillance_radius")
        tower_height = 0.0 if height is None else validate_non_negative(height, "height")
        return radius, tower_height

    def get_position_type(self) -> PositionType:
        """Return the position type.

        Receives: nothing.
        Returns:
            PositionType: type of this position.
        """
        return self._position_type

    def is_base(self) -> bool:
        """Tell whether this position is the base.

        Receives: nothing.
        Returns:
            bool: True if the position type is BASE.
        """
        return self._position_type is PositionType.BASE

    def is_tower_candidate(self) -> bool:
        """Tell whether a tower may be placed on this position.

        Receives: nothing.
        Returns:
            bool: True if the position type is TOWER_CANDIDATE.
        """
        return self._position_type is PositionType.TOWER_CANDIDATE

    def get_surveillance_radius(self) -> Optional[float]:
        """Return the surveillance radius R_V.

        Receives: nothing.
        Returns:
            Optional[float]: R_V for tower candidates, None otherwise. A
            GM corridor is watched when its midpoint is within this
            horizontal distance.
        """
        return self._surveillance_radius

    def get_height(self) -> Optional[float]:
        """Return the tower height z.

        Receives: nothing.
        Returns:
            Optional[float]: z (>= 0) for tower candidates, None otherwise.
        """
        return self._height

    def is_heliport(self) -> bool:
        """Tell whether this position is a heliport.

        Receives: nothing.
        Returns:
            bool: True if the position type is HELIPORT.
        """
        return self._position_type is PositionType.HELIPORT
