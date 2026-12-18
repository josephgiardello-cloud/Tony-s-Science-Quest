"""Additional authored questions for interpreting science observations."""
from . import Lesson, Question


_LEGACY_IDENTITIES: dict[tuple[str, str], tuple[str, str]] = {
    ("2", "Why test two designs more than once?"): (
        "Why test two designs more than once?", "To see whether the results are consistent"),
}


_LESSONS = {
    "K": (
        "Investigate a School Garden", "garden_observations",
        "Scientists use their senses and simple records to notice patterns in a garden. Plants need suitable light and water.",
        (
            ("Two seedlings are the same size. One gets light; one stays in a dark closet. What is different?", ("The amount of light", "The kind of seed", "The size at the start"), "The amount of light", "Compare where each seedling is kept."),
            ("A plant's soil feels dry. What could you observe again after watering it?", ("How the soil feels", "The color of the classroom wall", "The time of sunrise last year"), "How the soil feels", "Look for a change near the roots."),
            ("A garden has three red flowers and one yellow flower. Which color has more flowers?", ("Red", "Yellow", "They are equal"), "Red", "Count the flowers of each color."),
            ("A leaf is green today and yellow a week later. What did you notice?", ("A color change over time", "A change in the leaf's sound", "A change in the Moon"), "A color change over time", "Compare what the leaf looked like on the two days."),
            ("You see an insect on a flower. What is an observation?", ("The insect is on a flower", "The insect is looking for a new home", "The insect likes this flower best"), "The insect is on a flower", "Choose what you can actually see."),
            ("A seedling bends toward a bright window. What question could you investigate?", ("Does light affect which way it grows?", "What is the seedling's favorite song?", "Can the seedling drive a car?"), "Does light affect which way it grows?", "Pick a question about something you can observe."),
            ("Which record would help show how a seedling changes each week?", ("Drawings made on different days", "Drawings of different plants on one day", "Drawings of the pot without the plant"), "Drawings made on different days", "A useful record lets you compare different times."),
            ("A plant is growing in a small pot. Which part usually holds it in the soil?", ("Roots", "Flowers", "Petals"), "Roots", "Look for the part below the surface."),
            ("After rain, which garden observation could you safely make?", ("Whether the soil looks wet", "Whether a plant can talk", "Whether the Sun is made of soil"), "Whether the soil looks wet", "Look at the ground around the plants."),
            ("Two leaves look alike in shape but differ in size. How could you describe them?", ("Same shape, different sizes", "Same size, different shapes", "Different in both size and shape"), "Same shape, different sizes", "Compare shape and size separately."),
        ),
    ),
    "1": (
        "Patterns of Light and Shadows", "shadow_patterns",
        "Light travels from a source. Objects can block some light, producing shadows that can change as a light source moves.",
        (
            ("A block sits between a lamp and a wall. Where can a shadow appear?", ("On the wall behind the block", "On the wall between the lamp and the block", "On the wall where no light is blocked"), "On the wall behind the block", "Imagine the path from the lamp to the wall."),
            ("A child moves a flashlight while keeping a toy still. What can change?", ("The toy's shadow", "The toy's material", "The color of the floor paint"), "The toy's shadow", "Think about where the light is coming from."),
            ("At noon a tree's shadow is shorter than it was in the morning. What was compared?", ("Shadow length at two times", "Two tree species", "Rainfall in two towns"), "Shadow length at two times", "Look at what was measured and when."),
            ("Which object lets most light pass through so you can see clearly?", ("A clear window", "A wooden door", "A thick brick"), "A clear window", "Which material can you see through?"),
            ("A curtain blocks light from a window. What happens behind the curtain?", ("Less light reaches the room", "The curtain makes sunlight", "The window disappears"), "Less light reaches the room", "Think about what reaches the space behind the fabric."),
            ("How could you record a shadow's position in the morning and afternoon?", ("Trace it at both times", "Trace it once without noting the time", "Guess without looking"), "Trace it at both times", "You need a record for each time."),
            ("A flashlight is turned off. Why is its beam no longer visible?", ("It is no longer producing light", "It has become a shadow", "It has pulled the wall closer"), "It is no longer producing light", "What did the flashlight provide when it was on?"),
            ("Which question could be tested with a lamp and a toy?", ("Does moving the lamp change the shadow?", "Does the toy prefer the lamp on or off?", "Does the lamp enjoy making a shadow?"), "Does moving the lamp change the shadow?", "Choose something you can change and observe."),
            ("A tree makes a shady spot. What blocks some sunlight?", ("The tree", "The shadow", "The soil under the tree"), "The tree", "Find the object between the Sun and the ground."),
            ("A pencil's shadow points right when a lamp is on the left. What might happen if the lamp moves right?", ("The shadow can move left", "The pencil must disappear", "The lamp becomes a plant"), "The shadow can move left", "Trace the direction light travels past the pencil."),
        ),
    ),
    "2": (
        "Testing Materials for a Purpose", "material_tests",
        "Engineers compare materials by testing properties. A fair comparison uses the same test conditions for each material.",
        (
            ("A paper towel absorbs 4 spoonfuls of water; a plastic sheet absorbs none. Which absorbed more?", ("The paper towel", "The plastic sheet", "They absorbed the same amount"), "The paper towel", "Compare the two measured amounts."),
            ("Which property matters most when choosing a window material you need to see through?", ("Transparency", "How loudly it rings", "Whether it smells sweet"), "Transparency", "Consider what light must do."),
            ("Two fabrics are tested as rain covers. What should stay the same?", ("The amount of water poured on each", "Only the fabric being tested", "The result before the test"), "The amount of water poured on each", "Change only the material you are testing."),
            ("A bridge model made of card holds 3 blocks; one made of thin paper holds 1. Which held more in this test?", ("Card", "Thin paper", "Both held the same"), "Card", "Compare the numbers of blocks."),
            ("A student wants a container for water. Which result is most useful?", ("Whether each material leaks", "The name of each material", "The day the test was planned"), "Whether each material leaks", "Think about what the container needs to do."),
            ("Which tool is best for comparing the lengths of two strips?", ("A ruler", "A thermometer", "A magnifying glass"), "A ruler", "Look for the tool with length markings."),
            ("A fabric stretches and returns to shape. Which property was observed?", ("Stretchiness", "Transparency", "Magnetism"), "Stretchiness", "Think about how the fabric changes when pulled."),
            ("A tester writes down that cloth A tore after 2 pulls and cloth B after 5. What can be compared?", ("How each cloth behaved in the test", "How each cloth absorbs a measured amount of water", "How each cloth changes color in sunlight"), "How each cloth behaved in the test", "Use the recorded numbers."),
            ("Why test two designs more than once?", ("To check if results are similar each time", "To make sure every result is exactly the same", "To avoid measuring the designs at all"), "To check if results are similar each time", "Think about checking whether a result repeats."),
            ("A student wants to improve a shade. What should they do after the first test?", ("Use the result to revise and test again", "Change the design without considering the results", "Assume the first design must work in every situation"), "Use the result to revise and test again", "How can the test result help the next design?"),
        ),
    ),
    "3": (
        "Investigating Forces", "force_investigations",
        "A force can change motion. Scientists compare measurements while keeping other conditions as similar as possible.",
        (
            ("A cart travels 2 meters after a gentle push and 4 meters after a stronger push. Which traveled farther?", ("The cart given the stronger push", "The cart given the gentler of the two pushes", "The carts traveled equally far in the two tests"), "The cart given the stronger push", "Compare the two distances."),
            ("To compare ramp surfaces, which condition should stay the same?", ("The ramp height", "The surface being tested", "The distance measured"), "The ramp height", "Change only the surface."),
            ("A cart is still while two equal opposite pushes act on it. What is the net force?", ("Zero", "A force toward the left only", "A force toward the right only"), "Zero", "The two pushes have the same size and opposite directions."),
            ("A ball moving straight at steady speed has balanced forces. What happens to its motion if the forces stay balanced?", ("It continues at the same speed and direction", "It gradually slows while continuing straight", "It maintains speed but turns to the side"), "It continues at the same speed and direction", "Think about whether an unbalanced force acts on the ball."),
            ("A magnet attracts a paper clip through a thin sheet. What does this show?", ("A magnetic force can act without direct contact", "Every metal object is a magnet", "The paper sheet has no mass"), "A magnetic force can act without direct contact", "Notice whether the objects touch."),
            ("A student rolls a toy car three times on each surface. Why repeat the trials?", ("To see how consistent the results are", "To ensure every trial produces the same result", "To change the surface during each measurement"), "To see how consistent the results are", "Compare the results from repeated tests."),
            ("A cart rolls 6, 5, and 6 tiles in three trials. Which claim fits the observations?", ("It traveled about 5 to 6 tiles", "It traveled exactly 6 tiles in every trial", "It traveled between 8 and 10 tiles each time"), "It traveled about 5 to 6 tiles", "Use the range of recorded distances."),
            ("A ball changes direction when it hits a wall. What is evidence of a force?", ("Its direction changed", "Its color stayed the same", "Its name stayed the same"), "Its direction changed", "Look for a change in how the ball moves."),
            ("Which question could be tested using a ramp and toy car?", ("How does ramp height affect travel distance?", "Does the car prefer a taller or shorter ramp?", "Does the ramp want the car to travel farther?"), "How does ramp height affect travel distance?", "Pick a measurable change."),
            ("A student measures how far a car rolls on carpet and tile. What is the changed condition?", ("The surface", "The unit of length", "The student's name"), "The surface", "What is different between the two runs?"),
        ),
    ),
    "4": (
        "Evidence of Erosion", "erosion_investigations",
        "Weathering breaks rock into smaller pieces; erosion carries those pieces. Evidence can show how flowing water changes land.",
        (
            ("After water flows over bare soil, the tray has a small channel. What is an observation?", ("A channel appeared in the soil", "The water planned the channel", "The tray was always dry"), "A channel appeared in the soil", "Choose what a scientist could see."),
            ("A grass-covered slope loses less soil than a bare slope in the same test. Which claim matches?", ("The grass-covered slope lost less soil", "The bare slope lost less soil in this test", "The two slopes lost the same amount of soil"), "The grass-covered slope lost less soil", "Use the comparison given."),
            ("Water carries sand downstream and leaves it where the water slows. What is the sand doing when it settles?", ("Being deposited", "Turning into water", "Evaporating"), "Being deposited", "Think about what happens when moving material comes to rest."),
            ("To compare two slope covers, which condition should stay the same?", ("The amount of water", "The slope cover", "The amount of soil washed away"), "The amount of water", "Keep the test fair while changing the cover."),
            ("A rock cracks after repeated freezing and thawing. Which process is shown?", ("Weathering", "Deposition", "Photosynthesis"), "Weathering", "The rock is breaking apart rather than being carried away."),
            ("A stream carries loose pebbles away. Which process is shown?", ("Erosion", "Germination", "Condensation"), "Erosion", "Focus on the movement of material."),
            ("A barrier reduces soil loss from 8 cups to 3 cups in a model. How much less soil was lost?", ("5 cups", "11 cups", "3 cups"), "5 cups", "Subtract the smaller amount from the larger amount."),
            ("Why should a team record results for each design?", ("To compare the designs using evidence", "To guarantee every result is identical", "To avoid testing"), "To compare the designs using evidence", "Records help you remember measurements."),
            ("Which result supports a claim that plants helped hold soil in place?", ("Less soil washed away from the planted slope", "The same amount washed away from each slope", "More soil washed away from the planted slope"), "Less soil washed away from the planted slope", "Look for a measured difference in soil loss."),
            ("A model stream in a tray moved sand. What is one limitation of this model?", ("A tray may not reproduce every condition of a real river", "The tray must reproduce every condition of every real river", "The tray can show no movement of material at all"), "A tray may not reproduce every condition of a real river", "Consider differences in size and conditions."),
        ),
    ),
    "5": (
        "Matter in Ecosystems", "ecosystem_matter",
        "Matter moves among air, water, organisms, and soil. Food webs and models help trace these transfers.",
        (
            ("A plant takes in carbon dioxide from the air. Where did some material used for growth come from?", ("The air", "Sunlight alone", "An empty space with no matter"), "The air", "Follow the substance entering the plant."),
            ("A rabbit eats grass. Where can some matter in the rabbit's body come from?", ("The grass it eats", "Light alone", "A shadow"), "The grass it eats", "Trace matter through feeding."),
            ("Fungi break down a fallen tree. What happens to some of the tree's matter?", ("It enters organisms and the environment", "It becomes nothing", "It stops being matter"), "It enters organisms and the environment", "Matter can move or change form."),
            ("A food web includes grass, mice, and hawks. Which arrow can represent food moving to an eater?", ("Grass to mouse", "Mouse to grass", "Hawk to grass as food"), "Grass to mouse", "Follow the direction from the food to the organism that eats it."),
            ("In a sealed container, a substance changes form. What happens to its total mass if no matter enters or leaves?", ("It remains the same", "It decreases with every change of form", "It increases with every change of form"), "It remains the same", "Account for all material inside the container."),
            ("A plant grows in soil. What measurement would help investigate growth?", ("Its mass over time", "The color of the measuring table", "The name of the container"), "Its mass over time", "Choose a measurement that can change as the plant grows."),
            ("When an animal breathes out carbon dioxide, where does that matter go?", ("Into the surrounding air", "It stops existing as soon as it leaves the body", "It stays entirely inside the animal's body"), "Into the surrounding air", "Follow the gas as it leaves the organism."),
            ("A model shows an arrow from dead leaves to decomposers. What does the arrow represent?", ("A transfer of matter", "A weather forecast", "A change in the Moon's shape"), "A transfer of matter", "Think about what the decomposers use."),
            ("Which evidence could help compare plant growth under two conditions?", ("Measurements taken at the beginning and end", "Measurements taken only before the plants begin to grow", "Predictions made before measuring either plant"), "Measurements taken at the beginning and end", "Look for records that show change."),
            ("A model leaves decomposers out of a food web. What important process may be missing?", ("The breakdown of dead organisms", "The Moon's orbit", "The freezing of water on Mars"), "The breakdown of dead organisms", "Think about what happens to leaves and organisms after they die."),
        ),
    ),
    "6": (
        "Designing Fair Investigations", "investigation_design",
        "A controlled investigation changes an independent variable, measures a dependent variable, and keeps relevant conditions consistent.",
        (
            ("Students test how light affects seedlings by changing light exposure and measuring height. What is the independent variable?", ("Light exposure", "Seedling height", "The height measurement unit"), "Light exposure", "Which factor do students deliberately change?"),
            ("Students change seedlings' light exposure and measure their height. What is the dependent variable?", ("Seedling height", "Light exposure", "The students' names"), "Seedling height", "Which result is measured?"),
            ("To test light exposure, why use the same type of seed in each group?", ("To reduce another possible cause of differences", "To ensure every seed grows identically", "To change two variables at once"), "To reduce another possible cause of differences", "Consider what could affect growth besides light."),
            ("What is a control group useful for?", ("Providing a comparison for the tested condition", "Proving a prediction without collecting any observations", "Changing multiple conditions in the treatment group"), "Providing a comparison for the tested condition", "Think about what helps interpret a treatment's result."),
            ("A class measures plant heights of 8, 9, and 10 cm. What is the mean height?", ("9 cm", "8 cm", "27 cm"), "9 cm", "Add the values and divide by the number of measurements."),
            ("One trial gives a very different result from the others. What should scientists do first?", ("Check the measurement and repeat when possible", "Remove the different result before examining it", "Change the original measurement to match the others"), "Check the measurement and repeat when possible", "Consider possible measurement errors without hiding observations."),
            ("A graph shows temperature rising over ten minutes. Which statement is an observation?", ("The recorded temperature increased", "The thermometer wanted to be warm", "The result proves every substance heats identically"), "The recorded temperature increased", "Separate the measured pattern from a claim beyond the data."),
            ("Why include units with measurements?", ("They show the scale and quantity measured", "They make every measurement exact", "They replace the need to record numbers"), "They show the scale and quantity measured", "Compare what 5 centimeters and 5 meters mean."),
            ("Two designs are tested with the same load. Design A supports 4 kg; B supports 6 kg. Which claim is supported?", ("B supported more in this test", "B is best for every possible purpose", "A cannot support any load"), "B supported more in this test", "Limit the claim to the evidence provided."),
            ("Which question is testable in a classroom investigation?", ("How does water temperature affect dissolving time?", "Does the water prefer a faster or slower dissolving time?", "Does the solution feel happier at a higher temperature?"), "How does water temperature affect dissolving time?", "Look for variables that can be changed and measured."),
        ),
    ),
}


def build_lesson(grade: str) -> Lesson:
    title, skill, teaching, items = _LESSONS[grade]
    return Lesson(title, skill, teaching, tuple(
        Question(skill, prompt, choices, answer, hint,
                 legacy_identity=_LEGACY_IDENTITIES.get((grade, prompt)))
        for prompt, choices, answer, hint in items
    ))
