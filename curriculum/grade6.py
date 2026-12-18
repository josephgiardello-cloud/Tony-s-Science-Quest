"""Grade 6 Science Curriculum."""
from . import Question, Lesson


GRADE = "6"
NAME = "Science Master"
DESCRIPTION = "You're a science master! Let's review everything we've learned!"

LESSONS = [
    # Matter - Phase Changes
    ("Phase Changes", "phase_changes",
     "Matter can change between solid, liquid, and gas through heating or cooling.",
     (
         Question("phase_changes",
                  "What is the process called when a liquid turns into a gas?",
                  ("Freezing", "Melting", "Boiling/evaporation"),
                  "Boiling/evaporation",
                  "Think about what happens to water left in an open dish."),
         ),
    ),
    # Plants - Transpiration
    ("Transpiration in Plants", "transpiration",
     "Plants release water vapor through their leaves. This is called transpiration.",
     (
         Question("transpiration",
                  "What do we call the process of plants releasing water vapor?",
                  ("Photosynthesis", "Respiration", "Transpiration"),
                  "Transpiration",
                  "Look for the term describing water leaving a plant."),
         ),
    ),
    # Animals - Cell Structure
    ("Animal and Plant Cells", "animal_plant_cells",
     "Most plant and animal cells have a nucleus. Plant cells also have cell walls.",
     (
         Question("animal_plant_cells",
                  "Which structure is found in both plant and animal cells?",
                  ("Cell wall", "Chloroplast", "Nucleus"),
                  "Nucleus",
                  "Which listed structure contains most of a cell's genetic material?"),
         ),
    ),
    # Weather - Climate Change
    ("Climate Change", "climate_change",
     "Global warming causes climate change, which affects weather patterns worldwide.",
     (
         Question("climate_change",
                  "What gas traps heat in the atmosphere and contributes to global warming?",
                  ("Oxygen", "Carbon dioxide", "Nitrogen"),
                  "Carbon dioxide",
                  "Which listed gas is released when fossil fuels burn?"),
         ),
    ),
    # Earth Science - Volcanoes
    ("Volcanic Eruptions", "volcanic_eruptions",
     "Magma rises through cracks in the crust and erupts as lava at the surface.",
     (
         Question("volcanic_eruptions",
                  "What is magma called when it reaches Earth's surface?",
                  ("Lava", "Ash", "Smoke"),
                  "Lava",
                  "Magma is molten rock below the surface; the name changes at the surface."),
         ),
    ),
    # Force and Motion - Gravity
    ("Gravity", "gravity",
     "Gravity is a force that pulls objects toward each other. Earth's gravity keeps us on the ground.",
     (
         Question("gravity",
                  "What force keeps our feet on the ground?",
                  ("Magnetism", "Friction", "Gravity"),
                  "Gravity",
                  "Which force attracts objects with mass toward one another?"),
         ),
    ),
    # Energy - Conservation of Energy
    ("Conservation of Energy", "conservation_of_energy",
     "Energy cannot be created or destroyed, only changed from one form to another.",
     (
         Question("conservation_of_energy",
                  "What happens to energy in a closed system?",
                  ("It disappears", "It stays the same total amount", "It increases"),
                  "It stays the same total amount",
                  "Conservation means accounting for energy even when its form changes."),
         ),
    ),
    # Ecosystems - Food Webs
    ("Food Webs", "food_webs",
     "A food web shows many interconnected food chains in an ecosystem.",
     (
         Question("food_webs",
                  "What is a food web?",
                  ("A single chain of who eats whom", "Many interconnected food chains", "Only plants and animals"),
                  "Many interconnected food chains",
                  "Think of several food chains linked together."),
         ),
    ),
]
