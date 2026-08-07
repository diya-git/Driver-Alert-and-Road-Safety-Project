import math


class AccidentZoneDetector:
    def __init__(self):
        self.zones = [
            (8.490888, 76.973275),
            (8.493725, 76.966619),
        ]

        self.warning_radius = 150      # meters
        self.reset_radius = 250        # meters

        self.prev_distances = [None] * len(self.zones)
        self.triggered = [False] * len(self.zones)

        self.warning_timer = [0] * len(self.zones)

    def haversine(self, lat1, lon1, lat2, lon2):
        R = 6371000  # Earth radius in meters

        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)

        a = (math.sin(dphi / 2) ** 2 +
             math.cos(phi1) * math.cos(phi2) *
             math.sin(dlambda / 2) ** 2)

        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def check_zone(self, lat, lon):

        for i in range(len(self.warning_timer)):
            if self.warning_timer[i] > 0:
                self.warning_timer[i] -= 1
                return "WARNING_AHEAD"

        for i, (zlat, zlon) in enumerate(self.zones):

            distance = self.haversine(lat, lon, zlat, zlon)

            prev = self.prev_distances[i]

            if prev is None:
                self.prev_distances[i] = distance
                continue

            approaching = distance < prev

            if (distance <= self.warning_radius and
                    approaching and
                    not self.triggered[i]):

                self.triggered[i] = True
                self.warning_timer[i] = 30

                print(f"⚠ WARNING AHEAD near zone {i}")

                self.prev_distances[i] = distance
                return "WARNING_AHEAD"

            if distance > self.reset_radius:
                self.triggered[i] = False

            self.prev_distances[i] = distance

        return "SAFE"
