from dataclasses import dataclass


@dataclass
class TeamInfo:
    team: str = ""
    sum_ind_ugl: int = 0
    count_matches: int = 0
    sum_another_team_ugl: int = 0
    count_another_team: int = 0
    sum_all_ugl: int = 0


@dataclass
class AvgTeamInfo:
    team: str = ""
    avg_total: int = 0
    avg_ind_total: int = 0
    avg_sopernik_total: int = 0
