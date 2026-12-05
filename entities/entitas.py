"""ENTITIES - kelas induk abstrak untuk semua entitas."""
from abc import ABC, abstractmethod


class Entitas(ABC):
    """Kelas abstrak: tidak boleh dibuat objeknya langsung, hanya lewat kelas turunan."""

    def __init__(self, id_=None):
        self._id = id_              # protected: boleh dipakai kelas turunan

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, nilai):
        self._id = nilai

    @abstractmethod
    def ke_dict(self):
        """Setiap entitas wajib mengubah dirinya menjadi dict (polimorfisme)."""

    def __repr__(self):
        return f"{self.__class__.__name__}({self.ke_dict()})"