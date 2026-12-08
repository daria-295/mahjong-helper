from mahjong_helper import scoring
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


@pytest.mark.parametrize(
    ("han", "fu", "expected"),
    [
        # Ordinary hands
        (1, 30, 240),
        (2, 30, 480),
        (3, 30, 960),
        (3, 60, 1920),
        (4, 30, 1920),

        # Mangan
        (3, 70, 2000),
        (4, 40, 2000),
        (5, 20, 2000),

        # Haneman
        (6, 20, 3000),
        (7, 30, 3000),

        # Baiman
        (8, 20, 4000),
        (10, 30, 4000),

        # Sanbaiman
        (11, 20, 6000),
        (12, 30, 6000),

        # Counted Yakuman
        (13, 20, 8000),
        (20, 30, 8000),
    ],
)
def test_calculate_basic_points(han, fu, expected):
    assert calculate_basic_points(han, fu) == expected


@pytest.mark.parametrize(
    ("han", "fu"),
    [
        (0, 30),
        (-1, 30),
        (1, 0),
        (1, 19),
    ],
)
def test_calculate_basic_points_rejects_invalid_values(han, fu):
    with pytest.raises(ValueError):
        calculate_basic_points(han, fu)


@pytest.mark.parametrize(
    ("han", "fu"),
    [
        ("3", 30),
        (3, "30"),
        (True, 30),
        (3, False),
    ],
)
def test_calculate_basic_points_rejects_non_integers(han, fu):
    with pytest.raises(TypeError):
        calculate_basic_points(han, fu)


@pytest.mark.parametrize(
    ("basic_points", "is_dealer", "expected"),
    [
        (240, True, 1500),
        (240, False, 1000),
        (1920, True, 11600),
        (1920, False, 7700),
        (2000, True, 12000),
        (2000, False, 8000),
    ],
)
def test_calculate_ron_payment(basic_points, is_dealer, expected):
    assert calculate_ron_payment(basic_points, is_dealer) == expected


@pytest.mark.parametrize(
    ("basic_points", "is_dealer", "expected"),
    [
        (240, True, {
            "dealer": 0,
            "non_dealer": 500,
            "total": 1500,
        }),
        (240, False, {
            "dealer": 500,
            "non_dealer": 300,
            "total": 1100,
        }),
        (1920, True, {
            "dealer": 0,
            "non_dealer": 3900,
            "total": 11700,
        }),
        (1920, False, {
            "dealer": 3900,
            "non_dealer": 2000,
            "total": 7900,
        }),
    ],
)
def test_calculate_tsumo_payments(basic_points, is_dealer, expected):
    assert calculate_tsumo_payments(basic_points, is_dealer) == expected


@pytest.mark.parametrize("function", [
    calculate_ron_payment,
    calculate_tsumo_payments,
])
def test_payment_functions_reject_invalid_basic_points(function):
    with pytest.raises(ValueError):
        function(0, False)


@pytest.mark.parametrize("function", [
    calculate_ron_payment,
    calculate_tsumo_payments,
])
def test_payment_functions_reject_non_integer_basic_points(function):
    with pytest.raises(TypeError):
        function("240", False)


@pytest.mark.parametrize("function", [
    calculate_ron_payment,
    calculate_tsumo_payments,
])
def test_payment_functions_reject_non_boolean_dealer_status(function):
    with pytest.raises(TypeError):
        function(240, 1)


# HONBA PAYMENT TESTS

@pytest.mark.parametrize(
    ("basic_points", "is_dealer", "honba", "expected"),
    [
        (240, True, 1, 1800),
        (240, False, 1, 1300),
        (240, True, 2, 2100),
        (240, False, 3, 1900),
        (1920, True, 2, 12200),
    ],
)
def test_calculate_ron_payment_with_honba(
    basic_points, is_dealer, honba, expected
):
    assert calculate_ron_payment(
        basic_points, is_dealer, honba
    ) == expected


@pytest.mark.parametrize(
    ("basic_points", "is_dealer", "honba", "expected"),
    [
        (240, True, 1, {
            "dealer": 0,
            "non_dealer": 600,
            "total": 1800,
        }),
        (240, False, 1, {
            "dealer": 600,
            "non_dealer": 400,
            "total": 1400,
        }),
        (240, False, 2, {
            "dealer": 700,
            "non_dealer": 500,
            "total": 1700,
        }),
    ],
)
def test_calculate_tsumo_payments_with_honba(
    basic_points, is_dealer, honba, expected
):
    assert calculate_tsumo_payments(
        basic_points, is_dealer, honba
    ) == expected


