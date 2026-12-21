"""OIS (Offentlig Information Server) lookup by BFE number."""

from openabf.ois.datafordeler_client import DatafordelerOISClient
from openabf.ois.ois_client import InMemoryOISClient, OISClient
from openabf.ois.ois_record import OISRecord

__all__ = ["DatafordelerOISClient", "InMemoryOISClient", "OISClient", "OISRecord"]
