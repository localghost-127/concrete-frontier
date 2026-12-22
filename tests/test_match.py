from frontier.match import ACCEPT, best, decision, hints_of, is_sector, is_vague, kanals, names_of, score


def accepted(a, b):
    return decision(score(a, b)) == 'accepted'


def test_same_scheme_written_differently():
    assert accepted('Soan Gardens', 'Soan Garden Housing Scheme')
    assert accepted('Neelam Valley', 'Neelum Valley')
    assert accepted('F17 T & T Society', 'F-17 T&T Cooperative Housing Society')
    assert accepted('Bahria Town Phase 7', 'Bahria Town (Phase-VII)')
    assert accepted('Cabinet Division Employees CHS', 'Cabinet Division Employees Cooperative Housing Society')


def test_parts_of_a_scheme_are_not_the_scheme():
    for a, b in (('Bahria Town Phase 7', 'Bahria Town Phase 8'), ('Naval Anchorage', 'Naval Anchorage (Extension)'),
                 ('Rawal Enclave', 'Rawal Enclave Phase-3'), ('Gulberg Greens', 'Gulberg Greens Farm Housing')):
        assert not accepted(a, b)


def test_different_schemes_and_empty_names():
    assert decision(score('Mumtaz City', 'Top City')) != 'accepted'
    assert score('Housing Society', 'Soan Garden') == 0          # nothing but generic words
    assert score('عسکری 10', 'Askari Villas') < ACCEPT
    assert best('Soan Garden', ['Top City', 'Soan Gardens']) == (100, 1)
    assert best('Soan Garden', []) == (0, None)


def test_sectors():
    assert is_sector('G-13/4') and is_sector('I-14') and not is_sector('D-18 Engineering') and not is_sector('Sector A')


def test_block_of_a_listed_scheme_goes_to_review():
    assert decision(score('Safari Valley Umar Block', 'Safari Valley')) == 'needs review'


def test_vague_names():
    assert is_vague('Sector F') and is_vague('Block C') and is_vague('Overseas Sector 5') and is_vague('عسکری 10')
    assert not is_vague('Top City-1') and not is_vague('MPCHS Block-E') and not is_vague('Sector F DHA')
    assert 'Eighteen' in names_of('Eighteen (Elite Reverie)')
    assert 'Naval Anchorage' not in names_of('Naval Anchorage (Extension), Zone-4')


def test_kanals():
    assert kanals('approved over 3328.79 kanal whereas extension is approved on 1502.58 kanal') == 3328.79 + 1502.58
    assert kanals('final noc issued.') is None


def test_only_the_listed_phase_is_listed():
    listed = names_of('Pakistan Town, Phase-II')
    assert best('Pakistan Town', listed)[0] < ACCEPT <= best('Pakistan Town Phase 2', listed)[0]
    assert 'PTV Colony' in names_of('PTV Colony, Simly Dam Road')
    assert 'Fatima Town' in names_of('Gulf City (old name Fatima Town)')
    assert 'Residencia' not in names_of('Royal Farm House / Residencia')


def test_short_names_with_the_same_distinctive_word_go_to_review():
    for a, b in (('PWD Housing Society', 'Pak PWD Employees Housing Scheme'), ('Zaraj Town Housing Society', 'Zaraj Housing'),
                 ('F O E C H S', 'Foreign Office Employees Cooperative Housing Society')):
        assert decision(score(a, b)) == 'needs review'
    assert not is_vague('F O E C H S')
    assert decision(score('Farash', 'Saif Garden, Ali Pur Farash')) == 'no match'   # only the address is shared
    assert decision(score('Awan Town', 'Pakistan Town')) == 'no match'


def test_ties_go_to_the_closest_name():
    listed = ['Bahria Enclave (Extension), Zone-4', 'Bahria Garden City (Extension), Zone-5']
    assert best('Bahria Garden City Zone 1', listed)[1] == 1
    assert best('Safari Garden', ['Safari Garden Homes Lehtrar', 'Safari Garden Homes'])[1] == 1


def test_two_schemes_in_one_entry_go_to_review():
    assert hints_of('Safari Homes & Khalid Block Bahria Town') == ['Safari Homes', 'Khalid Block Bahria Town']
    assert hints_of('T & T Employees Cooperative Housing Society') == []
    assert decision(score('Sector B Safari Homes', 'Safari Homes')) == 'needs review'
    assert decision(score('Khalid Block', 'Khalid Block Bahria Town')) == 'needs review'
    assert decision(score('Safari Valley Rafi Block', 'Raffi Block Bahria Town')) == 'needs review'
