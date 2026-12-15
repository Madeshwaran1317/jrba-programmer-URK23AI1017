"""Parcel service models and the hub that manages booked parcels."""

import math
import re


# AI-assisted (Copilot), checked against the Task 2 specification and tests.
class InvalidStatusError(Exception):
    """Raised when a parcel status transition is not allowed."""


class Parcel:
    """Common parcel details and status handling shared by parcel services."""

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or re.fullmatch(r"VPS[0-9]{4}", parcel_id) is None:
            raise ValueError("parcel_id must be VPS followed by exactly 4 digits")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("destination must not be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError("weight_kg must be an int or float")
        if not 0 < weight_kg <= 30:
            raise ValueError("weight_kg must be more than 0 and at most 30")

        self.parcel_id = parcel_id
        self.sender = sender
        self.destination = destination
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return the parcel's weight rounded up to a whole billable kilogram."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return this parcel service's charge."""
        raise NotImplementedError("Parcel subclasses must implement charge()")

    def advance(self):
        """Move the parcel to the next delivery status."""
        next_status = {
            "BOOKED": "IN_TRANSIT",
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED",
        }.get(self.status)
        if next_status is None:
            raise InvalidStatusError(
                "Cannot advance parcel from status {}".format(self.status)
            )
        self.status = next_status
        self.history.append(next_status)

    def mark_returned(self):
        """Mark an in-transit or out-for-delivery parcel as returned."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(
                "Cannot return parcel from status {}".format(self.status)
            )
        self.status = "RETURNED"
        self.history.append("RETURNED")

    def to_dict(self):
        """Return the parcel's required report fields and calculated charge."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        """Return a concise readable description of this parcel."""
        return "{}({!r}, {!r}, {} kg, {})".format(
            type(self).__name__,
            self.parcel_id,
            self.destination,
            self.weight_kg,
            self.status,
        )


class StandardParcel(Parcel):
    """Parcel charged using the standard delivery rate."""

    service = "standard"

    def charge(self):
        """Return the standard charge for this parcel."""
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Parcel charged using the express delivery rate."""

    service = "express"

    def charge(self):
        """Return the express charge for this parcel."""
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Standard-rate parcel with an additional fragile-handling charge."""

    service = "fragile"

    def charge(self):
        """Return the standard charge plus the fragile-handling fee."""
        return super().charge() + 25


_PARCEL_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the parcel subclass matching the requested service."""
    service_name = str(service).strip().lower()
    parcel_class = _PARCEL_CLASSES.get(service_name)
    if parcel_class is None:
        raise ValueError("Unknown service: {}".format(service))
    return parcel_class(parcel_id, sender, destination, weight_kg)


class Hub:
    """Store parcels by ID and provide basic hub reporting operations."""

    def __init__(self, name):
        self.name = name
        self.parcels = {}

    def add(self, parcel):
        """Add a parcel unless its ID is already present."""
        if parcel.parcel_id in self.parcels:
            raise ValueError("Duplicate parcel id: {}".format(parcel.parcel_id))
        self.parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel with this ID, or None when it is not present."""
        return self.parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination in the order they were added."""
        return [
            parcel for parcel in self.parcels.values()
            if parcel.destination == destination
        ]

    def count_by_status(self):
        """Return counts for the statuses currently present in this hub."""
        counts = {}
        for parcel in self.parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return the charges for all parcels not marked as returned."""
        return sum(
            parcel.charge()
            for parcel in self.parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        """Return the number of parcels stored in this hub."""
        return len(self.parcels)

    def __iter__(self):
        """Iterate through parcels in the order they were added."""
        return iter(self.parcels.values())