@pytest.mark.parametrize(
    ("sticks", "expected"),
    [
        (0, 0),
        (1, 1000),
        (2, 2000),
        (5, 5000),
    ],
)
def test_calculate_riichi_stick_bonus(sticks, expected):
    assert calculate_riichi_stick_bonus(sticks) == expected


@pytest.mark.parametrize(
    "function",
    [calculate_ron_payment, calculate_tsumo_payments],
)
def test_payment_functions_reject_negative_honba(function):
    with pytest.raises(ValueError):
        function(240, False, -1)


def test_calculate_riichi_stick_bonus_rejects_negative_sticks():
    with pytest.raises(ValueError):
        calculate_riichi_stick_bonus(-1)


def test_calculate_riichi_stick_bonus_rejects_non_integer():
    with pytest.raises(TypeError):
        calculate_riichi_stick_bonus("2")


def test_payment_functions_reject_non_integer_honba():
    with pytest.raises(TypeError):
        calculate_ron_payment(240, False, 1.5)


def test_payment_functions_reject_boolean_honba():
    with pytest.raises(TypeError):
        calculate_tsumo_payments(240, False, True)


# YAKUMAN SCORING TESTS

@pytest.mark.parametrize(
    ("yaku", "expected"),
    [
        ([Yaku.SUUANKOU], 1),
        ([Yaku.DAISANGEN], 1),
        ([Yaku.TENHOU], 1),
        ([Yaku.SUUANKOU, Yaku.DAISANGEN], 2),
        ([Yaku.SUUANKOU, Yaku.DAISANGEN, Yaku.TSUUIISOU], 3),
        ([Yaku.SUUANKOU, Yaku.SUUANKOU], 1),
        ([Yaku.RIICHI], 0),
        ([], 0),
    ],
)
def test_calculate_yakuman_multiplier(yaku, expected):
    assert calculate_yakuman_multiplier(yaku) == expected


def test_calculate_yakuman_multiplier_rejects_invalid_values():
    with pytest.raises(TypeError):
        calculate_yakuman_multiplier(["SUUANKOU"])


def test_calculate_yakuman_multiplier_rejects_non_iterable():
    with pytest.raises(TypeError):
        calculate_yakuman_multiplier(123)


@pytest.mark.parametrize(
    ("multiplier", "expected"),
    [
        (1, 8000),
        (2, 16000),
        (3, 24000),
        (4, 32000),
    ],
)
def test_calculate_yakuman_basic_points(multiplier, expected):
    assert calculate_yakuman_basic_points(multiplier) == expected


@pytest.mark.parametrize(
    "multiplier",
    [0, -1],
)
def test_calculate_yakuman_basic_points_rejects_invalid_multiplier(multiplier):
    with pytest.raises(ValueError):
        calculate_yakuman_basic_points(multiplier)


def test_calculate_yakuman_basic_points_rejects_non_integer():
    with pytest.raises(TypeError):
        calculate_yakuman_basic_points("2")


def test_calculate_yakuman_basic_points_rejects_boolean():
    with pytest.raises(TypeError):
        calculate_yakuman_basic_points(True)


# COMPLETE HAND SCORING TESTS

def test_calculate_hand_score_ordinary_ron(monkeypatch):
    hand = type("FakeHand", (), {"is_open": False})()

    monkeypatch.setattr(scoring, "calculate_han", lambda *args: 2)
    monkeypatch.setattr(scoring, "calculate_bonus_han", lambda *args, **kwargs: 1)
    monkeypatch.setattr(scoring, "calculate_fu", lambda *args, **kwargs: 30)

    result = scoring.calculate_hand_score(
        hand=hand,
        decomposition={},
        win_method=WinMethod.RON,
        winning_tile=Tile.M5,
        is_dealer=False,
        seat_wind=Tile.EAST,
        round_wind=Tile.SOUTH,
        yaku=[Yaku.RIICHI],
        honba=0,
        riichi_sticks=2,
    )

    assert result == {
        "han": 3,
        "fu": 30,
        "bonus_han": 1,
        "yakuman_multiplier": 0,
        "basic_points": 960,
        "payments": 3900,
        "riichi_stick_bonus": 2000,
        "winner_total": 5900,
    }


