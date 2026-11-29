# Mahjong Helper

An independent tool for analysing Riichi Mahjong hands, probabilities, and tile efficiency.

Mahjong Helper aims to help players make better decisions by analysing their current hand, identifying potential Yaku routes, calculating Shanten and Ukeire, and eventually comparing different strategies using probability calculations and AI.

**Project status:** In development.

## Current Features

The core Mahjong analysis engine is under development, with the following functionality implemented:

### Core Mahjong System
- 34-tile Mahjong system, including Red Fives.
- Hand representation and tile management.
- Meld representation and validation (Chi, Pon and Kan).
- Hand structure analysis and decomposition.

### Shanten Calculator
- Standard Shanten calculation using recursive hand grouping.
- Chiitoitsu (Seven Pairs) Shanten.
- Kokushi Musou (Thirteen Orphans) Shanten.
- Calculation of minimum Shanten across different hand types.
- Tests for complete hands, Tenpai and one-Shanten hands.

### Tile Availability and Ukeire
- Identify tiles that improve a hand.
- Calculate remaining copies of each tile.
- Calculate total Ukeire.
- Identify winning tiles and waits.
- Account for visible tiles and declared melds.

### Yaku Detection
- Detection of regular Yaku.
- Detection of all 12 base Yakuman.
- Consideration of open and closed hands.
- Support for Ron, Tsumo and situational Yaku conditions.

### Hand Efficiency Analysis
- Calculate current hand Shanten.
- Analyse hand flexibility.
- Identify useful tiles and possible improvements.
- Compare possible discards.
- Recommend the most efficient discards.

### Yaku and Hand Strategy Analysis
- Analyse potential Yaku routes.
- Calculate route-specific Shanten estimates.
- Support analysis across eight implementation batches covering regular Yaku, special hands and Yakuman routes.

### Probability Calculator
- Initial probability calculation module.
- Calculate remaining tile counts using concealed tiles, declared melds and visible tiles.
- Calculate the probability of drawing a specific tile.
- Calculate the probability of drawing one or more useful tiles within a specified number of draws.

*Probability functionality is still being developed and tested.*

---

## Planned Features

### 1. Yaku and Hand Strategy Analysis
- Compare potential Yaku and hand strategies.
- Refine Shanten calculations for individual strategies.
- Compare Ukeire between different routes.
- Estimate the probability of completing different Yaku.
- Estimate potential hand value and completion time.
- Balance tile efficiency against potential hand value.
- Recommend promising strategies.

### 2. Hand Efficiency Analysis
- Improve hand flexibility analysis.
- Evaluate different hand configurations.
- Compare potential improvements and discard choices.
- Refine recommendations using Yaku potential and hand value.

### 3. Probability Calculator
- Calculate the probability of drawing specific tiles.
- Estimate the probability of reaching Tenpai within a given number of turns.
- Estimate the probability of completing a particular Yaku.
- Calculate the probability of completing a hand based on remaining tiles.
- Simulate possible draws and hand outcomes.

### 4. AI Strategy Comparison
- Compare aggressive, defensive, tile-efficient and high-value strategies.
- Evaluate decisions based on hand progression, potential value and tile availability.
- Optimise strategy weights using simulated Mahjong scenarios.
- Compare AI performance against baseline strategies.
- Train and evaluate AI models using PyTorch.

### 5. Computer Vision and Game Recognition
- Capture the Mahjong game window using MSS.
- Process screenshots using OpenCV.
- Detect and crop individual tiles.
- Create a dataset of Mahjong tile images.
- Train a PyTorch neural network to recognise tiles.
- Recognise all 34 tile types and Red Fives.
- Detect opponent discards and declared melds.
- Track visible tiles during a game.

### 6. PySide6 Desktop GUI
- Create a desktop application.
- Implement an interactive tile selector.
- Allow users to edit their hand and declared melds.
- Add seat wind and round wind selection.
- Display analysis results, recommendations and probabilities.
- Connect the GUI to the analysis engine.
- Support keyboard input for quicker hand entry.
- Eventually integrate live game recognition.

### 7. Trainer Mode
- Generate random Mahjong hands.
- Ask users to choose the best discard or hand strategy.
- Evaluate the user's decision.
- Explain the recommended move.
- Track accuracy and improvement.
- Introduce different difficulty levels.

---

## Project Checkpoints

### 1. Core Mahjong System
- [x] Mahjong tile system (34 tiles, Red Fives)
- [x] Hand representation and tile management
- [x] Meld representation (Chi, Pon, Kan)
- [x] Meld combination validation
- [x] Hand structure analysis and decomposition
- [ ] Complete hand validation
- [ ] Distinguish different Kan types
- [ ] Identify all possible concealed melds

### 2. Mahjong Analysis Engine

