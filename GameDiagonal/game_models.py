class Card:
    """
    Representasi sebuah kartu dalam permainan.
    Setiap kartu memiliki nilai angka (1-9) dan warna.
    """
    def __init__(self, value, color):
        self.value = value
        self.color = color

    def __repr__(self):
        return f"Card({self.value}, '{self.color}')"

class Board:
    """
    Representasi papan permainan 9x9.
    Papan ini akan menyimpan objek Card atau None jika petak kosong.
    """
    def __init__(self):
        self.grid = [[None for _ in range(9)] for _ in range(9)]

    def place_card(self, row, col, card):
        """Meletakkan kartu di posisi tertentu. Mematuhi aturan menumpuk."""
        if 0 <= row < 9 and 0 <= col < 9:
            existing_card = self.get_card(row, col)
            if existing_card is None or (existing_card.color != card.color and card.value > existing_card.value):
                self.grid[row][col] = card
                return True
        return False
    
    def get_card(self, row, col):
        """Mengambil kartu dari posisi tertentu."""
        if 0 <= row < 9 and 0 <= col < 9:
            return self.grid[row][col]
        return None

    def check_win(self, player_color):
        """
        Memeriksa apakah pemain dengan warna tertentu telah menang (4 kartu berurutan).
        """
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for r in range(9):
            for c in range(9):
                card = self.get_card(r, c)
                if card and card.color == player_color:
                    for dr, dc in directions:
                        is_win = True
                        for i in range(1, 4):
                            nr, nc = r + i * dr, c + i * dc
                            
                            if not (0 <= nr < 9 and 0 <= nc < 9):
                                is_win = False
                                break
                            next_card = self.get_card(nr, nc)
                            if not next_card or next_card.color != player_color:
                                is_win = False
                                break
                        
                        if is_win:
                            return True
        return False

    def is_board_empty(self):
        """Memeriksa apakah papan benar-benar kosong."""
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] is not None:
                    return False
        return True

    def is_connected(self, row, col):
        """
        Memeriksa apakah posisi (row, col) bersebelahan
        (ortogonal atau diagonal) dengan kartu yang sudah ada.
        """
        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1)
        ]

        if self.is_board_empty():
            return False 

        for dr, dc in directions:
            nr, nc = row + dr, col + dc
            if 0 <= nr < 9 and 0 <= nc < 9:
                if self.get_card(nr, nc) is not None:
                    return True
        
        return False