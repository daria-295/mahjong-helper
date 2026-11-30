import pytest

from mahjong_helper.scoring import *
from mahjong_helper.tiles import Tile
from mahjong_helper.hand import Hand
from mahjong_helper.meld import Meld, MeldType
from mahjong_helper.yaku import WinMethod, Yaku

@pytest.mark.parametrize(
    ("yaku", "is_open", "expected"),
    [
        ({Yaku.RIICHI}, False, 1),
        ({Yaku.DOUBLE_RIICHI}, False, 2),
        ({Yaku.IPPATSU}, False, 1),
        ({Yaku.MENZEN_TSUMO}, False, 1),
        ({Yaku.TANYAO}, False, 1),
        ({Yaku.TANYAO}, True, 1),
        ({Yaku.IIPEIKOU}, False, 1),
        ({Yaku.IIPEIKOU}, True, 0),
        ({Yaku.RYANPEIKOU}, False, 3),
        ({Yaku.RYANPEIKOU}, True, 0),
        ({Yaku.SANSHOKU_DOUJUN}, False, 2),
        ({Yaku.SANSHOKU_DOUJUN}, True, 1),
        ({Yaku.ITTSU}, False, 2),
        ({Yaku.ITTSU}, True, 1),
        ({Yaku.CHANTA}, False, 2),
        ({Yaku.CHANTA}, True, 1),
        ({Yaku.JUNCHAN}, False, 3),
        ({Yaku.JUNCHAN}, True, 2),
        ({Yaku.HONITSU}, False, 3),
        ({Yaku.HONITSU}, True, 2),
        ({Yaku.CHINITSU}, False, 6),
        ({Yaku.CHINITSU}, True, 5),
        ({Yaku.CHIITOITSU}, False, 2),
        ({Yaku.CHIITOITSU}, True, 0),
    ],
)
def test_calculate_han_individual_yaku(yaku, is_open, expected):
    assert calculate_han(yaku, is_open) == expected

def test_calculate_han_adds_multiple_yaku():
    yaku = {
        Yaku.RIICHI,
        Yaku.IPPATSU,
        Yaku.MENZEN_TSUMO,
        Yaku.TANYAO,
    }

    assert calculate_han(yaku, is_open=False) == 4

def test_calculate_han_counts_multiple_yakuhai():
    yaku = {
        Yaku.DRAGON_YAKUHAI,
        Yaku.SEAT_WIND,
        Yaku.ROUND_WIND,
    }

    assert calculate_han(yaku, is_open=False) == 3

def test_calculate_han_double_riichi_replaces_riichi():
    yaku = {
        Yaku.RIICHI,
        Yaku.DOUBLE_RIICHI,
    }

    assert calculate_han(yaku, is_open=False) == 2

def test_calculate_han_does_not_count_yakuman_as_ordinary_han():
    yaku = {
        Yaku.DAISANGEN,
        Yaku.SUUANKOU,
        Yaku.TENHOU,
    }

    assert calculate_han(yaku, is_open=False) == 0

def test_calculate_han_empty_yaku():
    assert calculate_han(set(), is_open=False) == 0

def test_calculate_han_accepts_duplicate_entries_without_double_counting():
    yaku = [
        Yaku.TANYAO,
        Yaku.TANYAO,
        Yaku.RIICHI,
    ]

    assert calculate_han(yaku, is_open=False) == 2

def test_get_dora_from_suited_indicators():
    assert get_dora_from_indicator(Tile.M1) == Tile.M2
    assert get_dora_from_indicator(Tile.P5) == Tile.P6
    assert get_dora_from_indicator(Tile.S8) == Tile.S9

def test_get_dora_from_suited_indicator_wraps_nine_to_one():
    assert get_dora_from_indicator(Tile.M9) == Tile.M1
    assert get_dora_from_indicator(Tile.P9) == Tile.P1
    assert get_dora_from_indicator(Tile.S9) == Tile.S1

def test_get_dora_from_wind_indicators():
    assert get_dora_from_indicator(Tile.EAST) == Tile.SOUTH
    assert get_dora_from_indicator(Tile.SOUTH) == Tile.WEST
    assert get_dora_from_indicator(Tile.WEST) == Tile.NORTH
    assert get_dora_from_indicator(Tile.NORTH) == Tile.EAST

def test_get_dora_from_dragon_indicators():
    assert get_dora_from_indicator(Tile.WHITE) == Tile.GREEN
    assert get_dora_from_indicator(Tile.GREEN) == Tile.RED
    assert get_dora_from_indicator(Tile.RED) == Tile.WHITE

def test_get_dora_from_indicator_rejects_non_tile():
    with pytest.raises(TypeError):
        get_dora_from_indicator(5)

