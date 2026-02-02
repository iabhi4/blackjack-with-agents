from langchain_google_genai import ChatGoogleGenerativeAI

from game_engine import GameEngine
from models import AIDecision, IntentResponse, UserMove, PlayerStatus, ContinueResponse
from config import get_logger, robust_llm_call, MODEL_NAME,  TEMPERATURE

logger = get_logger(__name__)


class DealerAgent:
    """
    Simulates the Casino Dealer
    Understands the user's intent and deal the cards
    """
    def __init__(self, engine: GameEngine):
        self.engine = engine
        self.llm = ChatGoogleGenerativeAI(model=MODEL_NAME, temperature=0)


    @robust_llm_call
    def process_user_request(self, user_text: str) -> str:
        prompt = f"""
        Analyze user input: "{user_text}"
        Map to exactly one: HIT, STAND, UNKNOWN.
        
        Guidelines:
        - HIT: "Hit me", "Deal me a card", "Start", "Go", "Yes".
        - STAND: "Stay", "Hold", "Stop", "No more".
        """
        structured_llm = self.llm.with_structured_output(IntentResponse)
        try:
            intent = structured_llm.invoke(prompt).move
        except:
            return "System Error"

        user_player = self.engine.players["User"]

        if intent == UserMove.HIT:
            card = self.engine.draw_card_for_player("User")
            return f"I drew a card for you. It's a {card}. New Total: {user_player.score}"
        elif intent == UserMove.STAND:
            user_player.status = PlayerStatus.STAND
            return f"Understood. You are standing on {user_player.score}."
        elif intent == UserMove.UNKNOWN:
            return "I didn't understand. You can ask me to 'Deal a card' or 'Stand'."


    @robust_llm_call
    def check_continuation_intent(self, user_text: str) -> bool:
        """
        Analyzes if the user wants to play another round.
        """
        prompt = f"""
        The user was asked: 'Do you want to play another round?'
        User Answer: "{user_text}"
        
        Analyze intent:
        - TRUE: "Yes", "Sure", "One more", "Let's go", "Why not"
        - FALSE: "No", "Stop", "Quit", "Exit", "I'm done", "Bye"
        """
        structured_llm = self.llm.with_structured_output(ContinueResponse)
        try:
            return structured_llm.invoke(prompt).should_continue
        except:
            return False




class CompetitorAgent:
    """Controls the AI Competitors (Sir_Gambles_A_Lot, Acturian, Sir_Counts_A_Lot)"""
    def __init__(self, engine: GameEngine):
        self.engine = engine
        self.llm = ChatGoogleGenerativeAI(model=MODEL_NAME, temperature=TEMPERATURE)

    def _calculate_hi_lo_count(self) -> str:
        """Counting Method for Sir_Counts_A_Lot
        """
        running_count = 0
        initial = self.engine.initial_deck
        current = self.engine.deck_counts
        
        for card_val in range(2, 12):
            cards_played = initial.get(card_val, 0) - current.get(card_val, 0)
            if 2 <= card_val <= 6:
                running_count += (1 * cards_played)  
            elif card_val >= 10:
                running_count += (-1 * cards_played)

        if running_count > 2:
            return f"HOT (+{running_count})"
        elif running_count < -2:
            return f"COLD ({running_count})"
        else:
            return f"NEUTRAL ({running_count})"
        
    def _calculate_hi_lo_count(self) -> str:
        """Counting Method for Sir_Counts_A_Lot
        Follows this strategy https://www.blackjackapprenticeship.com/how-to-count-cards/
        """
        running_count = 0
        initial = self.engine.initial_deck
        current = self.engine.deck
        
        for card_val in range(2, 12):
            cards_played = initial.get(card_val, 0) - current.get(card_val, 0)
            if 2 <= card_val <= 6:
                running_count += cards_played
            elif card_val >= 10:
                running_count -= cards_played
        
        if running_count >= 2:
            return f"HOT (+{running_count})"  # Bet more
        elif running_count <= -2:
            return f"COLD ({running_count})"  # Bet less
        else:
            return f"NEUTRAL ({running_count})"


    @robust_llm_call
    def take_turn(self, player_name: str):
        player = self.engine.players[player_name]
        print(f"\n[{player_name}] thinking... (Current: {player.score})")
        
        while player.status == PlayerStatus.ACTIVE:
            opponents = [player for player in self.engine.players.values() 
                         if player.name != player_name and player.status != PlayerStatus.BUST]
            highest_score = max([player.score for player in opponents], default=0)
            
            prompt = f"""
            You are playing Blackjack.
            Your Score: {player.score}. 
            Highest opponent score to beat: {highest_score}.
            """

            if player_name == "Sir_Gambles_A_Lot":
                prompt += """
                PERSONA: You are 'The Maverick'. 
                - You believe in 'Momentum' and 'Gut Feelings'.
                - LOGIC:
                  1. If Score >= 20: "I have the nuts. No one beats this." STAND.
                  2. If Score < Highest Opponent Score: "I'm behind. Scared money don't make money. I need to hit to win." HIT.
                  3. If Score 16-18 and winning: "I feel a small card coming. Flip a coin and decide." (Occasional risky HIT).
                - Tone: Cocky, Poker slang ("Pot committed", "River card").
                """
            elif player_name == "Acturian":
                prompt += """
                PERSONA: You are 'The Actuary'.
                - You calculate 'Probability of Loss'.
                - LOGIC:
                  1. If My Score > Opponent Score: "I am winning. Zero risk required. STAND."
                  2. If My Score < Opponent Score: "Standing is 100% probability of loss. I am forced to HIT, despite the bust risk."
                  3. If My Score >= 17: "The bust risk is too high (statistically >69%). I must STAND and hope they bust."
                """
            elif player_name == "Sir_Counts_A_Lot":
                deck_heat = self._calculate_hi_lo_count()
                prompt += f"""
                PERSONA: You are 'The Professor'.
                - Card Counter (Hi-Lo). DECK STATUS: {deck_heat}.
                
                CRITICAL LOGIC:
                1. If Score <= 11: ALWAYS HIT. (You cannot bust).
                2. If Score >= 12 AND Deck is HOT (+): The next card is likely a 10. Stand to avoid busting.
                3. If Score >= 12 AND Deck is COLD (-): The next card is likely small. Hit safely.
                """

            prompt += "\nAction (HIT or STAND)?"
            structured_llm = self.llm.with_structured_output(AIDecision)
            decision = structured_llm.invoke(prompt)
            
            print(f"Thought: \"{decision.reasoning}\"")

            if decision.action == "HIT":
                print(f"{player_name} HITS!")
                card = self.engine.draw_card_for_player(player_name)
                print(f" Drew a {card} --> New Total: {player.score}")
            else:
                player.status = PlayerStatus.STAND
                print(f"{player_name} STANDS on {player.score}.")