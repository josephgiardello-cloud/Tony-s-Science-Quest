"""Grade 1 Science Curriculum."""
from . import Question, Lesson


GRADE = "1"
NAME = "Young Scientist"
DESCRIPTION = "You're growing into a real scientist! Let's explore the world of science together!"

LESSONS = [
    # Matter - Mass and Volume
    ("Mass and Weight", "mass_weight",
     "Objects made of matter have mass. Mass tells us how much matter is in an object.",
     (
         Question("mass_weight",
                  "Which object has more mass?",
                  ("A feather", "A bowling ball", "A tennis ball"),
                  "A bowling ball",
                  "Imagine lifting each object with your hands."),
         ),
    ),
    # Matter - States
    ("States of Matter Review", "states_of_matter_states",
     "Matter can be a solid, liquid, or gas. A liquid flows and takes the shape of its cup.",
     (
         Question("states_of_matter_states",
                  "Milk flows and takes the shape of its cup. Is milk a solid, liquid, or gas?",
                  ("Solid", "Liquid", "Gas"),
                  "Liquid",
                  "Think about what happens when you pour water into a cup.",
                  legacy_identity=("Which state flows and takes the shape of its container, but keeps its volume?", "Liquid")),
         ),
    ),
    # Plants - Parts
    ("Parts of a Plant", "plant_parts",
     "Plants have roots, stems, leaves, flowers, and seeds!",
     (
         Question("plant_parts",
                  "Which part of a plant takes in water from the soil?",
                  ("Stem", "Leaf", "Root"),
                  "Root",
                  "Which part grows down into the soil?",
                  legacy_identity=("Which part of a plant absorbs water from the soil?", "Root")),
         ),
    ),
    # Animals - Classification
    ("Animal Groups", "animal_classification",
     "Animals can be grouped by how they move or what they eat.",
     (
         Question("animal_classification",
                  "Which animal is a mammal?",
                  ("Frog", "Eagle", "Cat"),
                  "Cat",
                  "Look for an animal with fur that feeds its babies milk."),
         ),
    ),
    # Weather - Seasons
    ("The Seasons", "seasons",
     "Many places have four seasons: spring, summer, fall, and winter. The weather in each season can be different in different places.",
     (
         Question("seasons",
                  "Which season comes after summer?",
                  ("Spring", "Winter", "Fall"),
                  "Fall",
                  "Think of the season when leaves often change color."),
         ),
    ),
    # Earth Science - Rocks
    ("Types of Rocks", "types_of_rocks",
     "Igneous rocks form when melted rock cools. Sedimentary rocks form from pieces pressed or stuck together. Heat and pressure change rocks into metamorphic rocks.",
     (
         Question("types_of_rocks",
                  "Which rock is made from melted rock that cooled?",
                  ("Sedimentary", "Metamorphic", "Igneous"),
                  "Igneous",
                  "Think about rocks that form near volcanoes."),
         ),
    ),
    # Earth Science - Water Cycle
    ("The Water Cycle", "water_cycle",
     "Water evaporates, forms clouds, then falls as rain. This is the water cycle!",
     (
         Question("water_cycle",
                  "What happens to water when it gets very hot?",
                  ("It freezes", "It evaporates", "It condenses"),
                  "It evaporates",
                  "Think about the water disappearing from a puddle in the sun."),
         ),
    ),
    # Force and Motion
    ("Push and Pull", "push_pull",
     "A push or pull is called a force. Forces can make things move!",
     (
         Question("push_pull",
                  "What do you need to kick a ball?",
                  ("A push", "A pull", "Both"),
                  "A push",
                  "Does your foot move the ball away from you or toward you?"),
         ),
    ),
]
