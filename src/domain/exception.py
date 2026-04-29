class BeenitionBaseError(Exception):
    """Base exception to inherit from."""


class LocationError(BeenitionBaseError): ...


class InvalidPolygonError(BeenitionBaseError): ...


class HTTPError(BeenitionBaseError): ...
