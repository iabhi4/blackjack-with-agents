import time
from game_engine import GameEngine
from models import Player, PlayerType, PlayerStatus
from crews import DealerAgent, CompetitorAgent

def main():
    print("--- Blackjack with AI agents ---")
    
    engine = GameEngine()
    
    user = Player(name="User", type=PlayerType.HUMAN)
    engine.add_player(user)
    engine.add_player(Player(name="Sir_Gambles_A_Lot", type=PlayerType.AI)) 
    engine.add_player(Player(name="Acturian", type=PlayerType.AI)) 
    engine.add_player(Player(name="Sir_Counts_A_Lot", type=PlayerType.AI)) 
    engine.add_player(Player(name="Dealer", type=PlayerType.DEALER))

    dealer_agent = DealerAgent(engine)      
    competitor_agent = CompetitorAgent(engine) 
    
    game_round = 1

    while True:
        print(f"\n{'='*20} ROUND {game_round} {'='*20}")
        
        print("\n--- Current Table (Empty Start) ---")
        for name, p in engine.players.items():
            print(f"{name.ljust(20)}: {p.hand} (Total: {p.score})")
        print("---------------------")

        print(f"\n[Your Turn] You have {user.score} cards.")
        print("Tip: Say 'Deal me a card' to start.")
        
        while user.status == PlayerStatus.ACTIVE:
            user_input = input("\nYour Request > ")
            response = dealer_agent.process_user_request(user_input)
            print(f"Dealer: {response}")

            if user.status == PlayerStatus.BUST:
                print(f"BUST! You went over 21.")
            elif user.status == PlayerStatus.MAX_CARDS:
                print(f"Max limit (3 cards) reached. Auto-Stand.")

        print("\n--- AI Agents Turn ---")
        print(f"\n> Sir_Gambles_A_Lot steps up...")
        competitor_agent.take_turn("Sir_Gambles_A_Lot")
        print(f"\n> Acturian adjusts their glasses...")
        competitor_agent.take_turn("Acturian")
        print(f"\n> Sir_Counts_A_Lot calculates the odds...")
        competitor_agent.take_turn("Sir_Counts_A_Lot")

        engine.play_house_dealer_turn()

        print("\n--- Final Standings ---")
        for name, p in engine.players.items():
            print(f"{name}: {p.score} ({p.status.value})")

        print(f"\nWINNER: {engine.get_winner()}")
        
        print("\n" + "-"*50)
        user_input = input("Dealer: Do you want to go for another round? > ")
        
        wants_to_continue = dealer_agent.check_continuation_intent(user_input)
        
        if wants_to_continue:
            print("Dealer: Excellent! Shuffling the deck...")
            engine.reset_round()
            game_round += 1
            time.sleep(1) 
        else:
            print("Dealer: Thanks for playing! Cashing you out. Goodbye.")
            break

if __name__ == "__main__":
    main()