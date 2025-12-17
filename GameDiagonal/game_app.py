import pygame
import sys
import random
from collections import deque

from config import *
from game_models import Board, Card
from game_entities import Player, AIPlayer

def create_deck(color, num_cards_per_value=2):
    """Membuat dek kartu untuk satu warna pemain."""
    deck = deque()
    for value in range(1, 10):
        for _ in range(num_cards_per_value):
            deck.append(Card(value, color))
    random.shuffle(deck)
    return deck

class Game:
    """
    Kelas utama yang mengelola alur permainan, event, dan drawing.
    """
    def __init__(self, screen, fonts, background_image, width, height, num_players):
        self.screen = screen
        self.font_small = fonts['small']
        self.font_large = fonts['large']
        self.font_small_italic = fonts['small_italic']
        self.background_image = background_image
        
        self.WIDTH = width
        self.HEIGHT = height
        
        self.board = Board()
        self.player_colors = ['merah', 'biru', 'kuning', 'hijau']
        
        self.players = [] 
        self.turn = 0
        self.running = True
        self.winner = None
        self.selected_card = None
        self.selected_card_index = -1

        self.ai_process = None 
        self.ai_result_queue = None 
        self.ai_level_buttons = {} 
        self.ai_loading_progress = 0.0 
        
        self.num_players = num_players
        
        
        num_human_players = 1 
        num_ai_players = num_players - 1 

        player_types = [Player] * num_human_players + [AIPlayer] * num_ai_players 
        random.shuffle(player_types)

        active_colors = self.player_colors[:num_players]
        

        self.players = []
        for i in range(num_players):
            player_color = active_colors[i] 
            player_class = player_types.pop()

            player_deck_data = create_deck(player_color) 
            if player_class == AIPlayer:
                 player = player_class(f"AI-{i+1} ({player_color.capitalize()})", player_color, player_deck_data)
            else:
                 player = player_class(f"Anda ({player_color.capitalize()})", player_color, player_deck_data)
            self.players.append(player)
        
        random.shuffle(self.players) 
        
        self.message = f"Giliran {self.players[self.turn].name}! Letakkan kartu pertama di tengah papan."
        
        self.first_turn = True
        self.board_offset_x = 0
        self.board_offset_y = 0

    def handle_input(self, event):
        """Menangani input pemain manusia."""
        if self.winner: return
        
        current_player = self.players[self.turn]
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            
            board_area_width = self.WIDTH - PANEL_WIDTH
            card_spacing = CELL_SIZE + 10
            card_width = CELL_SIZE
            card_start_x = (board_area_width - len(current_player.hand) * card_spacing + 10) // 2
            panel_top_y = self.HEIGHT - 90
            
            card_clicked = False
            for i, card in enumerate(current_player.hand):
                card_rect = pygame.Rect(card_start_x + i * card_spacing, panel_top_y, card_width, card_width)
                if card_rect.collidepoint(mouse_pos):
                    self.selected_card = card
                    self.selected_card_index = i
                    self.message = f"Kartu {card.value} {card.color} dipilih. Klik petak di papan."
                    card_clicked = True
                    break
            if card_clicked: return

            if self.selected_card is not None:
                if mouse_pos[0] < board_area_width:
                    row = (mouse_pos[1] - self.board_offset_y) // CELL_SIZE
                    col = (mouse_pos[0] - self.board_offset_x) // CELL_SIZE
                    
                    if 0 <= row < 9 and 0 <= col < 9:
                        if self.first_turn:
                            if row == 4 and col == 4:
                                self.process_move(row, col)
                            else:
                                self.message = "Giliran pertama harus di tengah papan (4,4)!"
                        else:
                            self.process_move(row, col)

    def handle_ai_button_click(self, mouse_pos):
        """Mendeteksi klik pada tombol level AI di sidebar."""
        ai_player = next((p for p in self.players if isinstance(p, AIPlayer)), None)
        if ai_player:
            for level, rect in self.ai_level_buttons.items():
                if rect.collidepoint(mouse_pos):
                    if ai_player.SEARCH_DEPTH != level:
                        print(f"Mengganti level AI ke: {level}")
                        ai_player.SEARCH_DEPTH = level
                    return

    def process_move(self, row, col):
        """Memproses aksi peletakan kartu."""
        current_player = self.players[self.turn]
        card_to_place = current_player.play_card(self.selected_card_index)
        
        if card_to_place is None:
            self.message = "Kesalahan: Kartu tidak ditemukan."
            self.selected_card = None
            self.selected_card_index = -1
            return
        
        is_valid_connection = True
        if not self.first_turn:
            existing_card = self.board.get_card(row, col)
            if existing_card is None and not self.board.is_connected(row, col):
                is_valid_connection = False
                self.message = "Kartu harus diletakkan bersebelahan!"

        if not is_valid_connection:
            current_player.hand.insert(self.selected_card_index, card_to_place)
            self.selected_card = None
            self.selected_card_index = -1
            return

        if self.board.place_card(row, col, card_to_place):
            current_player.draw_card()
            if self.board.check_win(current_player.color):
                self.winner = current_player
                self.message = f"Pemenangnya adalah {self.winner.name}!"
            else:
                self.next_turn()
        else:
            self.message = "Kartu tidak bisa diletakkan di sana!"
            current_player.hand.insert(self.selected_card_index, card_to_place) 

        self.selected_card = None
        self.selected_card_index = -1
    
    def next_turn(self):
        """Mengganti giliran ke pemain berikutnya."""
        self.first_turn = False
        self.turn = (self.turn + 1) % len(self.players)
        current_player = self.players[self.turn]
        self.message = f"Giliran {current_player.name}! Pilih kartu dan letakkan di papan."
        
    def run(self):
        """Loop utama permainan Pygame."""
        clock = pygame.time.Clock() 

        while self.running:
            if not self.winner:
                current_player = self.players[self.turn]
                
                if isinstance(current_player, AIPlayer):
                    opponent_colors = [p.color for p in self.players if p.color != current_player.color]
                    
                    if self.ai_process is None:
                        print(f"\nAI {current_player.name} mulai berpikir (Level: {current_player.SEARCH_DEPTH})...")
                        self.ai_loading_progress = 0.0 
                        card, row, col, self.ai_process, self.ai_result_queue = current_player.choose_move(self.board, opponent_colors)
                        
                        if card is not None:
                            self.board.place_card(row, col, card)
                            self.process_ai_move(card, row, col, current_player)
                            self.ai_process = None 
                            self.ai_result_queue = None
                            
                    elif self.ai_process and not self.ai_process.is_alive():
                        self.ai_loading_progress = 0.0 

                        if not self.ai_result_queue.empty():
                            best_move, best_score, total_time, nodes_eval, prunes = self.ai_result_queue.get()
                            
                            print("\n--- Analisis AI Selesai ---")
                            print(f"Level Kesulitan       : {current_player.SEARCH_DEPTH}")
                            print(f"Total Waktu Berpikir  : {total_time:.4f} detik")
                            print(f"Total Langkah Dievaluasi: {nodes_eval} (Paralel)")
                            print("---------------------------\n")
                            
                            if best_move:
                                card_idx, row, col = best_move
                                
                                if 0 <= card_idx < len(current_player.hand):
                                    card_placed = current_player.play_card(card_idx)
                                    
                                    if card_placed and self.board.place_card(row, col, card_placed):
                                        print(f"AI {current_player.name} memainkan {card_placed} di ({row}, {col}) dengan skor {best_score:.2f}.")
                                        self.process_ai_move(card_placed, row, col, current_player)
                                    else:
                                        print(f"AI {current_player.name} error (place_card gagal).")
                                        if card_placed: 
                                            current_player.hand.insert(card_idx, card_placed)
                                        self.next_turn() 
                                else:
                                    print(f"AI {current_player.name} error: Indeks kartu ({card_idx}) tidak valid.")
                                    self.next_turn()
                                    
                            else:
                                print(f"AI {current_player.name} tidak dapat bergerak.")
                                self.next_turn()
                        else:
                            print("Kesalahan: Proses AI berakhir tanpa hasil.")
                            self.next_turn() 

                        self.ai_process.join()
                        self.ai_process.close()
                        self.ai_process = None
                        self.ai_result_queue = None
                    else:
                        self.ai_loading_progress += 0.02 
                        if self.ai_loading_progress > 1.0:
                            self.ai_loading_progress = 0.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    if self.ai_process and self.ai_process.is_alive():
                        print("Menutup paksa proses AI...")
                        self.ai_process.terminate()
                        self.ai_process.join()
                        
                elif event.type == pygame.VIDEORESIZE:
                    self.resize_window(event.size)
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.ai_process is None:
                        self.handle_ai_button_click(event.pos)

                if not self.winner and self.players[self.turn] and not isinstance(self.players[self.turn], AIPlayer):
                    self.handle_input(event)
            
            self.draw()
            pygame.display.flip()

            clock.tick(30)
            
        if self.ai_process and self.ai_process.is_alive():
            self.ai_process.terminate()
            self.ai_process.join()
            if self.ai_process:
                self.ai_process.close()

            
    def process_ai_move(self, card_placed, row, col, current_player):
        """Fungsi pembantu untuk menyelesaikan langkah AI."""
        current_player.draw_card()
        if self.board.check_win(current_player.color):
            self.winner = current_player
            self.message = f"Pemenangnya adalah {self.winner.name}!"
        else:
            self.next_turn()
            pygame.time.wait(500)
            
    def resize_window(self, new_size):
        """Menyesuaikan ukuran layar dan elemen GUI."""
        
        self.WIDTH, self.HEIGHT = new_size
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT), pygame.RESIZABLE)
    
    def draw(self):
        """Menggambar semua elemen ke layar."""
        self.screen.fill(BLACK) 
        board_area_width = self.WIDTH - PANEL_WIDTH
        
        board_pixel_width = CELL_SIZE * BOARD_SIZE
        self.board_offset_x = (board_area_width - board_pixel_width) // 2
        self.board_offset_y = ((self.HEIGHT - 150) - board_pixel_width) // 2
        
        self.draw_board()
        self.draw_info_panel(self.message)
        self.draw_right_panel()
        
    def draw_board(self):
        """Menggambar papan permainan ke layar."""
        for row in range(9):
            for col in range(9):
                rect = pygame.Rect(self.board_offset_x + col * CELL_SIZE, self.board_offset_y + row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                
                bg_color = (30, 30, 30) 
                pygame.draw.rect(self.screen, bg_color, rect)
                
                pygame.draw.rect(self.screen, WHITE, rect, 1)
                
                if row == 4 and col == 4:
                    pygame.draw.rect(self.screen, (255, 165, 0), rect, 3) 
                    
                card = self.board.get_card(row, col)
                if card:
                    center_x = rect.centerx
                    center_y = rect.centery
                    shadow_offset = 2
                    shadow_color = (0, 0, 0, 100) 
                    pygame.draw.circle(self.screen, shadow_color, 
                                       (center_x + shadow_offset, center_y + shadow_offset), 
                                       CELL_SIZE // 2 - 5)
                    
                    pygame.draw.circle(self.screen, COLOR_MAP[card.color], (center_x, center_y), CELL_SIZE // 2 - 5)
                    
                    text_surf = self.font_large.render(str(card.value), True, BLACK if card.color == 'kuning' else WHITE)
                    text_rect = text_surf.get_rect(center=(center_x, center_y))
                    self.screen.blit(text_surf, text_rect)
    
    def draw_info_panel(self, message):
        """Menggambar panel informasi dan tangan kartu di bagian bawah."""
        board_area_width = self.WIDTH - PANEL_WIDTH
        panel_rect = pygame.Rect(0, self.HEIGHT - 150, board_area_width, 150)
        
        panel_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel_surface.fill((30, 30, 50, 200)) 
        self.screen.blit(panel_surface, panel_rect.topleft)

        text_surface = self.font_small.render(message, True, WHITE)
        text_rect = text_surface.get_rect(center=(board_area_width // 2, self.HEIGHT - 120))
        self.screen.blit(text_surface, text_rect)

        current_player = self.players[self.turn]
        if current_player and current_player.hand and not isinstance(current_player, AIPlayer):
            hand = current_player.hand
            card_spacing = CELL_SIZE + 10
            
            card_start_x = (board_area_width - len(hand) * card_spacing + 10) // 2
            for i, card in enumerate(hand):
                card_rect = pygame.Rect(card_start_x + i * card_spacing, self.HEIGHT - 90, CELL_SIZE, CELL_SIZE)
                
                border_color = (255, 255, 0) if i == self.selected_card_index else COLOR_MAP[card.color]
                border_width = 5 if i == self.selected_card_index else 3 
                
                
                pygame.draw.rect(self.screen, COLOR_MAP[card.color], card_rect, 0, 10)
              
                pygame.draw.rect(self.screen, border_color, card_rect, border_width, 10)
                
                if i != self.selected_card_index: 
                    inner_rect = card_rect.inflate(-4, -4)
                    pygame.draw.rect(self.screen, (255, 255, 255, 100), inner_rect, 1, 8) 


                text_surf = self.font_large.render(str(card.value), True, BLACK if card.color == 'kuning' else WHITE)
                text_rect = text_surf.get_rect(center=card_rect.center)
                self.screen.blit(text_surf, text_rect)

    def draw_right_panel(self):
        """Menggambar panel informasi di sisi kanan layar."""
        panel_x = self.WIDTH - PANEL_WIDTH
        panel_rect = pygame.Rect(panel_x, 0, PANEL_WIDTH, self.HEIGHT)
        
        panel_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        panel_surface.fill((20, 20, 40, 200))
        self.screen.blit(panel_surface, panel_rect.topleft)

        title_font = pygame.font.Font(None, 40) 
        title_surf = title_font.render("Informasi Pemain", True, WHITE)
        self.screen.blit(title_surf, (panel_x + 20, 20))

        start_y = 80
        for i, player in enumerate(self.players):
            is_current_turn = (i == self.turn)
            player_name = f"{'> ' if is_current_turn else ''}{player.name}"
            name_color = (255, 255, 0) if is_current_turn else WHITE
            name_surf = self.font_small.render(player_name, True, name_color)
            self.screen.blit(name_surf, (panel_x + 30, start_y + i * 60))
            
            hand_info = ""
            if not isinstance(player, AIPlayer):
                 hand_values = sorted([card.value for card in player.hand], reverse=True)
                 hand_info = f"Kartu: {', '.join(map(str, hand_values))}"
            else:
                 hand_info = f"Kartu: {len(player.hand)} di tangan"
            
            hand_surf = self.font_small_italic.render(hand_info, True, GRAY)
            self.screen.blit(hand_surf, (panel_x + 40, start_y + i * 60 + 25))
            
            color_rect = pygame.Rect(panel_x + PANEL_WIDTH - 50, start_y + i * 60, 30, 30)
            pygame.draw.rect(self.screen, COLOR_MAP[player.color], color_rect, 0, 5)

        ai_player = next((p for p in self.players if isinstance(p, AIPlayer)), None)
        if ai_player:
            ai_y_pos = start_y + len(self.players) * 60 + 40
            
            ai_title_surf = title_font.render("Level AI", True, WHITE)
            self.screen.blit(ai_title_surf, (panel_x + 20, ai_y_pos))
            
            self.ai_level_buttons.clear()
            
            offered_levels = [2, 3, 4]
            button_width = 70
            button_height = 40
            button_spacing = 15
            current_x = panel_x + 30
            current_y = ai_y_pos + 60

            for level in offered_levels:
                button_rect = pygame.Rect(current_x, current_y, button_width, button_height)
                self.ai_level_buttons[level] = button_rect 
                
                is_selected = (ai_player.SEARCH_DEPTH == level)
                button_color = (100, 200, 100) if is_selected else (80, 80, 120) 
                border_color = (255, 255, 0) if is_selected else (150, 150, 150) 
                
                pygame.draw.rect(self.screen, button_color, button_rect, 0, 5)
                pygame.draw.rect(self.screen, border_color, button_rect, 2, 5)
                
                level_str = f"Lvl {level}"
                text_surf = self.font_small.render(level_str, True, WHITE)
                text_rect = text_surf.get_rect(center=button_rect.center)
                self.screen.blit(text_surf, text_rect)
                
                current_x += button_width + button_spacing
            
            info_text_line1 = self.font_small_italic.render("Hanya bisa diubah saat", True, GRAY)
            self.screen.blit(info_text_line1, (panel_x + 30, current_y + button_height + 20)) 
            
            info_text_line2 = self.font_small_italic.render("AI tidak berpikir.", True, GRAY)
            self.screen.blit(info_text_line2, (panel_x + 30, current_y + button_height + 40)) 

            if self.ai_process and self.ai_process.is_alive():
                loading_y = current_y + button_height + 50 
                bar_width = PANEL_WIDTH - 60
                bar_height = 20

                loading_text = self.font_small.render("AI Berpikir...", True, (255, 255, 150))
                self.screen.blit(loading_text, (panel_x + 30, loading_y))
                
                bar_y = loading_y + 30 
                
                bg_rect = pygame.Rect(panel_x + 30, bar_y, bar_width, bar_height)
                pygame.draw.rect(self.screen, (50, 50, 80), bg_rect, 0, 3)

                progress_width = int(bar_width * self.ai_loading_progress)
                progress_rect = pygame.Rect(panel_x + 30, bar_y, progress_width, bar_height)
                pygame.draw.rect(self.screen, (100, 200, 255), progress_rect, 0, 3)
                
                pygame.draw.rect(self.screen, GRAY, bg_rect, 2, 3)