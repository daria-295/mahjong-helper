import pytest

from mahjong_helper.hand import Hand
from mahjong_helper.tiles import Tile
from mahjong_helper.probability import *
from mahjong_helper.yaku import Yaku, HandContext, WinMethod

def make_hand(tiles):
    hand = Hand()

    for tile in tiles:
        hand.add_tile(tile)

    return hand

def test_remaining_tile_counts():
    hand = make_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M3,
    ])

    remaining = get_remaining_tile_counts(hand)

    assert remaining[Tile.M1.value] == 2
    assert remaining[Tile.M2.value] == 3
    assert remaining[Tile.M3.value] == 3
    assert sum(remaining) == 132

def test_remaining_tile_counts_accounts_for_visible_tiles():
    hand = make_hand([
        Tile.M1, Tile.M2,
    ])

    remaining = get_remaining_tile_counts(
        hand,
        visible_tiles=[Tile.M1, Tile.M1, Tile.P1]
    )

    assert remaining[Tile.M1.value] == 1
    assert remaining[Tile.P1.value] == 3

def test_remaining_tile_counts_accounts_for_declared_melds():
    hand = make_hand([
        Tile.M1, Tile.M2,
        Tile.P1, Tile.P2,
        Tile.S1, Tile.S2,
        Tile.EAST,
    ])

    from mahjong_helper.meld import Meld, MeldType

    hand.add_meld(
        Meld([Tile.WHITE] * 3, MeldType.PON)
    )

    remaining = get_remaining_tile_counts(hand)

    assert remaining[Tile.WHITE.value] == 1

def test_specific_tile_draw_probability():
    hand = make_hand([
        Tile.M1, Tile.M1,
    ])

    probability = calculate_tile_draw_probability(
        hand, Tile.M1
    )

    assert probability == pytest.approx(2 / 134)

def test_specific_tile_probability_within_multiple_draws():
    hand = make_hand([
        Tile.M1, Tile.M1,
    ])

    probability = calculate_tile_draw_probability_within_n_draws(
        hand, Tile.M1, 5
    )

    expected = 1 - (
        132 * 131 * 130 * 129 * 128
        / (134 * 133 * 132 * 131 * 130)
    )

    assert probability == pytest.approx(expected)

def test_useful_tile_probability():
    hand = make_hand([
        Tile.M1, Tile.M1,
    ])

    probability = calculate_useful_tile_probability(
        hand,
        [Tile.M1, Tile.M2]
    )

    assert probability == pytest.approx(6 / 134)

def test_useful_tile_probability_within_multiple_draws():
    hand = make_hand([
        Tile.M1, Tile.M1,
    ])

    probability = calculate_useful_tile_probability_within_n_draws(
        hand,
        [Tile.M1, Tile.M2],
        5,
    )

    expected = 1 - (128 * 127 * 126 * 125 * 124/ (134 * 133 * 132 * 131 * 130))

    assert probability == pytest.approx(expected)

def test_invalid_tile_rejected():
    hand = make_hand([Tile.M1])

    with pytest.raises(TypeError):
        calculate_tile_draw_probability(hand, 0)

def test_negative_draw_count_rejected():
    hand = make_hand([Tile.M1])

    with pytest.raises(ValueError):
        calculate_tile_draw_probability_within_n_draws(
            hand, Tile.M1, -1
        )

def test_duplicate_useful_tiles_are_not_double_counted():
    hand = make_hand([Tile.M1])

    probability = calculate_useful_tile_probability(
        hand,
        [Tile.M1, Tile.M1, Tile.M2]
    )

    assert probability == pytest.approx(7 / 135)

