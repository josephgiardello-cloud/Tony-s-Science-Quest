"""Original investigation and evidence questions for each grade."""
from . import Lesson, Question


_LESSONS = {
    "K": (
        "Pushes and Pulls", "push_pull_investigations",
        "A push or pull can change an object's motion. Compare what happens in a test.",
        (
            ("A toy car is still. A child pushes it and it rolls. What changed?", ("The car started moving", "The car changed color", "The car changed size"), "The car started moving", "Compare what the car did before and after the push."),
            ("A child pulls a wagon by its handle. Which way does the wagon move?", ("Toward the child", "Away from the child", "Straight up into the air"), "Toward the child", "Picture the wagon following the handle."),
            ("A ball is rolling toward a wall. It hits the wall and rolls back. What changed?", ("Its direction", "Its color", "Its shape"), "Its direction", "Compare its path before and after it hit the wall."),
            ("A child wants to make a swing move. What could the child do?", ("Give it a push", "Look at its color", "Listen to the wind"), "Give it a push", "Consider an action that can change motion."),
            ("Two identical cars are pushed along the same smooth floor. One rolls farther. What can be compared?", ("How far the cars rolled", "The cars' colors", "The cars' starting sizes"), "How far the cars rolled", "Use the observation in the question."),
            ("A child catches a rolling ball. What happened to the ball?", ("It stopped moving", "It started rolling faster", "It grew larger"), "It stopped moving", "Think about the ball after it is caught."),
            ("A box slides toward a child holding a rope attached to it. What action could move the box that way?", ("Pulling the rope", "Pushing the box away", "Leaving the rope loose"), "Pulling the rope", "Think about how the rope is used."),
            ("A class wants to see whether a ramp makes a toy car move. What should they do?", ("Place the car on the ramp and observe", "Draw the ramp without using the car", "Ask what color the ramp is"), "Place the car on the ramp and observe", "Choose a way to gather observations."),
            ("A ball rolls left after a child touches it. What could the child have done?", ("Pushed it toward the left", "Pushed it toward the right while it was still", "Changed the ball's color"), "Pushed it toward the left", "Compare the direction of the action with the motion."),
            ("A cart rolls across a floor and slows. What could help it move again?", ("Another push", "A change in its color", "A change in its label"), "Another push", "Think about a force acting on the cart."),
        ),
    ),
    "1": (
        "Light and Materials", "light_materials",
        "Some materials let light pass through; other materials block some or most light.",
        (
            ("A flashlight shines through clear plastic onto a wall. What reaches the wall?", ("Some light", "Only the plastic's weight", "Only sound"), "Some light", "Think about what can pass through the material."),
            ("Which material is best for making a window you can see through clearly?", ("Clear glass", "Thick cardboard", "Solid wood"), "Clear glass", "Compare how the materials let light pass."),
            ("A student puts cardboard between a lamp and a wall. What may appear on the wall?", ("A shadow", "A second lamp", "A hole in the wall"), "A shadow", "Consider what happens where the light is blocked."),
            ("A student tests paper and clear plastic in front of the same flashlight. What should stay the same?", ("The flashlight and its distance", "The material being tested", "The amount of light reaching the wall"), "The flashlight and its distance", "Change only the material you are testing."),
            ("A red transparent sheet is placed over a flashlight. What can students observe on a white wall?", ("Light that looks red", "A completely dark room in every case", "A wall that has turned to metal"), "Light that looks red", "Think about how the sheet changes the light passing through."),
            ("A book blocks a lamp. Moving the book changes the shadow. What did the student change?", ("The book's position", "The material of the wall", "The color of the lamp cord"), "The book's position", "Look for the action described."),
            ("A room is dark and a flashlight is off. Why is it hard to see a toy?", ("Little light reaches the toy and the eyes", "Light travels from the eyes to the toy", "The toy absorbs all the air in the room"), "Little light reaches the toy and the eyes", "Think about what vision needs."),
            ("Which test compares how much light two materials let through?", ("Shine the same lamp through each and compare", "Feel each material without using a lamp", "Measure only the width of the lamp"), "Shine the same lamp through each and compare", "The test needs a light source and both materials."),
            ("A student sees the outline of a hand on a wall when a lamp shines behind it. Why?", ("The hand blocks some light", "The hand makes its own light", "The wall moves away"), "The hand blocks some light", "Trace the light from the lamp."),
            ("Two samples look different. Sample A lets most light through; sample B lets little through. Which makes a clearer window?", ("Sample A", "Sample B", "Both must be equally clear"), "Sample A", "Use the observations rather than the samples' names."),
        ),
    ),
    "2": (
        "Heating and Cooling Materials", "heating_cooling",
        "Heating or cooling can change materials. Some changes can be reversed; others are difficult to reverse.",
        (
            ("An ice cube melts in a cup. What does the solid ice become?", ("Liquid water", "Water vapor only", "A different kind of matter"), "Liquid water", "Think about what collects in the cup."),
            ("Water freezes in a tray. Which change could return it to liquid water?", ("Warm the ice until it melts", "Cool the ice until it hardens", "Crush the ice into small pieces"), "Warm the ice until it melts", "Consider the opposite temperature change."),
            ("A student melts ice and then freezes the water. What did the student show?", ("That this change can be reversed", "That water has disappeared", "That ice was never water"), "That this change can be reversed", "Compare the material at the start and end."),
            ("Bread is toasted until it browns. Which statement fits?", ("It is difficult to turn the toast back into fresh bread", "Cooling it makes fresh bread again", "It becomes liquid water"), "It is difficult to turn the toast back into fresh bread", "Consider whether cooling restores the original material."),
            ("A class tests which container keeps ice solid longer. What should be the same?", ("The starting size of the ice pieces", "The container material being tested", "The time each ice piece takes to melt"), "The starting size of the ice pieces", "Change only the container you are testing."),
            ("A chocolate piece softens when warmed and hardens again when cooled. What happened?", ("Its form changed with temperature", "It turned into a different material", "It remained equally hard throughout"), "Its form changed with temperature", "Compare the material at both temperatures."),
            ("Which tool helps students compare water temperatures?", ("A thermometer", "A ruler", "A hand lens"), "A thermometer", "Choose a tool designed for warmth measurements."),
            ("A class records that ice melted in 5 minutes in one place and 9 minutes in another. Where did it melt faster?", ("The 5-minute place", "The 9-minute place", "Both took the same time"), "The 5-minute place", "A shorter time means the change happened faster."),
            ("Which change is caused by cooling?", ("Liquid water becoming ice", "Ice becoming liquid water", "Liquid water becoming water vapor"), "Liquid water becoming ice", "Think about what happens in a freezer."),
            ("A student wants to know whether a material melts when warmed. Which observation is useful?", ("Whether it changes from solid to liquid", "The name written on its container", "The color of the student's shoes"), "Whether it changes from solid to liquid", "Watch the material itself."),
        ),
    ),
    "3": (
        "Fossils and Changing Habitats", "fossils_habitats",
        "Fossils provide evidence about past organisms and environments. Habitats can change over time.",
        (
            ("A shell fossil is found in a rock layer far inland. What might it suggest?", ("The area once had water suitable for that organism", "The area has always been dry land", "The organism lived only in dry soil"), "The area once had water suitable for that organism", "Consider where the organism lived."),
            ("Scientists find leaf fossils in rock. What can the fossils provide evidence about?", ("Plants that lived in the past", "Tomorrow's temperature", "The name of a nearby town"), "Plants that lived in the past", "Think about what the preserved shapes came from."),
            ("Two fossils have similar limb shapes. What can scientists compare?", ("Their preserved structures", "The animals' favorite foods", "The animals' exact sounds"), "Their preserved structures", "Use features that can be observed."),
            ("A pond dries during a long drought. What may happen to organisms that need that pond?", ("Some may move or die", "All will automatically adapt immediately", "None will need water anymore"), "Some may move or die", "Consider what happens when a needed resource is missing."),
            ("A fossil is a footprint left in ancient mud. What can it be evidence of?", ("An organism's movement", "The organism's exact color", "The organism's favorite place"), "An organism's movement", "Think about how a track forms."),
            ("A fossil of an ocean organism is found in a rock layer. Which further evidence would strengthen a claim that the area was once underwater?", ("Other marine fossils in the same layer", "A modern street sign nearby", "The color of a scientist's notebook"), "Other marine fossils in the same layer", "Look for independent evidence from the rock."),
            ("A habitat becomes colder over many years. Which organisms may be more likely to survive there?", ("Those with traits suited to the new conditions", "Every individual equally, regardless of traits", "Only organisms that do not need resources"), "Those with traits suited to the new conditions", "Think about how traits relate to the environment."),
            ("A scientist draws a fossil and notes the rock layer where it was found. Why record the layer?", ("The location helps interpret the fossil", "The layer determines the fossil's nickname", "A drawing makes other evidence unnecessary"), "The location helps interpret the fossil", "Think about the fossil's surroundings."),
            ("One rock sample contains several kinds of fossil shells. What does it show?", ("Several kinds of organisms are represented", "All the organisms lived at exactly the same moment", "Every kind of organism from that time is represented"), "Several kinds of organisms are represented", "Limit the claim to what the sample shows."),
            ("A new road divides an animal habitat. What question could scientists investigate?", ("How does the road affect animal movement?", "What is the road's favorite animal?", "Does the road remember the forest?"), "How does the road affect animal movement?", "Choose something that can be observed."),
        ),
    ),
    "4": (
        "Waves and Signals", "waves_signals",
        "Waves can transfer energy. Patterns of signals can communicate information.",
        (
            ("A student moves one end of a rope up and down and a wave travels along it. What travels along the rope?", ("A disturbance", "The whole rope from one end to the other", "A piece of the student's hand"), "A disturbance", "Watch the shape move, then watch a marked point on the rope."),
            ("A floating cork bobs as a water wave passes. What does this show?", ("The wave can transfer energy to the cork", "The cork must travel across the entire pond", "The water has become solid"), "The wave can transfer energy to the cork", "Look for an effect on the cork."),
            ("Two students use short and long flashes to send a message. What carries the information?", ("The pattern of flashes", "The color of the table", "The weight of the battery"), "The pattern of flashes", "Compare the signals in time."),
            ("A class wants to compare two rope waves. What features can it observe?", ("Their amplitude and wavelength", "Only the rope's label", "Only the color of the floor"), "Their amplitude and wavelength", "Choose features of the wave pattern."),
            ("A signal code uses one flash for A and two flashes for B. Which signal sends B?", ("Two flashes", "One flash", "No flashes"), "Two flashes", "Use the agreed code."),
            ("A drum is struck and a listener hears it across a room. What transfers the sound?", ("Vibrations traveling through the air", "Light traveling through the air", "Air traveling all the way from the drum to the listener"), "Vibrations traveling through the air", "Consider what lies between drum and listener."),
            ("Two waves of the same type and frequency travel in the same medium. One has a larger amplitude. What does this generally indicate?", ("More energy", "Less energy", "No energy"), "More energy", "Compare the size of the disturbances."),
            ("A student sends a repeated light signal across a room. What can improve communication?", ("Agreeing on the meaning of the pattern", "Changing the code without telling the receiver", "Blocking the light with a book"), "Agreeing on the meaning of the pattern", "Consider what the receiver needs to interpret it."),
            ("A student marks a point on a rope while a wave passes. The point moves up and down. What can be observed?", ("The point moves as the wave passes", "The point must travel to the other end", "The rope changes into water"), "The point moves as the wave passes", "Use the movement stated in the question."),
            ("Why send a test message before using a new code?", ("To check whether the receiver interprets it correctly", "To guarantee there can never be an error", "To avoid deciding what signals mean"), "To check whether the receiver interprets it correctly", "Think about checking the communication system."),
        ),
    ),
    "5": (
        "Water and Human Decisions", "water_decisions",
        "Freshwater is unevenly distributed. Communities can use evidence to make decisions about water.",
        (
            ("A class compares two plans to reduce water use. Which evidence is most useful?", ("Water used before and after each plan", "The colors of the plan posters", "The length of each plan's title"), "Water used before and after each plan", "Look for measurements connected to the goal."),
            ("A leaking tap is repaired. Which result would help show whether the repair saved water?", ("The amount of water used after the repair", "The age of the building's sign", "The color of the sink"), "The amount of water used after the repair", "Compare water use under similar conditions."),
            ("Rainwater runs from a paved lot into a stream. What might it carry?", ("Loose litter and soil", "Only sunlight", "The stream's name"), "Loose litter and soil", "Think about materials lying in its path."),
            ("A model represents all Earth's water with 100 equal drops. If 97 represent salt water, how many represent the rest?", ("3", "97", "100"), "3", "Subtract the represented salt water from the total."),
            ("Why does a model using 100 drops not show exactly where all water is stored?", ("It simplifies the actual distribution", "It contains every reservoir at full scale", "It makes all salt water fresh"), "It simplifies the actual distribution", "Compare the model with the real Earth."),
            ("A wetland stores water after heavy rain. How might it affect nearby runoff?", ("It can slow some water moving downstream", "It makes all runoff move downstream faster", "It immediately transfers all water into the air"), "It can slow some water moving downstream", "Consider what temporary storage can do."),
            ("A stream has more sediment after bare soil is exposed. Which plan could be investigated?", ("Planting vegetation near the exposed soil", "Removing all the soil's vegetation", "Changing the stream's name"), "Planting vegetation near the exposed soil", "Think about ways to reduce soil movement."),
            ("Two neighborhoods use different amounts of water. What information helps compare use fairly?", ("Water used per person over the same period", "Total use without knowing population or time", "The names of the neighborhoods"), "Water used per person over the same period", "Consider both population size and time."),
            ("A class claims a filter improved cloudy water. What should it compare?", ("The water before and after filtering", "Two empty cups only", "The students' favorite colors"), "The water before and after filtering", "Look for observations of the water itself."),
            ("A filter makes water look clear. What can be concluded from appearance alone?", ("It may contain fewer visible particles", "It is definitely safe to drink", "It contains no dissolved substances"), "It may contain fewer visible particles", "Consider what can and cannot be seen."),
        ),
    ),
    "6": (
        "Evidence of Moving Plates", "plate_evidence",
        "Patterns of earthquakes, volcanoes, fossils, and rocks provide evidence about moving tectonic plates.",
        (
            ("Earthquakes occur in narrow belts on a map. What might the pattern help identify?", ("Plate boundaries", "The locations of all rivers", "The daily positions of clouds"), "Plate boundaries", "Compare the earthquake locations with a plate map."),
            ("Similar fossils are found on continents now separated by an ocean. What might this evidence support?", ("The continents may once have been connected", "The continents have never moved", "The fossils formed from ocean water alone"), "The continents may once have been connected", "Consider where the organisms could have lived."),
            ("At a divergent boundary, plates move apart. What can form as the crust stretches?", ("A rift valley", "A collision mountain range only", "A subduction trench only"), "A rift valley", "Think about the effect of pulling crust apart."),
            ("At a subduction zone, one plate sinks beneath another. Which feature can form nearby?", ("A deep ocean trench", "A spreading center only", "A permanent gap with no rock"), "A deep ocean trench", "Consider the bending of the descending plate."),
            ("Scientists compare matching rock layers on two continents. Why might that help reconstruct the past?", ("The layers may have formed together before separation", "Rock layers cannot change after forming", "Every rock layer has the same age"), "The layers may have formed together before separation", "Consider the location and age of the layers."),
            ("An earthquake occurs away from a mapped boundary. What does this show?", ("Some earthquakes occur within plates", "All earthquakes occur at boundaries", "Plates cannot move relative to one another"), "Some earthquakes occur within plates", "Keep the claim within the observation."),
            ("A model of plate motion uses flat pieces of foam. What is one limitation?", ("Foam does not reproduce every property of Earth's plates", "A model cannot show any motion", "Earth's plates are made of foam"), "Foam does not reproduce every property of Earth's plates", "Compare the model material with actual rock."),
            ("A student says volcanoes occur only at divergent boundaries. What evidence could challenge that claim?", ("Volcanoes observed at a subduction zone", "One photograph of a divergent boundary", "A map showing no volcanoes"), "Volcanoes observed at a subduction zone", "Look for a counterexample to the word 'only.'"),
            ("GPS measurements show two points on different plates moving farther apart each year. What do the measurements support?", ("The points are separating", "The points never change position", "The plates have stopped moving"), "The points are separating", "Use the measured change in distance."),
            ("Why compare several kinds of evidence for plate motion?", ("Different observations can support or challenge a model", "One observation makes all others unnecessary", "More evidence guarantees a model is perfect"), "Different observations can support or challenge a model", "Consider how independent observations can be checked."),
        ),
    ),
}


def build_lesson(grade: str) -> Lesson:
    title, skill, teaching, items = _LESSONS[grade]
    return Lesson(title, skill, teaching, tuple(
        Question(skill, prompt, choices, answer, hint)
        for prompt, choices, answer, hint in items
    ))
