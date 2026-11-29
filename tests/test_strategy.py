import pytest

from mahjong_helper.hand import Hand
from mahjong_helper.tiles import Tile
from mahjong_helper.meld import Meld, MeldType
from mahjong_helper.strategy import *


def make_hand(tiles):
    hand = Hand()

    for tile in tiles:
        hand.add_tile(tile)

    return hand

def find_route(routes, name, suit=None):
    return next(
        (
            route for route in routes
            if route["name"] == name
            and route.get("suit") == suit
        ),
        None
    )

def test_analyze_yaku_routes_rejects_invalid_hand():
    with pytest.raises(TypeError):
        analyze_yaku_routes([Tile.M1])

def test_analyze_yaku_routes_rejects_wrong_hand_size():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        analyze_yaku_routes(hand)

def test_tanyao_route_counts_terminal_tiles():
    hand = make_hand([
        Tile.M1,
        Tile.M2, Tile.M3, Tile.M4,
        Tile.M5, Tile.M6, Tile.M7,
        Tile.P2, Tile.P3, Tile.P4,
        Tile.S5, Tile.S6, Tile.S7,
    ])

    routes = analyze_yaku_routes(hand)
    route = find_route(routes, "Tanyao")

    assert route is not None
    assert route["off_route_tiles"] == 1

def test_honitsu_route_accepts_one_suit_and_honours():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.WHITE, Tile.RED,
    ])

    routes = analyze_yaku_routes(hand)
    route = find_route(routes, "Honitsu", "Manzu")

    assert route is not None
    assert route["off_route_tiles"] == 0

def test_chinitsu_route_counts_honours_as_off_route():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8, Tile.M9,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.WHITE,
    ])

    routes = analyze_yaku_routes(hand)
    route = find_route(routes, "Chinitsu", "Manzu")

    assert route is not None
    assert route["off_route_tiles"] == 4

def test_chiitoitsu_and_kokushi_routes_are_available_closed():
    hand = make_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.P3, Tile.P3,
        Tile.P4, Tile.P4,
        Tile.S5, Tile.S5,
        Tile.EAST, Tile.EAST,
        Tile.WHITE,
    ])

    routes = analyze_yaku_routes(hand)

    assert find_route(routes, "Chiitoitsu") is not None
    assert find_route(routes, "Kokushi Musou") is not None

def test_special_routes_are_excluded_with_declared_meld():
    hand = make_hand([
        Tile.M2, Tile.M3, Tile.M4,
        Tile.M5, Tile.M6, Tile.M7,
        Tile.P2, Tile.P3, Tile.P4,
        Tile.S5,
    ])

    hand.add_meld(
        Meld(
            [Tile.EAST, Tile.EAST, Tile.EAST],
            MeldType.PON
        )
    )

    routes = analyze_yaku_routes(hand)

    assert find_route(routes, "Chiitoitsu") is None
    assert find_route(routes, "Kokushi Musou") is None

def test_toitoi_route_is_excluded_with_chi():
    hand = make_hand([
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S3, Tile.S3,
        Tile.S4, Tile.S4,
        Tile.EAST, Tile.EAST,
    ])

    hand.add_meld(
        Meld([Tile.M4, Tile.M5, Tile.M6], MeldType.CHI)
    )

    routes = analyze_yaku_routes(hand)

    assert find_route(routes, "Toitoi") is None

def test_incompatible_declared_meld_excludes_tanyao():
    hand = make_hand([
        Tile.M2, Tile.M3, Tile.M4,
        Tile.M5, Tile.M6, Tile.M7,
        Tile.P2, Tile.P3, Tile.P4,
        Tile.S5,
    ])

    hand.add_meld(
        Meld([Tile.M1, Tile.M1, Tile.M1], MeldType.PON)
    )

    routes = analyze_yaku_routes(hand)

    assert find_route(routes, "Tanyao") is None

def test_tanyao_shanten_rejects_terminal_route_meld():
    hand = make_hand([Tile.M1, Tile.M2, Tile.M3, Tile.M4,Tile.P2, Tile.P3, Tile.P4,Tile.S5, Tile.S6, Tile.S7,])

    hand.add_meld(Meld([Tile.EAST, Tile.EAST, Tile.EAST], MeldType.PON))

    assert calculate_tanyao_shanten(hand) == 99

