"""Grade 3 Science Curriculum."""
from . import Question, Lesson


GRADE = "3"
NAME = "Curious Scientist"
DESCRIPTION = "You're asking great questions! Let's dig deeper into science!"

LESSONS = [
    # Matter - Changes
    ("Physical and Chemical Changes", "physical_chemical_changes",
     "Some changes are physical (like tearing paper) and some are chemical (like burning wood).",
     (
         Question("physical_chemical_changes",
                  "Which of these is a chemical change?",
                  ("Tearing paper", "Burning wood", "Melting ice"),
                  "Burning wood",
                  "Look for a change that produces new substances."),
         ),
    ),
    # Plants - Photosynthesis
    ("Photosynthesis", "photosynthesis",
     "Plants make their own food using sunlight. This process is called photosynthesis.",
     (
         Question("photosynthesis",
                  "What do plants need to perform photosynthesis?",
                  ("Sunlight, water, and carbon dioxide", "Only soil", "Only sunlight"),
                  "Sunlight, water, and carbon dioxide",
                  "Plants need light, a liquid from their roots, and a gas from the air."),
         ),
    ),
    # Animals - Adaptations
    ("Animal Adaptations", "animal_adaptations",
     "Animals have special features called adaptations that help them survive.",
     (
         Question("animal_adaptations",
                  "What is a giraffe's long neck an adaptation for?",
                  ("Running fast", "Reaching high leaves", "Swimming"),
                  "Reaching high leaves",
                  "Think about where a giraffe can find food."),
         ),
    ),
    # Weather - Temperature and Climate
    ("Temperature and Climate", "temperature_climate",
     "Climate is the average weather in an area over a long time.",
     (
         Question("temperature_climate",
                  "What is climate?",
                  ("The weather today", "Average weather over many years", "How much it rains"),
                  "Average weather over many years",
                  "Look for a pattern over a long period, not a single day."),
         ),
    ),
    # Earth Science - Layers
    ("Layers of the Earth", "layers_of_earth",
     "The Earth has layers: crust, mantle, outer core, and inner core.",
     (
         Question("layers_of_earth",
                  "Which layer of the Earth are we standing on?",
                  ("Mantle", "Inner core", "Crust"),
                  "Crust",
                  "We live on the outermost solid layer."),
         ),
    ),
    # Force and Motion - Balanced Forces
    ("Balanced and Unbalanced Forces", "balanced_unbalanced_forces",
     "Forces are balanced when their combined force is zero. An unbalanced net force changes motion.",
     (
         Question("balanced_unbalanced_forces",
                  "What happens when balanced forces act on an object?",
                  ("Its motion stays the same", "It must speed up", "It must change direction"),
                  "Its motion stays the same",
                  "Consider whether equal opposite forces change the object's speed or direction."),
         ),
    ),
    # Energy - Types of Energy
    ("Types of Energy", "types_of_energy",
     "Energy comes in many forms: heat, light, sound, electrical, and more.",
     (
         Question("types_of_energy",
                  "What type of energy does a battery provide?",
                  ("Chemical to electrical", "Heat only", "Sound"),
                  "Chemical to electrical",
                  "A battery stores energy that a circuit can use."),
         ),
    ),
    # Ecosystems - Food Chains
    ("Food Chains", "food_chains",
     "A food chain shows how energy flows from one organism to another.",
     (
         Question("food_chains",
                  "In a food chain, what eats the producer?",
                  ("The consumer", "The surrounding air", "The producer's light source"),
                  "The consumer",
                  "Think about an animal that eats plants."),
         ),
    ),
]