#### Shanten Calculator
- [x] Standard Shanten calculation
- [x] Recursive hand grouping
- [x] Complete hand, Tenpai and one-Shanten tests
- [ ] Test existing melds and edge cases
- [x] Chiitoitsu Shanten
- [x] Kokushi Musou Shanten
- [x] Calculate minimum Shanten across all hand types

#### Tile Availability and Ukeire
- [x] Identify improving tiles
- [x] Calculate remaining tile copies
- [x] Calculate total Ukeire
- [x] Identify winning waits
- [x] Account for visible tiles

#### Yaku Detection
- [x] All listed regular Yaku
- [x] All 12 base Yakuman
- [x] Open/closed hand considerations
- [x] Ron/Tsumo and situational conditions
- [ ] Full edge-case verification and double Yakuman variants

#### Hand Scoring
- [ ] Calculate Han and Fu
- [ ] Calculate Dora, Ura Dora, Aka Dora and Kan Dora
- [ ] Calculate final hand value
- [ ] Dealer/non-dealer scoring
- [ ] Mangan, Haneman, Baiman, Sanbaiman and Yakuman

### 3. Hand Analysis and Probability

#### Hand Efficiency Analyser
- [x] Calculate current Shanten
- [x] Identify useful tiles and improvements
- [x] Evaluate hand flexibility
- [x] Compare possible discards
- [x] Recommend best discards

#### Yaku and Hand Strategy Analyser
- [x] Identify potential Yaku routes
- [x] Calculate Shanten for different strategies
- [ ] Compare Ukeire between strategies
- [ ] Estimate potential hand value
- [ ] Balance efficiency against value
- [ ] Recommend promising strategies

#### Probability Calculator
- [ ] Calculate tile drawing probabilities
- [ ] Estimate useful draws within N turns
- [ ] Estimate probability of reaching Tenpai
- [ ] Estimate probability of completing a hand or Yaku
- [ ] Simulate possible outcomes

### 4. AI Strategy and Training
- [ ] Implement efficiency-focused strategy
- [ ] Implement aggressive/high-value strategy
- [ ] Implement defensive strategy
- [ ] Implement balanced strategy
- [ ] Build Mahjong game simulator
- [ ] Compare strategies across simulations
- [ ] Optimise strategy weights
- [ ] Train AI using PyTorch
- [ ] Evaluate AI against baseline strategies

### 5. Computer Vision and Game Recognition
- [ ] Capture game using MSS
- [ ] Process screenshots using OpenCV
- [ ] Detect and crop individual tiles
- [ ] Create tile image dataset
- [ ] Train PyTorch tile recognition model
- [ ] Recognise all 34 tiles and Red Fives
- [ ] Detect opponent discards and melds
- [ ] Track visible tiles during a game

### 6. PySide6 GUI
- [ ] Create desktop application
- [ ] Create tile selector
- [ ] Add hand editing and tile removal
- [ ] Add seat and round selection
- [ ] Display analysis results
- [ ] Display recommended discards and probabilities
- [ ] Connect GUI to analysis engine
- [ ] Make hand entry quick and intuitive (keyboard support)
- [ ] Integrate live game recognition

### 7. Trainer Mode
- [ ] Generate random Mahjong hands
- [ ] Ask the user to choose the best discard or strategy
- [ ] Evaluate the user's decision
- [ ] Explain the recommended move
- [ ] Track accuracy and progress
- [ ] Add difficulty levels

---

## Technologies and Libraries

The project is being developed in Python, with the following libraries planned:

| Library | Purpose |
|---|---|
| **mss** | Capture the Mahjong game window or a specific screen region without capturing the entire desktop. |
| **OpenCV** | Process screenshots, crop tiles, detect tile positions, compare images and support tile recognition. |
| **NumPy** | Represent tile and image data, calculate probabilities and perform simulations. |
| **PyTorch** | Train a neural network to recognise Mahjong tiles. |
| **itertools** | Generate and evaluate combinations of tiles and possible hand configurations. |
| **collections** | Count tiles and manage tile data efficiently. |
| **random** | Generate random hands and simulated scenarios. |
| **PySide6** | Build the desktop GUI for hand entry, recommendations, probabilities and settings. |

## Development and Testing

The project uses `pytest` for automated testing.

To run the test suite:

```bash
pytest
```

The analysis engine is being developed as a modular Python package, keeping the Mahjong logic separate from the future GUI, computer vision and AI components.

## Project Scope

Mahjong Helper is intended to be an **advisory analysis tool**, rather than a complete Mahjong game engine. Its primary purpose is to analyse a player's current hand and provide useful recommendations.

The user will be able to enter their concealed tiles, drawn tile and declared melds. Additional visible information, such as opponent discards, can optionally be supplied to improve tile availability and probability estimates.

The project will prioritise modularity, accurate Mahjong calculations, automated testing and the ability to expand into computer vision and AI-assisted strategy analysis.