def test_calculate_dora_han_counts_concealed_tiles():
    hand = Hand()
    hand.add_tile(Tile.M2)
    hand.add_tile(Tile.M2)
    hand.add_tile(Tile.P6)

    assert calculate_dora_han(hand, [Tile.M1, Tile.P5]) == 3

def test_calculate_dora_han_counts_melded_tiles():
    hand = Hand()
    hand.add_meld(
        Meld([Tile.M2, Tile.M2, Tile.M2], MeldType.PON)
    )

    assert calculate_dora_han(hand, [Tile.M1]) == 3

def test_calculate_dora_han_counts_multiple_indicators():
    hand = Hand()
    hand.add_tile(Tile.M2, is_red=False)
    hand.add_tile(Tile.M2)
    hand.add_tile(Tile.P6)

    # Two indicators both point to M2, and one points to P6.
    assert calculate_dora_han(
        hand,
        [Tile.M1, Tile.M1, Tile.P5]
    ) == 5

def test_calculate_ura_dora_han_uses_same_counting_rules():
    hand = Hand()
    hand.add_tile(Tile.S4)
    hand.add_tile(Tile.S4)
    hand.add_tile(Tile.S4)

    assert calculate_ura_dora_han(hand, [Tile.S3]) == 3

def test_calculate_aka_dora_han_counts_concealed_red_fives():
    hand = Hand()
    hand.add_tile(Tile.M5, is_red=True)
    hand.add_tile(Tile.P5, is_red=True)
    hand.add_tile(Tile.S5, is_red=False)

    assert calculate_aka_dora_han(hand) == 2

def test_calculate_aka_dora_han_counts_red_fives_in_melds():
    hand = Hand()
    hand.add_meld(
        Meld(
            [Tile.P5, Tile.P5, Tile.P5],
            MeldType.PON,
            red_fives=[Tile.P5]
        )
    )

    assert calculate_aka_dora_han(hand) == 1

def test_calculate_aka_dora_han_counts_concealed_and_melded():
    hand = Hand()
    hand.add_tile(Tile.M5, is_red=True)
    hand.add_meld(
        Meld(
            [Tile.P5, Tile.P5, Tile.P5],
            MeldType.PON,
            red_fives=[Tile.P5]
        )
    )

    assert calculate_aka_dora_han(hand) == 2

def test_calculate_bonus_han_combines_all_bonus_types():
    hand = Hand()
    hand.add_tile(Tile.M2)
    hand.add_tile(Tile.P6)
    hand.add_tile(Tile.S4)
    hand.add_tile(Tile.M5, is_red=True)

    # Visible Dora: M1 -> M2, P5 -> P6 (2 Han)
    # Ura Dora: S3 -> S4 (1 Han)
    # Aka Dora: red M5 (1 Han)
    assert calculate_bonus_han(
        hand,
        dora_indicators=[Tile.M1, Tile.P5],
        ura_dora_indicators=[Tile.S3]
    ) == 4

def test_calculate_bonus_han_without_indicators_counts_aka_only():
    hand = Hand()
    hand.add_tile(Tile.S5, is_red=True)

    assert calculate_bonus_han(hand) == 1

def test_calculate_pair_fu():
    pair = (Tile.WHITE.value, Tile.WHITE.value)

    assert calculate_pair_fu(pair, Tile.EAST, Tile.SOUTH) == 2

def test_calculate_pair_fu_for_seat_wind():
    pair = (Tile.EAST.value, Tile.EAST.value)

    assert calculate_pair_fu(pair, Tile.EAST, Tile.SOUTH) == 2

def test_calculate_pair_fu_for_round_wind():
    pair = (Tile.SOUTH.value, Tile.SOUTH.value)

    assert calculate_pair_fu(pair, Tile.EAST, Tile.SOUTH) == 2

def test_calculate_pair_fu_for_double_wind():
    pair = (Tile.EAST.value, Tile.EAST.value)

    assert calculate_pair_fu(pair, Tile.EAST, Tile.EAST) == 4

def test_calculate_pair_fu_for_simple_tile():
    pair = (Tile.M5.value, Tile.M5.value)

    assert calculate_pair_fu(pair, Tile.EAST, Tile.SOUTH) == 0

def test_calculate_triplet_fu():
    assert calculate_triplet_fu(Tile.M5, is_open=False) == 4
    assert calculate_triplet_fu(Tile.M5, is_open=True) == 2

def test_calculate_terminal_triplet_fu():
    assert calculate_triplet_fu(Tile.M1, is_open=False) == 8
    assert calculate_triplet_fu(Tile.M1, is_open=True) == 4

def test_calculate_honour_triplet_fu():
    assert calculate_triplet_fu(Tile.WHITE, is_open=False) == 8
    assert calculate_triplet_fu(Tile.WHITE, is_open=True) == 4

def test_calculate_kan_fu():
    assert calculate_triplet_fu(
        Tile.M5, is_open=False, is_kan=True
    ) == 16

    assert calculate_triplet_fu(
        Tile.M5, is_open=True, is_kan=True
    ) == 8

