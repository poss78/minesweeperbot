import ctypes, os, time
from PIL import ImageGrab
from itertools import combinations

class MinesweeperBot():
    # 기본 세팅값 설정
    def __init__(self):
        self.start_pos = (653, 344)
        self.object_size = 25
        self.board_size = (20, 24)
        self.mine = 99
        self.object_info = {
            "P" : {"rgb" : [(242,  54,   7)], "get" : (10, 10)},
            "9" : {"rgb" : [(170, 215,  81), (162, 209,  73)], "get" : (13, 13)},
            "0" : {"rgb" : [(229, 194, 159), (215, 184, 153)], "get" : (13, 5)},
            "1" : {"rgb" : [( 25, 118, 210)], "get" : (13, 5)},
            "2" : {"rgb" : [( 56, 142,  60)], "get" : (13, 5)},
            "3" : {"rgb" : [(211,  47,  47)], "get" : (13, 5)},
            "4" : {"rgb" : [(123,  31, 162)], "get" : (13, 5)},
            "5" : {"rgb" : [(255, 143,   0)], "get" : (13, 5)},
            "6" : {"rgb" : [(  0, 151, 167)], "get" : (13, 5)},
            "7" : {"rgb" : [( 66,  66,  66)], "get" : (13, 5)},
        }

    # 빠른 클릭을 위한 직접적으로 명령
    def click(self, x, y, mode=1):
        ctypes.windll.user32.SetCursorPos(x, y)
        if mode == 1:
            ctypes.windll.user32.mouse_event(0x0002, 0, 0, 0, 0)
            ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)
        elif mode == 2:
            ctypes.windll.user32.mouse_event(0x0008, 0, 0, 0, 0)
            ctypes.windll.user32.mouse_event(0x0010, 0, 0, 0, 0)
    
    # 깔끔한 보드 출력
    def print_board(self, board):
        color_dict = {"0" : "\033[38;2;255;255;255m", "1" : "\033[38;2;0;0;255m",
                      "2" : "\033[38;2;0;255;0m", "3" : "\033[38;2;255;0;0m",
                      "4" : "\033[38;2;128;0;128m", "5" : "\033[38;2;255;127;0m",
                      "6" : "\033[38;2;45;168;154m", "7" : "\033[38;2;66;66;66m", 
                      "9" : "\033[38;2;128;128;128m", "P" : "\033[38;2;255;0;128m", 
                      "X" : "\033[38;2;0;255;255m", "?" : "\033[38;2;255;255;255m"}
        text_board = ""
        for l in board:
            for t in l:
                text_board += f"{color_dict[t]}{t}\033[0m "
            text_board += "\n"
        print(text_board)
    
    # 모니터에 보드를 2차원 리스트로 옮기기
    def create_board(self, flag, numbers):
        board = [["9" for _ in range(self.board_size[1])] for _ in range(self.board_size[0])]
        rgb_lst = ImageGrab.grab()
        for y in range(self.board_size[0]):
            for x in range(self.board_size[1]):
                find = False
                
                # 중복은 추가 연산 X
                if (y, x) in flag:
                    board[y][x] = "P"
                    find = True
                elif (y, x) in numbers:
                    board[y][x] = numbers[(y, x)]
                    find = True
                
                # 중복된게 아닐경우 스크린샷 내에 픽셀 RGB값을 조회하여 결과 찾기
                if find:
                    continue
                Current_Pos = (self.start_pos[0] + self.object_size * x, self.start_pos[1] + self.object_size * y)
                for key, val in self.object_info.items():
                    Scan_Rgb = rgb_lst.getpixel((Current_Pos[0] + val["get"][0], Current_Pos[1] + val["get"][1]))
                    if Scan_Rgb in val["rgb"]:
                        board[y][x] = key

                        # 중복감지를 위한 변수에 값 추가
                        if key == "P":
                            flag.append((y, x))
                            self.mine -= 1
                        elif key in "1234567":
                            numbers[(y, x)] = key
                        break        
        return board

    # 한 지점에 인접한 8칸 탐색
    def object_search(self, board, y, x):
        dx, dy = [-1, 0, 1, -1, 1, -1, 0, 1], [-1, -1, -1, 0, 0, 1, 1, 1]
        bnoe = [[], [], [], []] # blocks, numbers, On_Red_Flags, Ex_Red_Flags
        for i in range(8):
            if (0 <= y + dy[i] < self.board_size[0]) and (0 <= x + dx[i] < self.board_size[1]):
                for j, k in enumerate(["9", "1234567", "P", "+"]):
                    if board[y + dy[i]][x + dx[i]] in k: 
                        bnoe[j].append((y + dy[i], x + dx[i]))

        return bnoe

    # 특정위치의 값을 모두 바꾸기
    def change(self, board, block, state):
        for y, x in block:
            board[y][x] = state

    # 만들 수 있는 모든 '특정한 경우의 수'가 이상이 없는지 확인
    def cases_search(self, board, y, x):
        blocks, _, on, ex = self.object_search(board, y, x)
        current_num, endgame = int(board[y][x]), False

        min_count = len(ex) + len(on)
        max_count = len(blocks) + min_count

        # '특정한 경우의 수'가 이상이 있을 때 함수 끝내기
        if current_num < min_count or current_num > max_count:
            return False

        # '특정한 경우의 수'가 이상이 없을 때 경우의 수를 가정으로 적용
        if current_num == min_count:
            self.change(board, blocks, "-")
            endgame = True
        elif current_num == max_count:
            self.change(board, blocks, "+")
            endgame = True

        # '특정한 경우의 수'를 적용했을 때 영향을 받는 모든 오브젝트도 이상이 없는지 재귀
        if endgame:
            num_lst = []
            for _y, _x in blocks:
                _, numbers, _, _ = self.object_search(board, _y, _x)
                num_lst += numbers
            for _y, _x in set(num_lst):
                # 영향을 받는 오브젝트중 하나라도 이상이 있다면 False 리턴
                if not self.cases_search(board, _y, _x):
                    return False
        # 이상이 없다면 '특정한 경우의 수'가 적용되어도 문제가 없다는 뜻이니 True 리턴
        return True

    # 특정 위치에 오브젝트와 인접한 오브젝트를 탐색하고 계산하여 확정 오브젝트를 배치
    def solver(self, board, y, x):
        blocks, _, on, _ = self.object_search(board, y, x)
        current_num, endgame = int(board[y][x]), False
        
        # '1차원적 해결'이 가능하다면 확정 오브젝트 적용
        if current_num == len(on):
            self.change(board, blocks, "X")
            endgame = True
        if current_num == len(blocks) + len(on):
            self.change(board, blocks, "P")
            self.mine -= len(blocks)
            endgame = True

        # '1차원적 해결'이 되었을 때 해결된 모든 땅이였던 것에 인접한 모든 숫자오브젝트 탐색.
        # 재귀를 이용해 연쇄적으로 해결
        if endgame:
            num_lst = []
            for _y, _x in blocks:
                _, numbers, _, _ = self.object_search(board, _y, _x)
                num_lst += numbers
            for _y, _x in set(num_lst):
                self.solver(board, _y, _x)
        
        # '1차원적 해결'이 안되었을 때 모든 경우의 수를 구하고 Cases_Search함수로 이 경우의 수가 가능한지 확인
        # 가능하다면 가능한 경우의 수들을 중첩시켰을때 모든 값이 일치하는 위치를 확정으로 적용
        else:
            cases = list(combinations(blocks, current_num - len(on)))
            possible_lst, num_lst = {(_y, _x) : "" for _y in range(self.board_size[0]) for _x in range(self.board_size[1])}, []
            for _y, _x in blocks:
                _, numbers, _, _ = self.object_search(board, _y, _x)
                num_lst += numbers
            for case in cases:
                endgame = True
                self.change(board, blocks, "-")
                for _y, _x in case:
                    board[_y][_x] = "+"
            
                for _y, _x in set(num_lst):
                    possible = self.cases_search(board, _y, _x)
                    if not possible:
                        endgame = False
                        break
            
                if endgame:
                    for _y in range(self.board_size[0]):
                        for _x in range(self.board_size[1]):
                            if board[_y][_x] == "+":
                                possible_lst[(_y, _x)] += "+"
                            elif board[_y][_x] == "-":
                                possible_lst[(_y, _x)] += "-"
                
                for _y in range(self.board_size[0]):
                    for _x in range(self.board_size[1]):
                        board[_y][_x] = "9" if board[_y][_x] in "+-" else board[_y][_x]
            
            for _y, _x in blocks:
                if len(set(possible_lst[(_y, _x)])) == 1:
                    if possible_lst[(_y, _x)][0] == "-":
                        board[_y][_x] = "X"
                    elif possible_lst[(_y, _x)][0] == "+":
                        board[_y][_x] = "P"
                        self.mine -= 1

    # 실제 게임에 2차원 리스트로 해결한 보드를 적용
    def apply(self, board, flag, solve):
        for y in range(self.board_size[0]):
            for x in range(self.board_size[1]):
                if board[y][x] == "P" and (y, x) not in flag:
                    flag.append((y, x))
                    self.click((self.start_pos[0] + self.object_size * x) + 5, (self.start_pos[1] + self.object_size * y) + 5, mode=2)
                elif board[y][x] == "X" and (y, x) not in solve:
                    solve.append((y, x))
                    self.click((self.start_pos[0] + self.object_size * x) + 5, (self.start_pos[1] + self.object_size * y) + 5)

    # 시작 조건 설정
    def start_protocol(self):
        os.system("cls")
        time.sleep(1)

    def run(self):
        flag, numbers, solve = [], {}, []
        self.start_protocol()

        # 지뢰가 없을 때 까지 보드 전체 탐색
        while self.mine > 0:
            board = self.create_board(flag, numbers)

            # 해당 위치가 숫자라면 Solver함수 실행
            for y in range(self.board_size[0]):
                for x in range(self.board_size[1]):
                    if board[y][x] in "1234567":
                        self.solver(board, y, x)

            # 지뢰가 없다면 남은 땅을 모두 확정안전으로 적용
            if self.mine <= 0:
                ex_board = [["X"] * (self.board_size[1]) for _ in range(self.board_size[0])]
                for i in range(self.board_size[0]):
                    for j in range(self.board_size[1]):
                        ex_board[i][j] = "X" if board[i][j] == "9" else board[i][j]
                board = ex_board

            os.system("cls")
            self.print_board(board)
            self.apply(board, flag, solve)

        # 지뢰만 보기
        os.system("cls")
        ex_board = [["9"] * (self.board_size[1]) for _ in range(self.board_size[0])]
        for i in range(self.board_size[0]):
            for j in range(self.board_size[1]):
                ex_board[i][j] = "P" if board[i][j] == "P" else "0"
        board = ex_board
        self.print_board(board)

        print("\n----------------\nFound All Mines!\n----------------")
        input()

bot = MinesweeperBot()
bot.run()