def test_tanyao_shanten_penalises_terminal_tiles():
    hand = make_hand([
        Tile.M1,
        Tile.M2, Tile.M3, Tile.M4,
        Tile.M5, Tile.M6, Tile.M7,
        Tile.P2, Tile.P3, Tile.P4,
        Tile.S5, Tile.S6, Tile.S7,
    ])

    result = calculate_tanyao_shanten(hand)

    assert result > 0

def test_honitsu_shanten_accepts_honours():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.WHITE, Tile.RED,
    ])

    assert calculate_honitsu_shanten(hand, "Manzu") == 1

def test_chinitsu_shanten_rejects_wrong_suit_meld():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8, Tile.M9,
        Tile.P2,
    ])

    hand.add_meld(
        Meld([Tile.S1, Tile.S1, Tile.S1], MeldType.PON)
    )

    assert calculate_chinitsu_shanten(hand, "Manzu") == 99

def test_chinitsu_shanten_validates_suit():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8, Tile.M9,
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.WHITE,
    ])

    with pytest.raises(ValueError):
        calculate_chinitsu_shanten(hand, "Invalid")

def test_honroutou_shanten_penalises_simples():
    hand = make_hand([
        Tile.M1, Tile.M9,
        Tile.P1, Tile.P9,
        Tile.S1, Tile.S9,
        Tile.EAST, Tile.SOUTH,
        Tile.WEST, Tile.NORTH,
        Tile.WHITE, Tile.GREEN,
        Tile.M5,
    ])

    assert calculate_honroutou_shanten(hand) > 0

def test_toitoi_shanten_rejects_chi():
    hand = make_hand([
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S3, Tile.S3,
        Tile.S4, Tile.S4,
        Tile.EAST, Tile.EAST,
    ])

    hand.add_meld(
        Meld([Tile.M4, Tile.M5, Tile.M6], MeldType.CHI)
    )

    assert calculate_toitoi_shanten(hand) == 99

def test_toitoi_shanten_accepts_pon():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.P2, Tile.P2,
        Tile.S3, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE,
    ])

    hand.add_meld(
        Meld([Tile.RED, Tile.RED, Tile.RED], MeldType.PON)
    )

    assert calculate_toitoi_shanten(hand) >= 0

def test_strategy_shanten_rejects_invalid_hand():
    with pytest.raises(TypeError):
        calculate_tanyao_shanten([Tile.M2])

def test_strategy_shanten_rejects_wrong_hand_size():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2,
    ])

    with pytest.raises(ValueError):
        calculate_tanyao_shanten(hand)

def test_chanta_accepts_terminal_and_honour_tiles():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P7, Tile.P8, Tile.P9,
        Tile.S1, Tile.S1, Tile.S1,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.WHITE,
    ])

    assert calculate_chanta_shanten(hand) == 0

def test_junchan_penalises_honours():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P7, Tile.P8, Tile.P9,
        Tile.S1, Tile.S1, Tile.S1,
        Tile.EAST, Tile.EAST,
        Tile.M1, Tile.M1,
    ])

    assert calculate_junchan_shanten(hand) == 99 or (
        calculate_junchan_shanten(hand) > 0
    )

def test_junchan_rejects_honour_meld():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P7, Tile.P8, Tile.P9,
        Tile.S1, Tile.S1, Tile.S1,
        Tile.M9,
    ])

    hand.add_meld(
        Meld([Tile.EAST, Tile.EAST, Tile.EAST], MeldType.PON)
    )

    assert calculate_junchan_shanten(hand) == 99

def test_duplicate_sequence_pair_count():
    hand = make_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P4, Tile.P5, Tile.P6,
        Tile.S7, Tile.S8, Tile.S9,
        Tile.EAST,
    ])

    assert count_duplicate_sequence_pairs(hand) == 1

def test_iipeikou_requires_closed_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_iipeikou_shanten(hand) == 99

def test_ryanpeikou_requires_closed_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_ryanpeikou_shanten(hand) == 99

