"""Display-independent, guided investigation engine and illustrative simulations."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import math
from typing import cast
from uuid import uuid4

from curriculum import WORLDS, World
from science_skills import ScienceEvidence


PATHWAYS = WORLDS + (
    World("7", "Energy Detectives", "Investigation pilot; full Grade 7 curriculum is not available.", ()),
    World("8", "Thermal Engineers", "Investigation pilot; full Grade 8 curriculum is not available.", ()),
)
STAGES = ("prediction", "setup", "experiment", "observation", "measurement",
          "recording", "model", "conclusion", "complete")


def _saved_fields(value: object, expected: set[str]) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("A saved investigation record must be an object.")
    entries = cast(dict[object, object], value)
    if set(entries) != expected:
        raise ValueError("Invalid investigation record fields.")
    return {key: entries[key] for key in expected}


def _saved_list(value: object) -> list[object]:
    if not isinstance(value, list):
        raise ValueError("Saved investigation entries must be lists.")
    return cast(list[object], value)


def _saved_indices(value: object) -> tuple[int, ...]:
    indices: list[int] = []
    for index in _saved_list(value):
        if type(index) is not int:
            raise ValueError("Saved investigation settings must be integers.")
        indices.append(index)
    return tuple(indices)


@dataclass(frozen=True)
class Variable:
    id: str
    label: str
    values: tuple[float, ...]
    labels: tuple[str, ...]


@dataclass(frozen=True)
class Investigation:
    id: str
    title: str
    mission: str
    question: str
    concept: str
    variable: Variable
    controls: tuple[Variable, ...]
    outcome: str
    unit: str
    predictions: tuple[str, ...]
    observations: tuple[str, ...]
    model_nodes: tuple[str, ...]
    conclusion: str
    alternatives: tuple[str, ...]
    explanation: str

    @property
    def variables(self) -> tuple[Variable, ...]:
        return (self.variable,) + self.controls

    def simulate(self, settings: tuple[int, ...]) -> float:
        if (len(settings) != len(self.variables)
            or any(type(index) is not int or not 0 <= index < len(variable.values)
                   for index, variable in zip(settings, self.variables))):
            raise ValueError("Choose a valid setting for every variable.")
        changed, first, second = (
            variable.values[index] for variable, index in zip(self.variables, settings)
        )
        if self.id == "sunlight":
            value = second + .8 * first * changed
        elif self.id == "ramps":
            # Idealized work-energy model: m*g*h = friction*m*g*distance.
            value = changed / first
        elif self.id == "cooling":
            value = 20 + (second - 20) * math.exp(-.1 * first / (1 + .9 * changed))
        else:
            raise ValueError(f"No simulator for investigation {self.id}.")
        return round(value, 1)


INVESTIGATIONS = {
    "sunlight": Investigation(
        "sunlight", "Shade shelter", "Pip needs a shady place to rest. Test a cover over a tile before choosing.",
        "Does more sunlight make a tile warmer?", "ps.sunlight.warming",
        Variable("sunlight", "Sunlight", (0, .5, 1), ("Full shade", "Half sunlight", "Full sunlight")),
        (Variable("minutes", "Time in light", (5, 10, 15), ("5 minutes", "10 minutes", "15 minutes")),
         Variable("start", "Starting temperature", (20, 25, 30), ("20 C", "25 C", "30 C"))),
        "Tile temperature", "C",
        ("More sunlight: warmer tile", "More sunlight: cooler tile", "Sunlight makes no difference"),
        ("I watched where the light went.", "I looked for a shadow.", "I watched the tile's color."),
        ("More sunlight reaches the tile", "The tile gains more energy", "The tile gets warmer"),
        "More sunlight warmed the tile more in these trials.",
        ("More sunlight cooled the tile in these trials.", "Every tile outside is always hot."),
        "Our model shows sunlight warming a tile. Real surfaces and weather can give different readings."),
    "ramps": Investigation(
        "ramps", "Ramp to the rescue", "Tony needs to send a supply cart far enough to reach the beacon.",
        "How does ramp height change how far a cart rolls on level ground?", "ps.motion.ramp_height",
        Variable("height", "Ramp height", (10, 20, 30), ("10 cm", "20 cm", "30 cm")),
        (Variable("friction", "Level surface", (.2, .3, .4), ("Smooth", "Medium", "Rough")),
         Variable("mass", "Cart mass", (50, 100, 150), ("50 g", "100 g", "150 g"))),
        "Distance after the ramp", "cm",
        ("Higher ramp: farther roll", "Higher ramp: shorter roll", "Height makes no difference"),
        ("The cart rolled down the ramp.", "The cart slowed on the level track.", "I watched where it stopped."),
        ("Start the cart higher", "More stored energy becomes motion", "The cart rolls farther before stopping"),
        "The cart rolled farther from a higher ramp in these trials.",
        ("The cart rolled less far from a higher ramp.", "A higher ramp makes every cart roll forever."),
        "This model releases the cart without a push. Surface friction stops it on the level track. Real carts also lose energy on the ramp."),
    "cooling": Investigation(
        "cooling", "Keep the energy", "The beacon's field sensor needs a warm-water pack. Help Tony choose its wrap.",
        "How does insulation change cooling?", "ps.energy.insulation",
        Variable("layers", "Insulation layers", (0, 1, 2), ("No wrap", "One layer", "Two layers")),
        (Variable("minutes", "Cooling time", (5, 10, 15), ("5 minutes", "10 minutes", "15 minutes")),
         Variable("start", "Starting water temperature", (50, 60, 70), ("50 C", "60 C", "70 C"))),
        "Water temperature", "C",
        ("More insulation: stays warmer", "More insulation: cools faster", "Insulation creates new energy"),
        ("The water cooled toward room temperature.", "The wrap surrounded the cup.", "I watched the temperature fall."),
        ("Add insulation around the cup", "Energy transfers out more slowly", "Water stays warmer for the same time"),
        "With more insulation, water stayed warmer over the same time.",
        ("The wrap created new thermal energy.", "Insulation stopped all energy transfer forever."),
        "The room stays at 20 C in this simplified cooling model. Insulation slows energy transfer; it does not create energy."),
}


def investigation_for_grade(grade: str) -> Investigation:
    if grade not in {world.grade for world in PATHWAYS}:
        raise ValueError(f"Unknown grade: {grade}")
    return INVESTIGATIONS["sunlight" if grade in ("K", "1", "2")
                          else "ramps" if grade in ("3", "4", "5") else "cooling"]


@dataclass(frozen=True)
class Trial:
    settings: tuple[int, ...]
    observation: str
    measurement: float


@dataclass(frozen=True)
class InvestigationResult:
    session_id: str
    investigation_id: str
    grade: str
    completed_at: str
    prediction: int
    trials: tuple[Trial, ...]
    model: tuple[int, ...]
    evidence_indices: tuple[int, ...]
    conclusion: str
    support_count: int
    revisions: int
    version: int = 1

    @property
    def evidence(self) -> tuple[ScienceEvidence, ...]:
        concept = INVESTIGATIONS[self.investigation_id].concept
        keys = (concept, "practice.predict", "practice.fair_test", "practice.observe",
                "practice.measure", "practice.record", "practice.model", "practice.evidence")
        return tuple(ScienceEvidence(key, self.session_id, self.completed_at,
                                     "guided_investigation", True) for key in keys)

    @classmethod
    def from_dict(cls, data: object) -> "InvestigationResult":
        fields = _saved_fields(data, set(cls.__dataclass_fields__))
        text: dict[str, str] = {}
        for key in ("session_id", "investigation_id", "grade", "completed_at", "conclusion"):
            value = fields[key]
            if not isinstance(value, str) or not value:
                raise ValueError(f"Invalid investigation {key}.")
            text[key] = value
        counts: dict[str, int] = {}
        for key in ("prediction", "support_count", "revisions", "version"):
            value = fields[key]
            if type(value) is not int or value < 0:
                raise ValueError(f"Invalid investigation {key}.")
            counts[key] = value
        definition = investigation_for_grade(text["grade"])
        if counts["version"] != 1 or text["investigation_id"] != definition.id:
            raise ValueError("Unknown investigation version or grade assignment.")
        timestamp = datetime.fromisoformat(text["completed_at"])
        if timestamp.utcoffset() is None:
            raise ValueError("Investigation time must include a timezone.")
        if counts["prediction"] not in range(len(definition.predictions)):
            raise ValueError("Invalid saved prediction.")
        entries = _saved_list(fields["trials"])
        if not 2 <= len(entries) <= 6:
            raise ValueError("Invalid saved trials.")
        trials: list[Trial] = []
        for item in entries:
            entry = _saved_fields(item, {"settings", "observation", "measurement"})
            observation, measurement = entry["observation"], entry["measurement"]
            if (not isinstance(observation, str)
                or not observation.strip() or len(observation) > 300
                or not isinstance(measurement, (int, float)) or isinstance(measurement, bool)
                or abs(measurement) > 10000 or not math.isfinite(measurement)):
                raise ValueError("Invalid saved observation or measurement.")
            settings = _saved_indices(entry["settings"])
            expected = definition.simulate(settings)
            if abs(measurement - expected) > .051:
                raise ValueError("Saved measurement does not match the trial.")
            trials.append(Trial(settings, observation, measurement))
        model = _saved_indices(fields["model"])
        indices = _saved_indices(fields["evidence_indices"])
        if (model != tuple(range(len(definition.model_nodes)))
            or text["conclusion"] != definition.conclusion
            or len(indices) != 2 or len(set(indices)) != 2
            or any(not 0 <= index < len(trials) for index in indices)
            or not comparable(trials[indices[0]], trials[indices[1]])
            or any(trial.settings[1:] != trials[0].settings[1:] for trial in trials)):
            raise ValueError("Saved conclusion needs a fair comparison and a complete model.")
        if counts["support_count"] > len(trials):
            raise ValueError("Saved reading support exceeds the number of trials.")
        return cls(text["session_id"], definition.id, text["grade"], text["completed_at"],
                   counts["prediction"], tuple(trials), model, indices,
                   text["conclusion"], counts["support_count"], counts["revisions"])


def comparable(first: Trial, second: Trial) -> bool:
    return first.settings[0] != second.settings[0] and first.settings[1:] == second.settings[1:]


@dataclass
class InvestigationSession:
    grade: str
    stage: str = field(init=False, default="prediction")
    session_id: str = field(init=False, default_factory=lambda: str(uuid4()))
    definition: Investigation = field(init=False)
    settings: list[int] = field(init=False)
    prediction: int | None = field(init=False, default=None)
    trials: list[Trial] = field(init=False, default_factory=list[Trial])
    observation: str = field(init=False, default="")
    measured: float | None = field(init=False, default=None)
    model: list[int] = field(init=False, default_factory=list[int])
    evidence_indices: list[int] = field(init=False, default_factory=list[int])
    support_count: int = field(init=False, default=0)
    revisions: int = field(init=False, default=0)
    result: InvestigationResult | None = field(init=False, default=None)
    feedback: str = field(init=False, default="")

    def __post_init__(self):
        self.definition = investigation_for_grade(self.grade)
        self.settings = [0] * len(self.definition.variables)

    def require(self, *stages: str) -> None:
        if self.stage not in stages:
            raise ValueError(f"This action is not available during {self.stage}.")

    def predict(self, index: int) -> None:
        self.require("prediction")
        if type(index) is not int or index not in range(len(self.definition.predictions)):
            raise ValueError("Choose a prediction.")
        self.prediction = index
        self.stage = "setup"
        self.feedback = "A prediction is an idea to test, not a score. Let's find out!"

    def change_setting(self, variable: int, step: int) -> None:
        self.require("setup", "experiment")
        if (type(variable) is not int or variable not in range(len(self.settings))
            or type(step) is not int or step not in (-1, 1)):
            raise ValueError("Choose a valid variable and direction.")
        if self.trials and variable != 0:
            raise ValueError("Keep the control settings the same for a fair comparison.")
        size = len(self.definition.variables[variable].values)
        self.settings[variable] = (self.settings[variable] + step) % size
        self.feedback = ""

    def finish_setup(self) -> None:
        self.require("setup")
        self.stage = "experiment"
        self.feedback = f"Change {self.definition.variable.label.lower()}. Keep the other settings alike."

    def run(self) -> None:
        self.require("experiment")
        if len(self.trials) >= 6:
            raise ValueError("The journal holds 6 trials. Compare your recorded trials now.")
        if self.trials and tuple(self.settings) == self.trials[-1].settings:
            raise ValueError("Change the test variable before running the next trial.")
        self.observation = ""
        self.measured = None
        self.stage = "observation"
        self.feedback = "Watch what changed. Write or choose something you noticed."

    @property
    def reading(self) -> float:
        return self.definition.simulate(tuple(self.settings))

    def observe(self, text: str) -> None:
        self.require("observation")
        if not text.strip() or len(text) > 300:
            raise ValueError("Add a short observation (up to 300 characters).")
        self.observation = text.strip()
        self.stage = "measurement"
        self.feedback = "Read the instrument, then enter its number. The unit is already shown."

    def measure(self, value: float, assisted: bool = False) -> bool:
        self.require("measurement")
        if type(value) not in (int, float) or abs(value) > 10000 or not math.isfinite(value):
            raise ValueError("Enter a finite measurement.")
        if abs(value - self.reading) > .051:
            self.revisions += 1
            self.feedback = "Look at the instrument again. Include the digit after the decimal point."
            return False
        self.support_count += int(assisted)
        self.measured = float(value)
        self.stage = "recording"
        self.feedback = "Check your note, setting, number, and unit. Add this trial to your journal."
        return True

    def record(self) -> None:
        self.require("recording")
        if self.measured is None:
            raise ValueError("Measure before recording a trial.")
        self.trials.append(Trial(tuple(self.settings), self.observation, self.measured))
        self.stage = "experiment"
        self.feedback = "Trial saved. Change the test variable and try again, or compare your results."

    def build_model(self) -> None:
        self.require("experiment")
        if not any(comparable(first, second) for first in self.trials for second in self.trials):
            raise ValueError("Record at least two trials with different test settings and the same controls.")
        self.stage = "model"
        self.feedback = "Build an arrow model. Add what changes first, then what happens, then the result."

    def add_model_node(self, index: int) -> None:
        self.require("model")
        if type(index) is not int or index not in range(len(self.definition.model_nodes)) or index in self.model:
            raise ValueError("Choose an unused part of the model.")
        self.model.append(index)

    def check_model(self) -> bool:
        self.require("model")
        if self.model != list(range(len(self.definition.model_nodes))):
            self.revisions += 1
            self.feedback = "Start with the setting you changed. Connect it to the process, then the measured result."
            return False
        self.stage = "conclusion"
        self.feedback = "Choose two journal rows as evidence, then choose the conclusion they support."
        return True

    def clear_model(self) -> None:
        self.require("model")
        self.model.clear()
        self.feedback = "Try another chain of causes and effects."

    def select_evidence(self, index: int) -> None:
        self.require("conclusion")
        if type(index) is not int or index not in range(len(self.trials)):
            raise ValueError("Choose a recorded trial.")
        if index in self.evidence_indices:
            self.evidence_indices.remove(index)
        else:
            self.evidence_indices = (self.evidence_indices + [index])[-2:]

    def conclude(self, text: str) -> bool:
        self.require("conclusion")
        if len(self.evidence_indices) != 2 or not comparable(
                self.trials[self.evidence_indices[0]], self.trials[self.evidence_indices[1]]):
            self.feedback = "Choose two rows with different test settings and the same controls."
            return False
        if text != self.definition.conclusion:
            self.revisions += 1
            self.feedback = "Compare the two readings. Make a claim about these trials, not every possible real-world test."
            return False
        if self.prediction is None:
            raise ValueError("A prediction is required before a conclusion.")
        self.result = InvestigationResult(
            self.session_id, self.definition.id, self.grade, datetime.now(timezone.utc).isoformat(),
            self.prediction, tuple(self.trials), tuple(self.model), tuple(self.evidence_indices),
            text, self.support_count, self.revisions)
        self.stage = "complete"
        self.feedback = ("Your first idea matched the result." if self.prediction == 0
                         else "The evidence changed your first idea. That is good science!")
        return True