def test_calculate_terminal_kan_fu():
    assert calculate_triplet_fu(
        Tile.M1, is_open=False, is_kan=True
    ) == 32

    assert calculate_triplet_fu(
        Tile.M1, is_open=True, is_kan=True
    ) == 16

def test_calculate_wait_fu_pair():
    assert calculate_wait_fu(
        (Tile.M5.value, Tile.M5.value),
        Tile.M5
    ) == 2

def test_calculate_wait_fu_closed_wait():
    assert calculate_wait_fu(
        (Tile.M2.value, Tile.M3.value, Tile.M4.value),
        Tile.M3
    ) == 2

def test_calculate_wait_fu_edge_wait_low():
    assert calculate_wait_fu(
        (Tile.M1.value, Tile.M2.value, Tile.M3.value),
        Tile.M3
    ) == 2

def test_calculate_wait_fu_edge_wait_high():
    assert calculate_wait_fu(
        (Tile.M7.value, Tile.M8.value, Tile.M9.value),
        Tile.M7
    ) == 2

def test_calculate_wait_fu_two_sided_wait():
    assert calculate_wait_fu(
        (Tile.M2.value, Tile.M3.value, Tile.M4.value),
        Tile.M2
    ) == 0

def test_calculate_fu_chiitoitsu():
    hand = Hand()

    decomposition = {
        "sequences": [],
        "triplets": [],
        "pair": (Tile.M1.value, Tile.M1.value),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.RON,
        Tile.M1,
        Tile.EAST,
        Tile.SOUTH,
        yaku=[Yaku.CHIITOITSU]
    ) == 25

def test_calculate_fu_pinfu_tsumo():
    hand = Hand()

    decomposition = {
        "sequences": [
            (0, 1, 2),
            (9, 10, 11),
            (18, 19, 20),
            (3, 4, 5)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.TSUMO,
        Tile.M5,
        Tile.EAST,
        Tile.SOUTH,
        yaku=[Yaku.PINFU]
    ) == 20

def test_calculate_fu_pinfu_ron():
    hand = Hand()

    decomposition = {
        "sequences": [
            (0, 1, 2),
            (9, 10, 11),
            (18, 19, 20),
            (3, 4, 5)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.RON,
        Tile.M5,
        Tile.EAST,
        Tile.SOUTH,
        yaku=[Yaku.PINFU]
    ) == 30

def test_calculate_fu_closed_ron():
    hand = Hand()

    decomposition = {
        "sequences": [
            (1, 2, 3),
            (9, 10, 11),
            (18, 19, 20),
            (3, 4, 5)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.RON,
        Tile.M2,
        Tile.EAST,
        Tile.SOUTH
    ) == 30

def test_calculate_fu_closed_tsumo_rounds_up():
    hand = Hand()

    decomposition = {
        "sequences": [
            (0, 1, 2),
            (9, 10, 11),
            (18, 19, 20),
            (3, 4, 5)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.TSUMO,
        Tile.M2,
        Tile.EAST,
        Tile.SOUTH
    ) == 30

def test_calculate_fu_ron_completed_triplet_loses_concealed_fu():
    hand = Hand()

    decomposition = {
        "sequences": [
            (0, 1, 2),
            (9, 10, 11),
            (18, 19, 20)
        ],
        "triplets": [
            (Tile.NORTH.value,) * 3
        ],
        "pair": (Tile.M5.value, Tile.M5.value),
        "declared_melds": []
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.RON,
        Tile.NORTH,
        Tile.EAST,
        Tile.SOUTH
    ) == 40

def test_calculate_fu_open_hand_minimum_is_30():
    hand = Hand()
    hand.add_meld(
        Meld(
            [Tile.M1, Tile.M2, Tile.M3],
            MeldType.CHI,
            is_open=True
        )
    )

    decomposition = {
        "sequences": [
            (9, 10, 11),
            (18, 19, 20),
            (3, 4, 5)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": hand.melds.copy()
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.RON,
        Tile.P2,
        Tile.EAST,
        Tile.SOUTH
    ) == 30

def test_calculate_fu_concealed_kan():
    hand = Hand()
    kan = Meld(
        [Tile.M5, Tile.M5, Tile.M5, Tile.M5],
        MeldType.KAN,
        is_open=False
    )
    hand.add_meld(kan)

    decomposition = {
        "sequences": [
            (0, 1, 2),
            (9, 10, 11),
            (18, 19, 20)
        ],
        "triplets": [],
        "pair": (6, 6),
        "declared_melds": [kan]
    }

    assert calculate_fu(
        hand,
        decomposition,
        WinMethod.TSUMO,
        Tile.M2,
        Tile.EAST,
        Tile.SOUTH
    ) == 40
