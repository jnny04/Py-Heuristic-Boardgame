import pygame
import sys
import time
from multiprocessing import set_start_method, freeze_support
from collections import deque

from config import *
from game_app import Game, create_deck 
from game_models import Board
from game_entities import AIPlayer


RUN_SIMULATION = False


def run_ai_simulation():
    """
    Menjalankan simulasi AI vs AI tanpa GUI untuk riset.
    """
    print("--- Memulai Simulasi AI vs AI (Headless) ---")
    
    board = Board()
    shared_deck = create_deck(player_colors) 
    
    players = [
        AIPlayer("AI-1 (Merah)", 'merah', shared_deck),
        AIPlayer("AI-2 (Biru)", 'biru', shared_deck)
    ]
    
    players[0].SEARCH_DEPTH = 3 
    players[1].SEARCH_DEPTH = 3 
    
    print(f"{players[0].name} (Level {players[0].SEARCH_DEPTH}) vs {players[1].name} (Level {players[1].SEARCH_DEPTH})")
    print(f"Menggunakan dek bersama (Total {len(shared_deck)} kartu).\n")

    turn = 0
    winner = None
    move_count = 0
    max_moves = 100 
    
    while winner is None and move_count < max_moves:
        move_count += 1
        current_player = players[turn]
        opponent = players[(turn + 1) % len(players)]
        
        print(f"\n--- Giliran {move_count}: {current_player.name} ---")
        
        if not current_player.hand:
            print(f"{current_player.name} kehabisan kartu. Permainan Seri.")
            break
            
     
        
        opponent_colors = [opponent.color]
        
      
        card, row, col, ai_process, result_queue = current_player.choose_move(board, opponent_colors)
        
        if card is not None:
            print(f"AI memainkan langkah pertama (hardcoded): {card} di ({row}, {col})")
            board.place_card(row, col, card)
            
            current_player.draw_card()
            turn = (turn + 1) % len(players)
            continue

        if ai_process:
            print(f"AI (Level {current_player.SEARCH_DEPTH}) sedang berpikir...")
            start_wait = time.time()
            
            ai_process.join() 
            
            if not result_queue.empty():
                best_move, best_score, total_time, nodes_eval, prunes = result_queue.get()
                
                print(f"AI selesai berpikir (Waktu proses: {total_time:.2f} dtk, {nodes_eval} node).")
                
                if best_move:
                    card_idx, row, col = best_move
                    
                    if 0 <= card_idx < len(current_player.hand):
                        card_placed = current_player.play_card(card_idx)
                        
                        if card_placed and board.place_card(row, col, card_placed):
                            print(f"AI {current_player.name} memainkan {card_placed} di ({row}, {col}) [Skor: {best_score:.2f}]")
                            
                            current_player.draw_card()
                            if board.check_win(current_player.color):
                                winner = current_player
                                print(f"\n======================================")
                                print(f" PEMENANG: {winner.name} setelah {move_count} langkah!")
                                print(f"======================================")
                            else:
                                turn = (turn + 1) % len(players)
                        else:
                            print(f"AI {current_player.name} error (place_card gagal). Giliran dilewati.")
                            if card_placed: current_player.hand.insert(card_idx, card_placed)
                            turn = (turn + 1) % len(players)
                    else:
                        print(f"AI {current_player.name} error: Indeks kartu ({card_idx}) tidak valid. Giliran dilewati.")
                        turn = (turn + 1) % len(players)
                else:
                    print(f"AI {current_player.name} tidak dapat menemukan langkah. Permainan Seri.")
                    break 
            else:
                print("Kesalahan: Proses AI berakhir tanpa hasil. Giliran dilewati.")
                turn = (turn + 1) % len(players)

            
            if ai_process.is_alive(): ai_process.terminate()
            ai_process.close()
            result_queue.close()
        
    if winner is None and move_count >= max_moves:
        print(f"\nPermainan dihentikan setelah {max_moves} langkah (batas tercapai). Hasil: Seri.")

    print("\n--- Simulasi Selesai ---")