def test_hand_improvement_probability(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    useful_tiles = [Tile.M1, Tile.M2]

    monkeypatch.setattr(
        "mahjong_helper.probability.get_ukeire",
        lambda hand, visible_tiles=None: useful_tiles
    )

    probability = calculate_hand_improvement_probability(hand)

    expected = calculate_useful_tile_probability(hand, useful_tiles)

    assert probability == pytest.approx(expected)

def test_hand_improvement_probability_within_n_draws(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    useful_tiles = [Tile.M1, Tile.M2]

    monkeypatch.setattr(
        "mahjong_helper.probability.get_ukeire",
        lambda hand, visible_tiles=None: useful_tiles
    )

    probability = calculate_hand_improvement_probability_within_n_draws(
        hand, 5
    )

    expected = calculate_useful_tile_probability_within_n_draws(
        hand, useful_tiles, 5
    )

    assert probability == pytest.approx(expected)

def test_hand_improvement_probability_no_useful_tiles(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.get_ukeire",
        lambda hand, visible_tiles=None: []
    )

    probability = calculate_hand_improvement_probability(hand)

    assert probability == 0.0

def test_hand_improvement_probability_invalid_hand():
    with pytest.raises(TypeError):
        calculate_hand_improvement_probability("invalid hand")

def test_hand_improvement_probability_negative_draws(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.get_ukeire",
        lambda hand, visible_tiles=None: [Tile.M1]
    )

    with pytest.raises(ValueError):
        calculate_hand_improvement_probability_within_n_draws(
            hand, -1
        )

def test_simulate_hand_draws_invalid_hand():
    hand = Hand()

    with pytest.raises(ValueError):
        simulate_hand_draws(hand, 5)

def test_simulate_hand_draws_negative_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    with pytest.raises(ValueError):
        simulate_hand_draws(hand, -1)

def test_simulate_hand_draws_reaches_tenpai(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.get_remaining_tile_counts",
        lambda hand, visible_tiles=None: [
            0 if i != Tile.EAST.value else 1
            for i in range(34)
        ]
    )

    result = simulate_hand_draws(hand, 1)

    assert result is True

def test_simulate_hand_draws_zero_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST
    ])

    assert simulate_hand_draws(hand, 0) is False

def test_estimate_tenpai_probability_all_successful(monkeypatch):
    hand = Hand()

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_draws",
        lambda hand, draws, visible_tiles=None: True
    )

    probability = estimate_tenpai_probability(hand, 5, simulations=10)

    assert probability == 1.0

def test_estimate_tenpai_probability_no_successful_simulations(monkeypatch):
    hand = Hand()

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_draws",
        lambda hand, draws, visible_tiles=None: False
    )

    probability = estimate_tenpai_probability(hand, 5, simulations=10)

    assert probability == 0.0

def test_estimate_tenpai_probability_partial_success(monkeypatch):
    hand = Hand()
    results = iter([True, False, True, False, True])

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_draws",
        lambda hand, draws, visible_tiles=None: next(results)
    )

    probability = estimate_tenpai_probability(
        hand, 5, simulations=5
    )

    assert probability == pytest.approx(0.6)

def test_estimate_tenpai_probability_invalid_draws():
    with pytest.raises(ValueError):
        estimate_tenpai_probability(Hand(), -1)

@pytest.mark.parametrize("simulations", [0, -1, 1.5, True])
def test_estimate_tenpai_probability_invalid_simulations(simulations):
    with pytest.raises(ValueError):
        estimate_tenpai_probability(
            Hand(), 5, simulations=simulations
        )

def test_simulate_yaku_completion_invalid_hand():
    with pytest.raises(ValueError):
        simulate_yaku_completion(
            Hand(),
            Yaku.TANYAO,
            5,
        )

def test_simulate_yaku_completion_invalid_yaku():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(TypeError):
        simulate_yaku_completion(hand, "Tanyao", 5)

def test_simulate_yaku_completion_negative_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        simulate_yaku_completion(hand, Yaku.TANYAO, -1)

def test_simulate_yaku_completion_invalid_context():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(TypeError):
        simulate_yaku_completion(
            hand,
            Yaku.TANYAO,
            5,
            context="invalid",
        )

def test_simulate_yaku_completion_zero_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    assert simulate_yaku_completion(
        hand,
        Yaku.TANYAO,
        0,
    ) is False

def test_yaku_completion_probability_all_successes(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_yaku_completion",
        lambda *args, **kwargs: True,
    )

    probability = calculate_yaku_completion_probability(
        hand, Yaku.TANYAO, 5, simulations=10
    )

    assert probability == 1.0

