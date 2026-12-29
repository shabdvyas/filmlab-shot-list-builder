"""Shot list builder: coverage, setup time and shooting order."""
from dataclasses import dataclass, field
from collections import defaultdict

SHOT_SETUP_MIN = {  # typical minutes to set up each shot size
    "WS": 25, "MS": 18, "MCU": 15, "CU": 12, "ECU": 10,
    "OTS": 15, "POV": 20, "AERIAL": 40, "INSERT": 8,
}
MOVEMENT_EXTRA = {"static": 0, "pan": 3, "tilt": 3, "dolly": 15,
                  "tracking": 18, "handheld": 2, "crane": 25, "gimbal": 10}

@dataclass
class Shot:
    scene: str
    number: int
    size: str
    lens_mm: int
    movement: str
    location: str
    description: str
    pages: float = 0.5        # script pages covered

    @property
    def setup_min(self):
        return SHOT_SETUP_MIN[self.size] + MOVEMENT_EXTRA[self.movement]

    @property
    def code(self):
        return f"{self.scene}-{self.number}"

@dataclass
class ShotList:
    title: str
    shots: list = field(default_factory=list)

    def add(self, *args, **kwargs):
        shot = Shot(*args, **kwargs)
        if shot.size not in SHOT_SETUP_MIN:
            raise ValueError(f"unknown shot size {shot.size}")
        if shot.movement not in MOVEMENT_EXTRA:
            raise ValueError(f"unknown movement {shot.movement}")
        self.shots.append(shot)
        return shot

    def total_setup_min(self):
        return sum(s.setup_min for s in self.shots)

    def coverage(self):
        """Scene -> set of shot sizes captured (WS/MS/CU is classic coverage)."""
        cov = defaultdict(set)
        for s in self.shots:
            cov[s.scene].add(s.size)
        return dict(cov)

    def missing_coverage(self):
        need = {"WS", "MS", "CU"}
        return {sc: sorted(need - sizes)
                for sc, sizes in self.coverage().items() if need - sizes}

    def shooting_order(self):
        """Group by location, then scene, to minimise company moves."""
        return sorted(self.shots, key=lambda s: (s.location, s.scene, s.number))

    def pages_per_day(self, hours=10):
        """Rough pages shootable in a day at this list's pace."""
        if not self.shots:
            return 0.0
        mins_per_page = self.total_setup_min() / sum(s.pages for s in self.shots)
        return hours * 60 / mins_per_page

def print_list(shot_list):
    print(f"=== {shot_list.title} — shooting order ===")
    for s in shot_list.shooting_order():
        print(f"{s.code:<7}{s.size:<7}{s.lens_mm:>3}mm  {s.movement:<9}"
              f"{s.location:<16}{s.setup_min:>3} min  {s.description}")
    total = shot_list.total_setup_min()
    print(f"\nShots: {len(shot_list.shots)} | Total setup: {total} min "
          f"({total / 60:.1f} h) | Pace: {shot_list.pages_per_day():.1f} pages/day")
    missing = shot_list.missing_coverage()
    print("Missing classic coverage:", missing or "none — every scene has WS/MS/CU")

def main():
    sl = ShotList("The Last Reel")
    sl.add("1", 1, "WS", 24, "crane", "Old Cinema", "Reveal dusty hall", 0.5)
    sl.add("1", 2, "MS", 35, "dolly", "Old Cinema", "Meera threads projector", 0.75)
    sl.add("1", 3, "CU", 85, "static", "Old Cinema", "Hands on film reel", 0.25)
    sl.add("1", 4, "INSERT", 100, "static", "Old Cinema", "Sprockets turning", 0.1)
    sl.add("2", 1, "WS", 18, "gimbal", "Rooftop", "Marquee at dawn", 0.5)
    sl.add("2", 2, "MCU", 50, "handheld", "Rooftop", "Arjun watches street", 0.5)
    sl.add("3", 1, "OTS", 40, "static", "Ticket Booth", "First customer arrives", 0.5)
    print_list(sl)

if __name__ == "__main__":
    main()
