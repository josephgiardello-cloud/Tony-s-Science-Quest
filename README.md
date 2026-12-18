# Tony's Science Special 🧪🌱🐾

A K-6 science question adventure with K-8 investigation pilots, built with Python and Pygame. It uses the
same 1920×1080 adventure presentation, companion characters, story-flow,
Academy teaching, hints, stars, keyboard controls, and local progress patterns
as Tony's Math Adventure and Tony's Reading Game.

## Features

- **K-6 Starter Curriculum**: introductory science questions, with some
  topics tagged to related NGSS identifiers. This is not complete or
  validated NGSS coverage; many standards and science practices are missing.
- **Two Game Modes**: Story Mode (help Tony restore each world's discovery beacon)
  and Academy Mode (learn together then practice)
- **Progress Tracking**: Learners earn stars and track completed questions
- **Science-specific practice targets**: All 866 questions are individually mapped
  to 334 primary science concepts or practices, shared across lessons and grades.
  A target is met when at least four of the latest five distinct questions
  for that skill were answered correctly. Hinted answers count equally;
  hint use is saved separately for possible future weighting. Academy teaching
  is not counted as hint use. This remains a practice indicator, not independent
  mastery; older broad-label history is preserved without counting toward the new targets.
- **Answer order**: Choices are shuffled independently for each question.
  Positions are not predetermined, although short random runs can repeat.
- **Accessibility**: Designed for all learners with hints, voice support, and clear feedback
- **Adventure buddy**: Click your companion or press C for encouragement.
  Consecutive correct answers earn a visual streak; misses never end the adventure.
- **Interactive investigations**: Predict, choose controls, manipulate a variable,
  observe a simulation, measure, record trials, build an arrow model, and select
  evidence for a conclusion. These are guided investigations, not independent assessments.
- **Shade Shelter (K-2 showcase)**: A full-screen animated play scene with Pip,
  a movable canopy, a draggable thermometer, photo evidence, and picture-story
  building instead of the nine-step investigation form.
- **Concept evidence**: Investigation evidence uses stable science concept and
  practice IDs across lessons and grades, separate from quiz practice and
  independent assessment.

## Installation

```bash
pip install pygame
```

## Running the Game

```bash
python science_adventure.py
```

Or run directly:

```bash
python game_ui.py
```

## Project Structure

```
tony-science-special/
├── curriculum/           # Science content for each grade level
│   ├── __init__.py       # Dataclasses and world loading
│   ├── concept_map.py    # Explicit primary target assignments for every question
│   ├── kindergarten.py   # K science topics
│   ├── grade1.py         # Grade 1 science topics
│   ├── grade2.py         # Grade 2 science topics
│   ├── grade3.py         # Grade 3 science topics
│   ├── grade4.py         # Grade 4 science topics
│   ├── grade5.py         # Grade 5 science topics
│   └── grade6.py         # Grade 6 science topics
├── assets/               # Game assets (backgrounds, characters, fonts)
│   └── backgrounds/      # Background images and effects
├── learning.py           # Progress tracking module
├── inquiry.py            # Reusable investigation engine and three simulations
├── shade_shelter.py      # Hands-on K-2 shelter scene and direct manipulation
├── science_skills.py     # Science concept/practice taxonomy and starter prerequisites
├── science_adventure.py  # Main game engine
├── game_ui.py            # UI layer (Pygame rendering)
└── README.md             # This file
```

## Curriculum Topics by Grade

### Kindergarten (K)
- Plant life cycles, animal babies, weather types, five senses, states of matter, light sources, sound waves

### Grade 1
- Mass and weight, states of matter, plant parts, animal groups, seasons, rocks, water cycle, push and pull

### Grade 2
- Properties of matter, mixtures, plant life cycles, animal habitats, clouds and rain, soil and erosion, friction, heat and temperature

### Grade 3
- Physical and chemical changes, photosynthesis, animal adaptations, temperature and climate, layers of the Earth, balanced and unbalanced forces, types of energy, food chains

### Grade 4
- Atoms and molecules, plant reproduction, animal life cycles, water cycle stages, weathering and erosion, simple machines, electrical circuits, biomes

### Grade 5
- Solutions, plant adaptations, animal migration, the atmosphere, plate tectonics, Newton's first law, renewable and non-renewable energy, ecosystem interactions

### Grade 6
- Phase changes, transpiration in plants, animal and plant cells, climate change, volcanic eruptions, gravity, conservation of energy, food webs

### Grades 7 and 8 (investigation pilots only)
- Separate grade entry points currently share the cooling investigation with
  Grade 6. These are not distinct, complete Grade 7/8 curricula. Their eventual
  progression will be our instructional sequence within the shared NGSS 6-8 band,
  not an official NGSS assignment of expectations to individual grades.

## How to Play

1. **Story Mode**: Choose a grade and help Tony restore its discovery beacon.
   Start with a guided investigation, then continue directly to the questions.
   Each K-6 adventure draws ten distinct questions from a randomized mix of lessons;
   lessons are sampled evenly before any lesson is repeated. Within a selected
   lesson, missed questions are preferred, then unanswered ones, then review.
   Correct answers to five distinct questions advance the mission through three
   chapters. Mission progress is saved separately for each grade, across visits.
2. **Academy Mode**: Select a lesson, learn concepts together, then practice.
   Click a mode or press Tab to switch modes on the grade screen.
3. In Academy, use the mouse or Page Up/Page Down to browse lesson and question pages.
   Press 1–8 to choose a lesson on the current page; Enter opens the first.
   Enter starts practice from the question list.
4. Correctly answered questions are grey with a Completed label in the
   question list and grey numbered markers in an activity. Missed questions
   remain uncompleted and are prioritized in a later session. Completed
   lessons remain available for review.
5. Press 1–3 to answer, or use the up/down arrows and Enter to choose.
   Press H for a hint, C for encouragement, R to read the question on Windows, F11 for fullscreen,
   and Esc to go back. After a miss, the answer and hint appear before continuing;
   the question remains eligible for a later retry.

## Interactive investigations: first milestone

The three reusable investigations are sunlight/shade (K-2), ramp height and
stopping distance (3-5), and insulation/cooling (6-8). Grade 7/8 pilots finish
after the investigation; K-6 stories continue to the existing mixed quiz.
Academy lesson practice remains unchanged. Grade 7/8 Academy entries also open
the investigation pilot because they do not have question banks yet.

### Shade Shelter: hands-on K-2 story mission

Choose Story Adventure and Kindergarten, Grade 1, or Grade 2. Help Pip choose a
shadier resting spot by testing a model tile, not the creature's body temperature.
This is the first playable visual showcase; the other investigations and the
existing question adventures have not been converted to this interaction style.

- Make a prediction with the warmer/cooler/same pictures. Predictions are not graded.
- Drag the striped canopy by its roof or handle, then tap the sun clock.
  The roof snaps to full shade, partial sun, or full sun. Time, starting
  temperature, and the same model tile stay fixed.
- Watch the short trial, then tap the light, shadow, or tile picture to choose
  an observation. Bring the thermometer to the glowing tile, or tap it to place
  it. The tool reads with the learner: these measurements are explicitly saved
  as assisted, not independently read.
- Tap the camera to keep a photo. Try a different roof position and collect
  another photo. Photos contain the trial setting and temperature, not camera
  captures or personal images.
- Use the clues button, then drag or tap pictures to build the sunny tile's
  cause-and-effect story. Select two photos with different settings, and move
  Pip to the tested spot that warmed less; tapping that spot also works.
  A wrong choice invites comparison rather than ending the mission.

Keyboard alternatives are available throughout. F1 or **Keys** shows help for the
current interaction. Use 1-3 for prediction, observation, and model pieces;
Left/Right to move the roof; Enter to test, place the tool, or keep a photo;
M to use the clues; and R to rebuild a model. During the final comparison,
Left/Right focuses photos, Space selects them, and 1/2 chooses the tested home.
Enter continues the story after completion. Escape returns to grades.

Pip reacts to clicks; foliage, butterflies, sunlight, and the character animate.
Recorded photos fly into the pocket. There are no reflex scores or deadlines.
The existing investigation engine still validates comparisons, model order, and
the evidence-based conclusion, and saves the completed journal in the existing
format. Observation notes are selected, not automatically scientifically graded.
Leaving early still restarts the investigation. Temperatures are explicitly
illustrative model values, not real measurements or animal-safety guidance.

### Ramp and cooling investigations (Grades 3-8)

1. Make a prediction. A prediction that changes after testing is not penalized.
2. Click settings, or press 1-3 to cycle them. Left/Right changes the test
   variable. After the first recorded trial, other controls are locked.
3. Run a trial (Enter), type an observation or select a note, then read the
   on-screen instrument. Type its numeric reading; units are provided.
   H or the reading-help button records assisted instrument use.
4. Record the trial (Enter), change the test variable, and repeat. The journal
   accepts up to six trials. At least two different test settings are required.
5. Compare results (M), construct a cause-and-effect arrow model, and check it
   (Enter). Rebuild with R if needed.
6. Select two journal rows as evidence, then choose a supported conclusion.
   Keyboard controls are Up/Down to focus a row, Space to select it, and 1-3
   for the displayed claims. Model parts also support 1-3.

Completed investigations save their prediction, variable settings, observations,
measurements, constructed model, cited trial rows, conclusion, reading support,
revisions, and completion time. Unfinished investigations restart when exited;
they are not currently resumable. Observations are learner notes, not
automatically validated scientific statements. All three simulations are
illustrative, deterministic models, not calibrated predictions of real objects.
The ramp model neglects ramp losses; cooling assumes a constant 20 C room;
sunlight warming uses a simple proportional model.

The starter taxonomy includes concept/practice IDs, prerequisites, and selected
**related** standards references, not verified performance-expectation coverage.
Repeated guided work is recorded as separate occasions but never counted as
independent mastery. Old quiz attempts stay in their existing practice groups:
there is no speculative migration of broad historical skill labels into
specific science concepts.

## Question-by-question science targets

The explicit assignments in `curriculum/concept_map.py` map each question to what
its response actually assesses, not every topic mentioned in its scenario.
For example, root anchorage and root water uptake are separate concepts;
subtracting plant counts assesses a data skill, and identifying the changed
setting assesses experimental planning rather than plant growth.

After an answer, the activity header names the assessed target; it does not
reveal that principle before the learner answers. New quiz attempts use
`concept:<stable science ID>` keys across lessons and grades; question completion,
retry eligibility, stars, story progress, and investigation journals are unchanged.
All 866 existing saved question identities are preserved. An ordered identity
check rejects bank edits that would silently shift the positional assignment
table. Adding, replacing, or reordering questions requires reviewing the mapping
before updating that check.

Historical attempt lists remain intact under their original keys. Because those
lists have no timestamps or global ordering, combining old buckets could invent
the latest-five window. Consequently, new target counters start separately;
old completions remain visible but are not converted into concept proficiency.
Mapped saves with unknown or incorrectly assigned items disable saving rather
than silently crediting another target. Retired incorrect answers are preserved
outside current practice windows.

Of the 334 primary targets, **290 have fewer than five distinct items across the
entire bank**; grade-appropriate independent assessment availability is narrower
still. These are content gaps, not reasons to combine unrelated concepts.
Assignments are author-reviewed, not educator-validated or verified NGSS coverage.
The taxonomy currently includes only starter prerequisite links, not a complete
prerequisite graph.

**Still pending:** adaptive selection,
misconception categories, difficulty calibration, independent assessment,
delayed retention, remediation pathways, and a source-verified K-8 coverage
framework. No question-count expansion or full NGSS coverage is claimed by this
milestone.

The agreed future checkpoint policy is five unhinted questions with at least
four correct, followed by a seven-day retention check with different items.
Due checks will be woven into the story with an option to skip. These checks
are not implemented yet; the current hinted-practice indicator is separate.

The question list shows correct answers and the number of distinct questions
in the recent skill-practice window. This is a practice indicator, not
validated mastery. Some existing skills have fewer than five questions and
cannot yet reach the target. Older saves have no recorded attempt history,
so their completed questions are preserved but do not imply a practice target.

The current question bank has K: 128, grade 1: 118, grade 2: 118, grade 3: 123,
grade 4: 123, grade 5: 123, and grade 6: 133 questions. These are below the
requested goal of 300 per grade and have not received comprehensive educator
review. Some older distractors and hints still need improvement. Correcting a
previously wrong answer changes that question's identity, so its earlier
completion does not count for the corrected question.

The wording pass uses more concrete K-2 questions, choices, and hints, explains
science vocabulary in context, and simplifies selected dense Grade 4 and 6
questions. Wording-only revisions preserve existing question progress; this
is not a comprehensive educator-validated reading-level review.

## Standards limitations

The [Common Core](https://www.thecorestandards.org/ELA-Literacy/) includes
literacy skills for science, but does not define a science-content curriculum.
The [NGSS](https://www.nextgenscience.org/search-standards) describe science
and engineering performance expectations; their middle-school standards are a
grades 6–8 band, not a prescribed Grade 6 sequence. This game contains only a
starter selection, and multiple-choice questions alone do not establish
mastery of NGSS investigations, modeling, or engineering practices. Educator
review and a complete standards-by-standards curriculum are still needed.

Examples of sources consulted for corrections include the [USGS water-cycle
explanation](https://www.usgs.gov/water-science-school/science/condensation-and-water-cycle),
[Newton's first law](https://www.khanacademy.org/science/physics/forces-newtons-laws/newtons-laws-of-motion/v/newton-s-1st-law-of-motion),
[plate-boundary volcanism](https://geo.libretexts.org/Courses/Sierra_College/Physical_Geology_(Sierra_College_Edition)/08%3A_Volcanism/8.05%3A_Plate_Tectonics_and_Volcanism),
[bird migration](https://www.allaboutbirds.org/news/the-basics-how-why-and-where-of-bird-migration/),
[wave energy](https://openstax.org/books/university-physics-volume-1/pages/16-4-energy-and-power-of-a-wave),
and [temperature and thermal energy](https://openstax.org/books/physics/pages/11-1-temperature-and-thermal-energy).

## License

This project is open source and available for educational use.
