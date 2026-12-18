# Tony's Science Special 🧪🌱🐾

A K-6 educational science adventure built with Python and Pygame. It uses the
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
- **Practice targets**: Each lesson groups practice by its question skill.
  A target is met when at least four of the latest five distinct questions
  for that skill were answered correctly. Hinted answers count equally;
  hint use is saved separately for possible future weighting. Academy teaching
  is not counted as hint use.
- **Answer order**: Choices are shuffled independently for each question.
  Positions are not predetermined, although short random runs can repeat.
- **Accessibility**: Designed for all learners with hints, voice support, and clear feedback
- **Adventure buddy**: Click your companion or press C for encouragement.
  Consecutive correct answers earn a visual streak; misses never end the adventure.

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

## How to Play

1. **Story Mode**: Choose a grade and help Tony restore its discovery beacon.
   Each adventure draws ten distinct questions from a randomized mix of lessons;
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
