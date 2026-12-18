"""Grade 2 Science Curriculum."""
from . import Question, Lesson


GRADE = "2"
NAME = "Growing Explorer"
DESCRIPTION = "You're getting better at science every day! Let's keep exploring!"

LESSONS = [
    # Matter - Properties
    ("Properties of Matter", "matter_properties",
     "Matter has properties like color, texture, and hardness.",
     (
         Question("matter_properties",
                  "Which property describes how rough or smooth something is?",
                  ("Color", "Texture", "Shape"),
                  "Texture",
                  "Think about how the surface feels."),
         ),
    ),
    # Matter - Mixtures
    ("Mixtures", "mixtures",
     "A mixture has two or more materials together. Mixing them does not make a new substance.",
     (
         Question("mixtures",
                  "Which of these is a mixture?",
                  ("Water", "Salt water", "Salt"),
                  "Salt water",
                  "Look for a choice made from more than one substance."),
         ),
    ),
    # Plants - Life Cycle
    ("Plant Life Cycle", "plant_life_cycle_2",
     "Plants grow from seed to adult through stages: seed, sprout, plant, flower.",
     (
         Question("plant_life_cycle_2",
                  "A seed starts to grow. What small plant comes out?",
                  ("A flower", "A sprout", "A leaf"),
                  "A sprout",
                  "Think about the new growth you see before flowers appear.",
                  legacy_identity=("What comes after a seed germinates?", "A sprout")),
         ),
    ),
    # Animals - Habitats
    ("Animal Habitats", "animal_habitats",
     "Animals live in places called habitats. Each habitat has special features.",
     (
         Question("animal_habitats",
                  "Which animal lives in a desert?",
                  ("Penguin", "Camel", "Fish"),
                  "Camel",
                  "Which animal can live with very little water?"),
         ),
    ),
    # Weather - Clouds
    ("Clouds and Rain", "clouds_rain",
     "Clouds contain tiny water droplets or ice. Droplets can grow and fall as rain.",
     (
         Question("clouds_rain",
                  "What do we call tiny drops of water that fall from the sky?",
                  ("Rain", "Snow", "Hail"),
                  "Rain",
                  "Think about the liquid that falls from clouds."),
         ),
    ),
    # Earth Science - Soil
    ("Soil and Erosion", "soil_erosion",
     "Wind and water can move soil. This is called erosion.",
     (
         Question("soil_erosion",
                  "Which can move loose soil from one place to another?",
                  ("Wind and rain", "Sunlight", "Moonlight"),
                  "Wind and rain",
                  "Think about moving air and flowing water."),
         ),
    ),
    # Force and Motion - Friction
    ("Friction", "friction",
     "Friction is a force that makes it harder for two surfaces to slide past each other.",
     (
         Question("friction",
                  "Why is it easier to slide on ice than on rough pavement?",
                  ("Low friction", "High friction", "No friction"),
                  "Low friction",
                  "Think about which surface makes sliding harder."),
         ),
    ),
    # Energy - Heat
    ("Heat and Temperature", "heat_temperature",
     "Temperature tells us how hot or cold something is.",
     (
         Question("heat_temperature",
                  "What tool do we use to measure temperature?",
                  ("Thermometer", "Ruler", "Scale"),
                  "Thermometer",
                  "Which tool is used to measure how hot or cold something is?"),
         ),
    ),
]