def test_calculate_hand_score_yakuman(monkeypatch):
    hand = type("FakeHand", (), {"is_open": False})()

    monkeypatch.setattr(
        scoring,
        "calculate_fu",
        lambda *args, **kwargs: pytest.fail("Yakuman should not calculate Fu"),
    )
    monkeypatch.setattr(
        scoring,
        "calculate_bonus_han",
        lambda *args, **kwargs: pytest.fail("Yakuman should not calculate bonus Han"),
    )

    result = scoring.calculate_hand_score(
        hand=hand,
        decomposition={},
        win_method=WinMethod.RON,
        winning_tile=Tile.M5,
        is_dealer=False,
        seat_wind=Tile.EAST,
        round_wind=Tile.SOUTH,
        yaku=[Yaku.SUUANKOU],
    )

    assert result["han"] is None
    assert result["fu"] is None
    assert result["yakuman_multiplier"] == 1
    assert result["basic_points"] == 8000
    assert result["payments"] == 32000
    assert result["winner_total"] == 32000


def test_calculate_hand_score_counted_yakuman(monkeypatch):
    hand = type("FakeHand", (), {"is_open": False})()

    monkeypatch.setattr(scoring, "calculate_han", lambda *args: 13)
    monkeypatch.setattr(scoring, "calculate_bonus_han", lambda *args, **kwargs: 0)
    monkeypatch.setattr(scoring, "calculate_fu", lambda *args, **kwargs: 30)

    result = scoring.calculate_hand_score(
        hand=hand,
        decomposition={},
        win_method=WinMethod.RON,
        winning_tile=Tile.M5,
        is_dealer=False,
        seat_wind=Tile.EAST,
        round_wind=Tile.SOUTH,
        yaku=[Yaku.RIICHI],
    )

    assert result["han"] == 13
    assert result["yakuman_multiplier"] == 1
    assert result["basic_points"] == 8000
    assert result["payments"] == 32000


def test_calculate_hand_score_tsumo(monkeypatch):
    hand = type("FakeHand", (), {"is_open": False})()

    monkeypatch.setattr(scoring, "calculate_han", lambda *args: 1)
    monkeypatch.setattr(scoring, "calculate_bonus_han", lambda *args, **kwargs: 0)
    monkeypatch.setattr(scoring, "calculate_fu", lambda *args, **kwargs: 30)

    result = scoring.calculate_hand_score(
        hand=hand,
        decomposition={},
        win_method=WinMethod.TSUMO,
        winning_tile=Tile.M5,
        is_dealer=False,
        seat_wind=Tile.EAST,
        round_wind=Tile.SOUTH,
        yaku=[Yaku.RIICHI],
    )

    assert result["payments"] == {
        "dealer": 500,
        "non_dealer": 300,
        "total": 1100,
    }
    assert result["winner_total"] == 1100


def test_calculate_hand_score_rejects_invalid_win_method():
    hand = type("FakeHand", (), {"is_open": False})()

    with pytest.raises(ValueError):
        scoring.calculate_hand_score(
            hand=hand,
            decomposition={},
            win_method="ron",
            winning_tile=Tile.M5,
            is_dealer=False,
            seat_wind=Tile.EAST,
            round_wind=Tile.SOUTH,
            yaku=[Yaku.RIICHI],
        )

# DOUBLE YAKUMAN TESTS

def test_calculate_yakuman_multiplier_with_double_yakuman():
    assert calculate_yakuman_multiplier(
        [Yaku.DAISUUSHI],
        double_yakuman=[Yaku.DAISUUSHI],
    ) == 2


def test_calculate_yakuman_multiplier_with_multiple_double_yakuman():
    assert calculate_yakuman_multiplier(
        [Yaku.DAISUUSHI, Yaku.SUUANKOU, Yaku.TSUUIISOU],
        double_yakuman=[Yaku.DAISUUSHI, Yaku.SUUANKOU],
    ) == 5


def test_calculate_yakuman_multiplier_ignores_double_yakuman_not_present():
    assert calculate_yakuman_multiplier(
        [Yaku.SUUANKOU],
        double_yakuman=[Yaku.DAISUUSHI],
    ) == 1


def test_calculate_yakuman_multiplier_rejects_non_yakuman_double_entry():
    with pytest.raises(ValueError):
        calculate_yakuman_multiplier(
            [Yaku.SUUANKOU],
            double_yakuman=[Yaku.RIICHI],
        )


def test_calculate_yakuman_multiplier_rejects_invalid_double_entry():
    with pytest.raises(TypeError):
        calculate_yakuman_multiplier(
            [Yaku.SUUANKOU],
            double_yakuman=["DAISUUSHI"],
        )
