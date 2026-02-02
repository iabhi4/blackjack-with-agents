import random
import time
from models import Player, PlayerStatus
from config import get_logger
from typing import Dict

logger = get_logger(__name__)

class GameEngine:
    def __init__(self):
        self.players: Dict[str, Player] = {}
        self.deck = self.init_deck()
        self.initial_deck = self.deck.copy()


    def init_deck(self) -> Dict[int, int]:
        deck = {i: 4 for i in range(2, 12)} 
        deck[10] = 16 
        return deck
    

    def add_player(self, player: Player):
        self.players[player.name] = player


    def reset_round(self):
        logger.info("--- RESETTING GAME STATE ---")
        self.deck = self.init_deck()
        for p in self.players.values():
            p.reset_state()


    def draw_card_for_player(self, player_name: str) -> int:
        player = self.players.get(player_name)
        available_cards = [card for card, count in self.deck.items() if count > 0]
        if not available_cards: 
            raise RuntimeError("Deck Empty")
        
        card = random.choice(available_cards)
        self.deck[card] -= 1
        player.add_card(card)
        
        logger.info(f"Engine: {player_name} drew {card}. Total: {player.score}")
        return card
    

    def play_house_dealer_turn(self):
        dealer = self.players["Dealer"]
        print(f"\n[Dealer] Turn (Starts with: {dealer.hand})")
        
        # Dealer must draw if they have 0 cards, or if score < 17 (and hasn't reached max cards)
        while dealer.status == PlayerStatus.ACTIVE and (len(dealer.hand) == 0 or dealer.score < 17):
            print(f"Dealer hits (Current: {dealer.score})...")
            time.sleep(1) 
            self.draw_card_for_player(dealer.name)
            print(f"--> Drew {dealer.hand[-1]}. Total: {dealer.score}")
        
        if dealer.status == PlayerStatus.ACTIVE:
            dealer.status = PlayerStatus.STAND
            print("Dealer stands.")
        elif dealer.status == PlayerStatus.BUST:
            print("Dealer busts!")
        elif dealer.status == PlayerStatus.MAX_CARDS:
            print("Dealer reached max card limit.")
            

    def get_winner(self) -> str:
        winning_candidates = [player for player in self.players.values() 
                             if player.score <= 21]
        if not winning_candidates: return "No winning candidates (All Busted)"
        winner = max(winning_candidates, key=lambda player: player.score)

        ties = [player.name for player in winning_candidates if player.score == winner.score]
        if len(ties) > 1: 
            return f"Draw between {', '.join(ties)} ({winner.score})"
        
        return f"{winner.name} ({winner.score})"