def test_yaku_completion_probability_no_successes(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_yaku_completion",
        lambda *args, **kwargs: False,
    )

    probability = calculate_yaku_completion_probability(
        hand, Yaku.TANYAO, 5, simulations=10
    )

    assert probability == 0.0

def test_yaku_completion_probability_partial_successes(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    results = iter([True, False, True, False, False])

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_yaku_completion",
        lambda *args, **kwargs: next(results),
    )

    probability = calculate_yaku_completion_probability(
        hand, Yaku.TANYAO, 5, simulations=5
    )

    assert probability == 0.4

def test_yaku_completion_probability_invalid_simulations():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        calculate_yaku_completion_probability(
            hand, Yaku.TANYAO, 5, simulations=0
        )

def test_yaku_completion_probability_negative_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        calculate_yaku_completion_probability(
            hand, Yaku.TANYAO, -1
        )

def test_yaku_completion_probability_invalid_yaku():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(TypeError):
        calculate_yaku_completion_probability(
            hand, "Tanyao", 5
        )


def test_simulate_hand_completion_invalid_hand():
    with pytest.raises(ValueError):
        simulate_hand_completion(Hand(), 5)

def test_simulate_hand_completion_negative_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        simulate_hand_completion(hand, -1)

def test_simulate_hand_completion_invalid_hand_type():
    with pytest.raises(TypeError):
        simulate_hand_completion("invalid", 5)

def test_simulate_hand_completion_reaches_complete_hand(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.get_remaining_tile_counts",
        lambda hand, visible_tiles=None: [
            1 if i == Tile.EAST.value else 0
            for i in range(34)
        ],
    )

    assert simulate_hand_completion(hand, 1) is True

def test_simulate_hand_completion_zero_draws():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    assert simulate_hand_completion(hand, 0) is False

def test_estimate_hand_completion_probability_all_successes(monkeypatch):
    hand = Hand()

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_completion",
        lambda hand, draws, visible_tiles=None: True,
    )

    probability = estimate_hand_completion_probability(
        hand, 5, simulations=10
    )

    assert probability == 1.0

def test_estimate_hand_completion_probability_no_successes(monkeypatch):
    hand = Hand()

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_completion",
        lambda hand, draws, visible_tiles=None: False,
    )

    probability = estimate_hand_completion_probability(
        hand, 5, simulations=10
    )

    assert probability == 0.0

def test_estimate_hand_completion_probability_partial_successes(monkeypatch):
    hand = Hand()
    results = iter([True, False, True, False, False])

    monkeypatch.setattr(
        "mahjong_helper.probability.simulate_hand_completion",
        lambda hand, draws, visible_tiles=None: next(results),
    )

    probability = estimate_hand_completion_probability(
        hand, 5, simulations=5
    )

    assert probability == pytest.approx(0.4)

def test_estimate_hand_completion_probability_invalid_simulations():
    with pytest.raises(ValueError):
        estimate_hand_completion_probability(
            Hand(), 5, simulations=0
        )

def test_estimate_hand_completion_probability_negative_draws():
    with pytest.raises(ValueError):
        estimate_hand_completion_probability(
            Hand(), -1
        )

def test_yaku_simulation_continues_after_wrong_yaku(monkeypatch):
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.get_remaining_tile_counts",
        lambda hand, visible_tiles=None: [
            2 if i == Tile.M1.value else 0
            for i in range(34)
        ],
    )

    shanten_results = iter([-1, -1])

    monkeypatch.setattr(
        "mahjong_helper.probability.calculate_shanten",
        lambda hand: next(shanten_results),
    )

    detected_results = iter([
        [],
        [Yaku.TANYAO],
    ])

    monkeypatch.setattr(
        "mahjong_helper.probability.detect_yaku",
        lambda hand, context: next(detected_results),
    )

    monkeypatch.setattr(
        "mahjong_helper.probability.get_best_discards",
        lambda hand, visible_tiles=None: [
            {"discard": Tile.EAST, "is_red": False}
        ],
    )

    assert simulate_yaku_completion(
        hand,
        Yaku.TANYAO,
        2,
    ) is True
