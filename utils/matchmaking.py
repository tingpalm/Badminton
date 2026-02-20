import random
from typing import List, Dict
from utils.db import User

def balance_teams(players: List[User]):
    """
    Simple balancing algorithm: Sort by skill category and level, 
    then distribute to teams in a way that minimizes the skill difference.
    Skill level: 1 = High, 5 = Low.
    Skill Category: Professional > Amateur > N/A
    """
    skill_val = {"Professional": 10, "Amateur": 5, "N/A": 0}
    
    # Calculate score (higher is better)
    # Pro 1 = 15, Pro 5 = 11
    # Am 1 = 10, Am 5 = 6
    # N/A = 0
    scored_players = []
    for p in players:
        score = skill_val.get(p.skill_category, 0) + (6 - p.skill_level if p.skill_level > 0 else 0)
        scored_players.append((p, score))
    
    # Sort descending
    scored_players.sort(key=lambda x: x[1], reverse=True)
    
    team_a = []
    team_b = []
    
    # Zig-zag assignment
    for i, (p, s) in enumerate(scored_players):
        if i % 4 == 0 or i % 4 == 3:
            team_a.append(p)
        else:
            team_b.append(p)
            
    return team_a, team_b
