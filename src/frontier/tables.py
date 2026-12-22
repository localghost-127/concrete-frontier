"""Names shared by the scripts and the number check."""
BANDS_KM = [0, 1, 2, 5, 10, float('inf')]       # distance to the nearest of the five main roads
PATCHES_HA = [0, 1, 10, float('inf')]           # size of the connected patch of land converted by 2021
NEAR_CELLS = 11                                # 'near' is the 11 x 11 cells (110 m) around a cell
KEYS = ['tehsil', 'group', 'road_band', 'patch', 'was', 'year', 'worldcover_built', 'worldcover_near']
GROUPS = ['no outline', 'approved', 'approved with conditions', 'larger than approved', 'approval incomplete', 'illegal', 'unapproved',
          'lists disagree', 'needs review', 'CDA sector', 'no match on the lists', 'name too general', 'village']
ON_A_LIST = GROUPS[1:8]
