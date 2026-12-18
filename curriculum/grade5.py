"""Grade 5 Science Curriculum."""
from . import Question, Lesson


GRADE = "5"
NAME = "Master Scientist"
DESCRIPTION = "You're almost a master scientist! Let's tackle some big science ideas!"

LESSONS = [
    # Matter - Mixtures and Solutions
    ("Solutions", "solutions",
     "A solution is when one substance dissolves completely in another.",
     (
         Question("solutions",
                  "What do you call a mixture where one substance dissolves in another?",
                  ("Suspension", "Solution", "Colloid"),
                  "Solution",
                  "Think about the name for a mixture that is evenly mixed."),
         ),
    ),
    # Plants - Adaptations
    ("Plant Adaptations", "plant_adaptations",
     "Plants have adaptations to survive in different environments.",
     (
         Question("plant_adaptations",
                  "What adaptation helps cacti survive in deserts?",
                  ("Thick stems for water storage", "Large leaves for photosynthesis", "Thin roots"),
                  "Thick stems for water storage",
                  "Consider how a plant can keep a supply of water."),
         ),
    ),
    # Animals - Migration
    ("Animal Migration", "animal_migration",
     "Some animals migrate seasonally, often in response to changing food supplies.",
     (
         Question("animal_migration",
                  "Why do many birds in the Northern Hemisphere migrate south in the fall?",
                  ("To find places with more available food", "To find places with less available food", "To make the seasons stop changing"),
                  "To find places with more available food",
                  "Think about what changes when insects and other resources become scarce.",
                  legacy_identity=("Why do birds migrate south in the fall?",
                                   "To find warmer climates and food")),
         ),
    ),
    # Weather - Atmosphere
    ("The Atmosphere", "atmosphere_layers",
     "Earth's atmosphere has layers: troposphere, stratosphere, mesosphere, thermosphere.",
     (
         Question("atmosphere_layers",
                  "Where do most weather events happen?",
                  ("Stratosphere", "Troposphere", "Mesosphere"),
                  "Troposphere",
                  "Think about the atmospheric layer closest to Earth's surface."),
         ),
    ),
    # Earth Science - Plate Tectonics
    ("Plate Tectonics", "plate_tectonics",
     "Earth's lithosphere is divided into moving plates. Their interactions can cause earthquakes, mountains, or volcanoes.",
     (
         Question("plate_tectonics",
                  "What happens when tectonic plates pull apart?",
                  ("Ocean trenches form at subduction zones", "Rift valleys form", "Continents collide"),
                  "Rift valleys form",
                  "What kind of landform might develop where the crust stretches?"),
         ),
    ),
    # Force and Motion - Newton's Laws
    ("Newton's First Law", "newtons_first_law",
     "An object at rest stays at rest, and an object in motion keeps the same velocity, unless acted on by an unbalanced net force.",
     (
         Question("newtons_first_law",
                  "What is inertia?",
                  ("The tendency to resist changes in motion", "The speed of light", "Gravity"),
                  "The tendency to resist changes in motion",
                  "Consider how an object responds when its motion is changed."),
         ),
    ),
    # Energy - Renewable vs Non-renewable
    ("Renewable and Non-Renewable Energy", "renewable_non_renewable_energy",
     "Some energy sources can be replenished naturally. These are renewable.",
     (
         Question("renewable_non_renewable_energy",
                  "Which of these is a non-renewable energy source?",
                  ("Solar", "Wind", "Coal"),
                  "Coal",
                  "Which source forms much more slowly than people use it?"),
         ),
    ),
    # Ecosystems - Interactions
    ("Ecosystem Interactions", "ecosystem_interactions",
     "In an ecosystem, organisms interact through predation, competition, and symbiosis.",
     (
         Question("ecosystem_interactions",
                  "What type of interaction is when a bee pollinates a flower?",
                  ("Predation", "Symbiosis", "Competition"),
                  "Symbiosis",
                  "Think about an interaction in which both living things benefit."),
         ),
    ),
]