def test_pinfu_requires_closed_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_pinfu_shanten(hand) == 99

def test_pinfu_rejects_invalid_hand_type():
    with pytest.raises(TypeError):
        calculate_pinfu_shanten([Tile.M1])

def test_iipeikou_rejects_wrong_hand_size():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
    ])

    with pytest.raises(ValueError):
        calculate_iipeikou_shanten(hand)

def test_sanshoku_doujun_rejects_invalid_hand():
    with pytest.raises(TypeError):
        calculate_sanshoku_doujun_shanten([Tile.M1])

def test_sanshoku_doujun_validates_hand_size():
    hand = make_hand([Tile.M1, Tile.M2, Tile.M3])

    with pytest.raises(ValueError):
        calculate_sanshoku_doujun_shanten(hand)

def test_ittsu_validates_suit():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8, Tile.M9,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.EAST,
    ])

    with pytest.raises(ValueError):
        calculate_ittsu_shanten(hand, "Invalid")

def test_ittsu_accepts_valid_suit():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.M4, Tile.M5, Tile.M6,
        Tile.M7, Tile.M8, Tile.M9,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.EAST,
    ])

    assert calculate_ittsu_shanten(hand, "Manzu") >= 0

def test_sanshoku_doujun_identifies_matching_sequences():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.M5, Tile.M6,
    ])

    assert calculate_sanshoku_doujun_shanten(hand) >= 0

def test_sanshoku_doukou_identifies_matching_triplets():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.P1, Tile.P1, Tile.P1,
        Tile.S1, Tile.S1, Tile.S1,
        Tile.EAST, Tile.EAST,
        Tile.M5, Tile.M6,
    ])

    assert calculate_sanshoku_doukou_shanten(hand) >= 0

def test_sanankou_accepts_three_concealed_triplets():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.P2, Tile.P2, Tile.P2,
        Tile.S3, Tile.S3, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.M5, Tile.M6,
    ])

    assert calculate_sanankou_shanten(hand) >= 0

def test_sanankou_counts_closed_kan():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1, Tile.M1,
        Tile.P2, Tile.P2, Tile.P2,
        Tile.S3, Tile.S3, Tile.S3,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.KAN,
            is_open=False,
        )
    )

    assert calculate_sanankou_shanten(hand) >= 0

def test_sankantsu_rejects_invalid_hand():
    with pytest.raises(TypeError):
        calculate_sankantsu_shanten([Tile.M1])

def test_sankantsu_counts_declared_kans():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1, Tile.M1,
        Tile.P2, Tile.P2, Tile.P2, Tile.P2,
        Tile.S3, Tile.S3,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.KAN,
        )
    )

    assert calculate_sankantsu_shanten(hand) >= 0

def test_yakuhai_counts_dragon_triplet():
    hand = make_hand([
        Tile.WHITE, Tile.WHITE, Tile.WHITE,
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.EAST, Tile.EAST,
        Tile.S5, Tile.S7,
    ])

    assert get_value_honour_triplet_count(hand) == 1
    assert calculate_yakuhai_shanten(hand) == calculate_shanten(hand)

def test_yakuhai_counts_seat_wind_triplet():
    hand = make_hand([
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.WHITE, Tile.WHITE,
        Tile.S5, Tile.S7,
    ])

    assert get_value_honour_triplet_count(
        hand, seat_wind=Tile.EAST
    ) == 1

def test_yakuhai_counts_declared_pon():
    hand = make_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.GREEN, Tile.GREEN, Tile.GREEN],
            MeldType.PON,
        )
    )

    assert get_value_honour_triplet_count(hand) == 1

def test_yakuhai_rejects_invalid_wind():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.WHITE,
    ])

    with pytest.raises(ValueError):
        calculate_yakuhai_shanten(hand, seat_wind=Tile.WHITE)

def test_shousangen_identifies_two_dragon_triplets_and_pair():
    hand = make_hand([
        Tile.WHITE, Tile.WHITE, Tile.WHITE,
        Tile.GREEN, Tile.GREEN, Tile.GREEN,
        Tile.RED, Tile.RED,
        Tile.M1, Tile.M2, Tile.M3,
        Tile.EAST, Tile.EAST,
    ])

    assert calculate_shousangen_shanten(hand) == calculate_shanten(hand)