def show_player_selection_screen(screen, fonts, WIDTH, HEIGHT):
    """Menampilkan layar pemilihan jumlah pemain dan mengembalikan pilihan."""
    clock = pygame.time.Clock()
    
    player_options = [2, 3, 4]
    buttons = []
    button_width = 180
    button_height = 70
    button_spacing = 50
    
    total_width = len(player_options) * button_width + (len(player_options) - 1) * button_spacing
    start_x = (WIDTH - total_width) // 2
    button_y = HEIGHT // 2
    
    for i, num in enumerate(player_options):
        x = start_x + i * (button_width + button_spacing)
        rect = pygame.Rect(x, button_y, button_width, button_height)
        
        ai_count = num - 1
        desc = f"1 Human vs {ai_count} AI"
        
        buttons.append({'num': num, 'rect': rect, 'desc': desc})

    selected_players = None
    
    while selected_players is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None 
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in buttons:
                    if button['rect'].collidepoint(event.pos):
                        selected_players = button['num']
                        return selected_players 

       
        screen.fill(BLACK) 
        
        title_surf = fonts['title'].render("4-in-a-row Game", True, WHITE)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 3 - 50))
        screen.blit(title_surf, title_rect)

        subtitle_surf = fonts['large'].render("Pilih Jumlah Pemain", True, WHITE)
        subtitle_rect = subtitle_surf.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 20))
        screen.blit(subtitle_surf, subtitle_rect)

        for button in buttons:
            mouse_pos = pygame.mouse.get_pos()
            color = (100, 100, 200) 
            
            if button['rect'].collidepoint(mouse_pos):
                color = (150, 150, 250) 
            
            pygame.draw.rect(screen, color, button['rect'], 0, 10)
            pygame.draw.rect(screen, WHITE, button['rect'], 3, 10)
            
            text_surf = fonts['large'].render(f"{button['num']} Pemain", True, WHITE)
            text_rect = text_surf.get_rect(center=(button['rect'].centerx, button['rect'].centery - 10))
            screen.blit(text_surf, text_rect)
            
            desc_surf = fonts['small_italic'].render(button['desc'], True, GRAY)
            desc_rect = desc_surf.get_rect(center=(button['rect'].centerx, button['rect'].centery + 20))
            screen.blit(desc_surf, desc_rect)

        pygame.display.flip()
        clock.tick(30)
    
    return selected_players

def run_gui_game():
    """
    Menjalankan permainan GUI normal (Pemain vs AI).
    Diperbarui untuk menyertakan layar pemilihan pemain.
    """
    print("--- Memulai Mode GUI (Pemain vs AI) ---")
    
    pygame.init()
    pygame.font.init() 


    WIDTH = CELL_SIZE * BOARD_SIZE + PANEL_WIDTH 
    HEIGHT = CELL_SIZE * BOARD_SIZE + 150 

    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Game 4-in-a-row (Modular)")

   
    try:
        fonts = {
            'small': pygame.font.Font(None, 32),
            'large': pygame.font.Font(None, 50),
            'small_italic': pygame.font.SysFont(None, 24, italic=True),
            'title': pygame.font.Font(None, 72) 
        }
    except Exception as e:
        print(f"Error memuat font: {e}")
        print("Menggunakan font default sistem.")
        fonts = {
            'small': pygame.font.Font(pygame.font.get_default_font(), 32),
            'large': pygame.font.Font(pygame.font.get_default_font(), 50),
            'small_italic': pygame.font.Font(pygame.font.get_default_font(), 24),
            'title': pygame.font.Font(pygame.font.get_default_font(), 72) 
        }
        fonts['small_italic'].set_italic(True)

    try:
        background_image = None 
    except pygame.error:
        print("Tidak dapat memuat background.gif, menggunakan background hitam.")
        background_image = None

   
    num_players_choice = show_player_selection_screen(screen, fonts, WIDTH, HEIGHT)

    if num_players_choice is not None:
        game_instance = Game(
            screen=screen, 
            fonts=fonts, 
            background_image=background_image,
            width=WIDTH,
            height=HEIGHT,
            num_players=num_players_choice 
        )
        
        game_instance.run()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    freeze_support()

    try:
        set_start_method("spawn") 
    except RuntimeError:
        pass
    
    if RUN_SIMULATION:
        run_ai_simulation()
    else:
        run_gui_game()