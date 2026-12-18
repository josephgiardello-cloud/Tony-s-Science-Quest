"""Kindergarten Science Curriculum."""
from . import Question, Lesson


GRADE = "K"
NAME = "Tiny Explorer"
DESCRIPTION = "Welcome to the world of science! Let's explore plants, animals, weather, and more!"

LESSONS = [
    # Life Cycles - Plants
    ("Growing Plants", "plant_life_cycle",
     "Many plants grow from seeds. Most plants need water and light; their roots also need nutrients.",
     (
         Question("plant_life_cycle",
                  "What do plants need to grow?",
                  ("Water", "Chocolate", "Rock"),
                  "Water",
                  "Think about what you give a thirsty plant."),
         ),
    ),
    # Life Cycles - Animals
    ("Animal Babies", "animal_babies",
     "Many animals have babies that look like tiny versions of their parents!",
     (
         Question("animal_babies",
                  "What is a baby bird called?",
                  ("Puppy", "Cub", "Chick"),
                  "Chick",
                  "Think about the baby that comes out of a bird's egg.",
                  legacy_identity=("A baby bird is called a?", "Chick")),
         ),
    ),
    # Weather
    ("Weather Today", "weather_types",
     "The weather changes every day. Sometimes it's sunny, sometimes rainy!",
     (
         Question("weather_types",
                  "What do we wear when it is very cold outside?",
                  ("Swimsuit", "Coat", "Sandals"),
                  "Coat",
                  "Which choice covers your arms and keeps you warm?"),
         ),
    ),
    # Senses
    ("Our Five Senses", "five_senses",
     "We use our senses to learn about the world around us!",
     (
         Question("five_senses",
                  "Which sense do you use when you smell a flower?",
                  ("Touch", "Smell", "Taste"),
                  "Smell",
                  "Which sense uses your nose?"),
         ),
    ),
    # States of Matter - Solids
    ("Solids and Liquids", "states_of_matter_solids",
     "Solids usually keep their shape, though some solids are soft or bendable.",
     (
         Question("states_of_matter_solids",
                  "Which of these is a solid?",
                  ("Water", "Air", "Wood"),
                  "Wood",
                  "Think about what keeps its shape when you put it in a cup."),
         ),
    ),
    # States of Matter - Liquids
    ("Liquids Around Us", "states_of_matter_liquids",
     "Liquids flow and take the shape of their container.",
     (
         Question("states_of_matter_liquids",
                  "Which of these is a liquid?",
                  ("Ice", "Steam", "Milk"),
                  "Milk",
                  "Which choice can you pour from a cup?"),
         ),
    ),
    # Light and Sound
    ("Light Sources", "light_sources",
     "Some things make their own light. These are called light sources!",
     (
         Question("light_sources",
                  "Which one does not make light?",
                  ("Sun", "Lamp", "Rock"),
                  "Rock",
                  "Think about which one stays dark when you turn the lights off.",
                  legacy_identity=("Which of these is NOT a light source?", "Rock")),
         ),
    ),
    # Sound
    ("Making Sound", "sound_waves",
     "Sound happens when things vibrate or shake!",
     (
         Question("sound_waves",
                  "What makes a drum's sound?",
                  ("Its top shaking", "Cold air", "Still water"),
                  "Its top shaking",
                  "Watch what moves back and forth when you tap a drum.",
                  legacy_identity=("What makes a drum make sound?", "Vibrating skin")),
         ),
    ),
]
