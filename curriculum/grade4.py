"""Grade 4 Science Curriculum."""
from . import Question, Lesson


GRADE = "4"
NAME = "Science Explorer"
DESCRIPTION = "You're becoming a true scientist! Let's explore even more!"

LESSONS = [
    # Matter - Atoms and Molecules
    ("Atoms and Molecules", "atoms_molecules",
     "Matter is made of atoms. Atoms can bond together to form molecules.",
     (
         Question("atoms_molecules",
                  "What are the building blocks of elements that can bond to form molecules?",
                  ("Cells", "Atoms", "Tissues"),
                  "Atoms",
                  "Think about the tiny building blocks that can join into molecules.",
                  legacy_identity=("What are the smallest parts that make up all matter?", "Atoms")),
         ),
    ),
    # Plants - Reproduction
    ("Plant Reproduction", "plant_reproduction",
     "Plants can reproduce by seeds, spores, or vegetatively.",
     (
         Question("plant_reproduction",
                  "Which plant reproduces using spores?",
                  ("Rose", "Fern", "Oak tree"),
                  "Fern",
                  "Which choice has no flowers or cones?"),
         ),
    ),
    # Animals - Life Cycles
    ("Animal Life Cycles", "animal_life_cycles",
     "Many animals go through a life cycle with different stages.",
     (
         Question("animal_life_cycles",
                  "What is the first stage of a butterfly's life?",
                  ("Egg", "Larva/caterpillar", "Pupa/chrysalis"),
                  "Egg",
                  "Think about the stage before a caterpillar hatches."),
         ),
    ),
    # Weather - Water Cycle Details
    ("Water Cycle Stages", "water_cycle_stages",
     "The water cycle has four main stages: evaporation, condensation, precipitation, and collection.",
     (
         Question("water_cycle_stages",
                  "What is the opposite of evaporation?",
                  ("Condensation", "Precipitation", "Collection"),
                  "Condensation",
                  "Think about droplets forming on a cold window."),
         ),
    ),
    # Earth Science - Weathering and Erosion
    ("Weathering and Erosion", "weathering_erosion",
     "Weathering breaks down rocks. Erosion moves the broken pieces.",
     (
         Question("weathering_erosion",
                  "What is weathering?",
                  ("Moving soil by wind or water", "Breaking down rocks", "Building mountains"),
                  "Breaking down rocks",
                  "This process changes a rock before its pieces are carried away."),
         ),
    ),
    # Force and Motion - Simple Machines
    ("Simple Machines", "simple_machines",
     "Simple machines make work easier: levers, pulleys, inclined planes, wheels and axles.",
     (
         Question("simple_machines",
                  "Which simple machine is a ramp?",
                  ("Lever", "Inclined plane", "Pulley"),
                  "Inclined plane",
                  "Look for a sloping surface."),
         ),
    ),
    # Energy - Electrical Circuits
    ("Electrical Circuits", "electrical_circuits",
     "An electrical circuit needs a complete path for electricity to flow.",
     (
         Question("electrical_circuits",
                  "What happens if there is a break in an electrical circuit?",
                  ("More current flows", "No current flows", "The battery gets hot"),
                  "No current flows",
                  "A current needs a complete path."),
         ),
    ),
    # Ecosystems - Biomes
    ("Biomes", "biomes",
     "A biome is a large area with similar climate and plant and animal life.",
     (
         Question("biomes",
                  "Which listed biome typically has long, very cold winters?",
                  ("Tropical rainforest", "Desert", "Tundra"),
                  "Tundra",
                  "Think about long winters and a short growing season.",
                  legacy_identity=("Which biome has the coldest temperatures?", "Tundra")),
         ),
    ),
]