def test_shousangen_without_dragon_progress():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_shousangen_shanten(hand) > calculate_shanten(hand)

def test_riichi_shanten_accepts_closed_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_riichi_shanten(hand) == calculate_shanten(hand)

def test_riichi_shanten_rejects_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_riichi_shanten(hand) == 99

def test_double_riichi_requires_first_turn_availability():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_double_riichi_shanten(hand) == 99

    assert calculate_double_riichi_shanten(
        hand,
        first_turn_riichi_available=True,
    ) == calculate_shanten(hand)

def test_ippatsu_requires_riichi_and_available_window():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_ippatsu_shanten(hand) == 99

    assert calculate_ippatsu_shanten(
        hand,
        riichi_declared=True,
        ippatsu_available=False,
    ) == 99

    assert calculate_ippatsu_shanten(
        hand,
        riichi_declared=True,
        ippatsu_available=True,
    ) == calculate_shanten(hand)

def test_menzen_tsumo_accepts_closed_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_menzen_tsumo_shanten(hand) == calculate_shanten(hand)

def test_menzen_tsumo_rejects_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_menzen_tsumo_shanten(hand) == 99

def test_rinshan_requires_available_replacement_draw():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_rinshan_kaihou_shanten(hand) == 99

    assert calculate_rinshan_kaihou_shanten(
        hand,
        rinshan_available=True,
    ) == calculate_shanten(hand)

def test_rinshan_allows_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_rinshan_kaihou_shanten(
        hand,
        rinshan_available=True,
    ) == calculate_shanten(hand)

def test_chankan_requires_available_opportunity():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_chankan_shanten(hand) == 99

    assert calculate_chankan_shanten(
        hand,
        chankan_available=True,
    ) == calculate_shanten(hand)

def test_haitei_requires_final_draw_opportunity():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_haitei_shanten(hand) == 99

    assert calculate_haitei_shanten(
        hand,
        haitei_available=True,
    ) == calculate_shanten(hand)

def test_houtei_requires_final_discard_opportunity():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST, Tile.EAST,
        Tile.WHITE, Tile.GREEN,
    ])

    assert calculate_houtei_shanten(hand) == 99

    assert calculate_houtei_shanten(
        hand,
        houtei_available=True,
    ) == calculate_shanten(hand)

def test_chankan_allows_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_chankan_shanten(
        hand,
        chankan_available=True,
    ) == calculate_shanten(hand)

def test_haitei_allows_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_haitei_shanten(
        hand,
        haitei_available=True,
    ) == calculate_shanten(hand)

def test_houtei_allows_open_hand():
    hand = make_hand([
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ])

    hand.add_meld(
        Meld(
            [Tile.WHITE, Tile.WHITE, Tile.WHITE],
            MeldType.PON,
        )
    )

    assert calculate_houtei_shanten(
        hand,
        houtei_available=True,
    ) == calculate_shanten(hand)

def make_special_hand(tiles):
    hand = Hand()

    for tile in tiles:
        hand.add_tile(tile)

    return hand

def test_chiitoitsu_route_shanten():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert calculate_chiitoitsu_route_shanten(hand) == 0

def test_kokushi_route_shanten():
    hand = make_special_hand([
        Tile.M1, Tile.M9,
        Tile.P1, Tile.P9,
        Tile.S1, Tile.S9,
        Tile.EAST, Tile.SOUTH,
        Tile.WEST, Tile.NORTH,
        Tile.WHITE, Tile.GREEN,
        Tile.RED,
    ])

    assert calculate_kokushi_route_shanten(hand) == 0

def test_special_hand_shanten_returns_best_route():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert calculate_special_hand_shanten(hand) == 0

def test_best_special_hand_routes_identifies_chiitoitsu():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert get_best_special_hand_routes(hand) == ["chiitoitsu"]

