from sqlalchemy.orm import Session
from utils.db import User, Gang, Session as DBSession, Game, GamePlayer, CheckIn

def calculate_player_bill(db: Session, session_id: int):
    active_session = db.query(DBSession).get(session_id)
    gang = db.query(Gang).get(active_session.gang_id)
    
    # 1. Get all players who checked in
    checkins = db.query(CheckIn).filter(CheckIn.session_id == session_id).all()
    player_bills = {ci.user_id: 0.0 for ci in checkins}
    
    # 2. Process Games
    games = db.query(Game).filter(Game.session_id == session_id, Game.status == "Finished").all()
    
    for game in games:
        players = db.query(GamePlayer).filter(GamePlayer.game_id == game.id).all()
        num_players = len(players)
        if num_players == 0: continue
        
        # Share per player in this game
        # Note: Field price is usually 'Total' for the day. 
        # Requirement says: "รายเกม (15–25 บาท/เกม)" OR "เหมา (80–120 บาท)"
        # Let's use the active_session.pricing_type logic.
        
        # If Flat/Mao: handled separately at the end.
        
        # Shuttle cost share
        shuttle_cost = (game.shuttles_used * gang.shuttle_price) / num_players
        
        field_cost_share = 0
        if active_session.pricing_type == "PerGame":
            # Requirement: "รายเกม (15–25 บาท/เกม)" - this implies a fixed price per game per person
            # But the Gang model has field_price. Let's assume field_price in PerGame mode is the 'per game per person' cost.
            field_cost_share = gang.field_price 
        
        for p in players:
            if p.user_id in player_bills:
                player_bills[p.user_id] += (field_cost_share + shuttle_cost)

    # 3. Apply Flat fees
    if active_session.pricing_type == "Flat":
        flat_fee = gang.field_price
        for pid in player_bills:
            player_bills[pid] += flat_fee

    return player_bills