def test_best_special_hand_routes_identifies_kokushi():
    hand = make_special_hand([
        Tile.M1, Tile.M9,
        Tile.P1, Tile.P9,
        Tile.S1, Tile.S9,
        Tile.EAST, Tile.SOUTH,
        Tile.WEST, Tile.NORTH,
        Tile.WHITE, Tile.GREEN,
        Tile.RED,
    ])

    assert get_best_special_hand_routes(hand) == ["kokushi"]

def test_analyze_special_hand_routes_returns_comparison():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    result = analyze_special_hand_routes(hand)

    assert result["chiitoitsu"] == 0
    assert result["kokushi"] == 99 or result["kokushi"] > 0
    assert result["best_shanten"] == 0
    assert result["best_routes"] == ["chiitoitsu"]

def test_special_hand_routes_unavailable_with_declared_meld():
    hand = Hand()

    for tile in [
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ]:
        hand.add_tile(tile)

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_chiitoitsu_route_shanten(hand) == 99
    assert calculate_kokushi_route_shanten(hand) == 99
    assert calculate_special_hand_shanten(hand) == 99
    assert get_best_special_hand_routes(hand) == []


def test_suuankou_accepts_closed_hand():
    hand = make_special_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.M2, Tile.M2, Tile.M2,
        Tile.M3, Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
    ])

    assert calculate_suuankou_shanten(hand) < 99

def test_suuankou_rejects_open_hand():
    hand = Hand()

    for tile in [
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ]:
        hand.add_tile(tile)

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_suuankou_shanten(hand) == 99


def test_suukantsu_counts_declared_kans():
    hand = Hand()

    for tile in [Tile.M2, Tile.M2, Tile.P2, Tile.P2]:
        hand.add_tile(tile)

    for tile in [Tile.M1, Tile.P1, Tile.S1]:
        hand.add_meld(
            Meld([tile] * 4, MeldType.KAN)
        )

    assert calculate_suukantsu_shanten(hand) >= 1

def test_suukantsu_returns_finite_value_without_kans():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert calculate_suukantsu_shanten(hand) < 99


def test_ryuuiisou_accepts_only_green_tiles():
    hand = make_special_hand([
        Tile.S2, Tile.S2, Tile.S2,
        Tile.S3, Tile.S3, Tile.S3,
        Tile.S4, Tile.S4, Tile.S4,
        Tile.S6, Tile.S6,
        Tile.S8, Tile.S8,
    ])

    assert calculate_ryuuiisou_shanten(hand) == calculate_shanten(hand)

def test_ryuuiisou_penalises_non_green_tiles():
    hand = make_special_hand([
        Tile.S2, Tile.S2, Tile.S2,
        Tile.S3, Tile.S3, Tile.S3,
        Tile.S4, Tile.S4, Tile.S4,
        Tile.S6, Tile.S6,
        Tile.S8,
        Tile.M1,
    ])

    assert calculate_ryuuiisou_shanten(hand) > calculate_shanten(hand)


def test_chuuren_poutou_accepts_nine_gates_structure():
    hand = make_special_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.M2,
        Tile.M3,
        Tile.M4,
        Tile.M5,
        Tile.M6,
        Tile.M7,
        Tile.M8,
        Tile.M9, Tile.M9, Tile.M9,
    ])

    assert calculate_chuuren_poutou_shanten(hand) == 0

def test_chuuren_poutou_rejects_honour_tiles():
    hand = make_special_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.M2,
        Tile.M3,
        Tile.M4,
        Tile.M5,
        Tile.M6,
        Tile.M7,
        Tile.M8,
        Tile.M9, Tile.M9,
        Tile.EAST,
    ])

    assert calculate_chuuren_poutou_shanten(hand) == 99


def test_daisangen_accepts_dragon_triplet_progress():
    hand = make_special_hand([
        Tile.WHITE, Tile.WHITE, Tile.WHITE,
        Tile.GREEN, Tile.GREEN, Tile.GREEN,
        Tile.RED, Tile.RED,
        Tile.M1, Tile.M1, Tile.M1,
        Tile.P1, Tile.P1,
    ])

    assert calculate_daisangen_shanten(hand) < 99

def test_daisangen_counts_declared_dragon_triplet():
    hand = Hand()

    for tile in [
        Tile.GREEN, Tile.GREEN, Tile.GREEN,
        Tile.RED, Tile.RED, Tile.RED,
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
    ]:
        hand.add_tile(tile)

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_daisangen_shanten(hand) < 99


def test_shousuushi_recognises_wind_triplet_progress():
    hand = make_special_hand([
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.SOUTH, Tile.SOUTH, Tile.SOUTH,
        Tile.WEST, Tile.WEST, Tile.WEST,
        Tile.NORTH, Tile.NORTH,
        Tile.M1, Tile.M2,
    ])

    assert calculate_shousuushi_shanten(hand) < 99


def test_daisuushi_recognises_wind_triplet_progress():
    hand = make_special_hand([
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.SOUTH, Tile.SOUTH, Tile.SOUTH,
        Tile.WEST, Tile.WEST, Tile.WEST,
        Tile.NORTH, Tile.NORTH,
        Tile.M1, Tile.M2,
    ])

    assert calculate_daisuushi_shanten(hand) < 99


def test_tsuuiisou_accepts_honour_only_hand():
    hand = make_special_hand([
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.SOUTH, Tile.SOUTH, Tile.SOUTH,
        Tile.WEST, Tile.WEST, Tile.WEST,
        Tile.NORTH, Tile.NORTH,
        Tile.WHITE, Tile.WHITE,
    ])

    assert calculate_tsuuiisou_shanten(hand) == calculate_shanten(hand)

def test_tsuuiisou_penalises_suited_tiles():
    hand = make_special_hand([
        Tile.EAST, Tile.EAST, Tile.EAST,
        Tile.SOUTH, Tile.SOUTH, Tile.SOUTH,
        Tile.WEST, Tile.WEST, Tile.WEST,
        Tile.NORTH, Tile.NORTH,
        Tile.WHITE,
        Tile.M1,
    ])

    assert calculate_tsuuiisou_shanten(hand) > calculate_shanten(hand)


def test_chinroutou_accepts_terminal_only_hand():
    hand = make_special_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.M9, Tile.M9, Tile.M9,
        Tile.P1, Tile.P1, Tile.P1,
        Tile.P9, Tile.P9,
        Tile.S1, Tile.S1,
    ])

    assert calculate_chinroutou_shanten(hand) == calculate_shanten(hand)

def test_chinroutou_penalises_non_terminal_tiles():
    hand = make_special_hand([
        Tile.M1, Tile.M1, Tile.M1,
        Tile.M9, Tile.M9, Tile.M9,
        Tile.P1, Tile.P1, Tile.P1,
        Tile.P9, Tile.P9,
        Tile.S1, Tile.S2,
    ])

    assert calculate_chinroutou_shanten(hand) > calculate_shanten(hand)


def test_tenhou_requires_availability():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert calculate_tenhou_shanten(hand) == 99
    assert calculate_tenhou_shanten(
        hand,
        tenhou_available=True,
    ) == calculate_shanten(hand)

def test_tenhou_rejects_declared_meld():
    hand = Hand()

    for tile in [
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ]:
        hand.add_tile(tile)

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_tenhou_shanten(
        hand,
        tenhou_available=True,
    ) == 99


def test_chiihou_requires_availability():
    hand = make_special_hand([
        Tile.M1, Tile.M1,
        Tile.M2, Tile.M2,
        Tile.M3, Tile.M3,
        Tile.P1, Tile.P1,
        Tile.P2, Tile.P2,
        Tile.S1, Tile.S1,
        Tile.EAST,
    ])

    assert calculate_chiihou_shanten(hand) == 99
    assert calculate_chiihou_shanten(
        hand,
        chiihou_available=True,
    ) == calculate_shanten(hand)

def test_chiihou_rejects_declared_meld():
    hand = Hand()

    for tile in [
        Tile.M1, Tile.M2, Tile.M3,
        Tile.P1, Tile.P2, Tile.P3,
        Tile.S1, Tile.S2, Tile.S3,
        Tile.EAST,
    ]:
        hand.add_tile(tile)

    hand.add_meld(
        Meld([Tile.WHITE, Tile.WHITE, Tile.WHITE], MeldType.PON)
    )

    assert calculate_chiihou_shanten(
        hand,
        chiihou_available=True,
    ) == 99
